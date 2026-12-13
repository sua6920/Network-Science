"""v3 강건성 보완 (2026-12-13, 사용자 요청 "어 해"): batch 묶음이 바뀌어도 같은 동료와 묶이는가.
같은 5-step 창(step 1–200, 40창)에서 묶음 A(probe 1–25 평균)와 B(26–50 평균) 네트워크의 Louvain 분할
(가중치=엣지 점수, seed 42; v3_set_agreement.py와 동일)을 비교.
1) 쌍 유지율: A에서 같은 커뮤니티였던 뉴런 쌍 중 B에서도 같은 커뮤니티인 비율.
   같은 층 쌍 / 다른 층 쌍으로 나눔. 무작위 기준 = B 라벨을 200번 섞었을 때(커뮤니티 크기 유지)의 유지율.
2) 뉴런별 동료 Jaccard: |동료_A ∩ 동료_B| / |동료_A ∪ 동료_B| (동료 = 같은 커뮤니티의 다른 뉴런).
   무작위 기준 동일. 둘 다 동료가 없으면 제외.
참고: 단일 batch(v2 probe 1 vs 2, 같은 창)도 같은 방식으로 계산.
사용: python analysis/v3_peer_overlap.py  → analysis/v3_peer_overlap.log, .csv
"""
import json
from pathlib import Path
import numpy as np, networkx as nx, pandas as pd

nodes = [f"n{i}" for i in range(1, 41)]
layer = np.array([0] * 10 + [1] * 20 + [2] * 10)
iu = np.triu_indices(40, 1)
same_layer = (layer[:, None] == layer[None, :])[iu]
rng = np.random.default_rng(0)
NPERM = 200

def lab(path):
    g = nx.read_graphml(path)
    cs = nx.community.louvain_communities(g, weight="weight", seed=42) if g.number_of_edges() else [{n} for n in g]
    m = {n: k for k, c in enumerate(cs) for n in c}; return np.array([m[n] for n in nodes])

def together(l): return (l[:, None] == l[None, :])

def stats(a, b):
    TA, TB = together(a), together(b)
    ta, tb = TA[iu], TB[iu]
    out = {}
    for name, mask in [("same", same_layer), ("cross", ~same_layer), ("all", np.ones_like(same_layer))]:
        k = ta & mask
        out[f"n_{name}"] = int(k.sum()); out[f"keep_{name}"] = tb[k].mean() if k.sum() else np.nan
    np.fill_diagonal(TA, False); np.fill_diagonal(TB, False)
    inter, union = (TA & TB).sum(1), (TA | TB).sum(1)
    jac = np.where(union > 0, inter / np.maximum(union, 1), np.nan)
    return out, jac

def null(a, b):
    ks = {"same": [], "cross": [], "all": []}; js = []
    for _ in range(NPERM):
        o, j = stats(a, rng.permutation(b))
        for k in ks: ks[k].append(o[f"keep_{k}"])
        js.append(j)
    return {k: np.nanmean(v) for k, v in ks.items()}, np.nanmean(np.array(js), axis=0)

rows, nrows = [], []
for d in sorted(Path("outputs/v3_avgnet").glob("seed*"), key=lambda p: int(p.name[4:])):
    seed = int(d.name[4:])
    src = Path(json.loads((d / "config.json").read_text())["source_run"])
    for f in sorted((d / "networks").glob("steps*_avg01-25.graphml")):
        first = int(f.name[5:9])
        if first > 200: continue
        pairs = [("avg", f, d / "networks" / f.name.replace("avg01-25", "avg26-50")),
                 ("single", src / "networks" / f"{f.name[:14]}_update1.graphml", src / "networks" / f"{f.name[:14]}_update2.graphml")]
        for kind, p1, p2 in pairs:
            if not (p1.exists() and p2.exists()): continue
            a, b = lab(p1), lab(p2)
            o, j = stats(a, b); on, jn = null(a, b)
            rows.append(dict(seed=seed, start=first, kind=kind, ncomA=len(set(a)), ncomB=len(set(b)), **o,
                             **{f"null_{k}": v for k, v in on.items()}))
            for i, n in enumerate(nodes):
                nrows.append(dict(seed=seed, start=first, kind=kind, node=n, layer=int(layer[i]) + 1, jac=j[i], null_jac=jn[i]))

R, N = pd.DataFrame(rows), pd.DataFrame(nrows)
R.to_csv("analysis/v3_peer_overlap_pairs.csv", index=False); N.to_csv("analysis/v3_peer_overlap_nodes.csv", index=False)

print("== 1) 쌍 유지율: A에서 같이 묶인 쌍이 B에서도 같이 묶인 비율 (창 평균, 괄호 = 무작위 기준) ==")
for kind in ("avg", "single"):
    G = R[R.kind == kind]
    print(f"[{'평균 묶음 A vs B' if kind == 'avg' else '단일 batch 1 vs 2'}] 창 {len(G)}개")
    for s, g in G.groupby("seed"):
        print(f"  seed {s:2d}: 같은 층 {g.keep_same.mean():.3f} ({g.null_same.mean():.3f}) | 다른 층 {g.keep_cross.mean():.3f} ({g.null_cross.mean():.3f}) | 전체 {g.keep_all.mean():.3f} ({g.null_all.mean():.3f}) | A의 같이 묶인 쌍 중 같은 층 비율 {(g.n_same / g.n_all).mean():.2f}")
    print(f"  전체 : 같은 층 {G.keep_same.mean():.3f} ({G.null_same.mean():.3f}) | 다른 층 {G.keep_cross.mean():.3f} ({G.null_cross.mean():.3f}) | 전체 {G.keep_all.mean():.3f} ({G.null_all.mean():.3f})")
    print(f"  무작위 대비 배율: 같은 층 {G.keep_same.mean() / G.null_same.mean():.2f}x, 다른 층 {G.keep_cross.mean() / G.null_cross.mean():.2f}x")
    print(f"  창별로 같은 층 유지율 > 다른 층 유지율: {int((G.keep_same > G.keep_cross).sum())}/{int(G[["keep_same","keep_cross"]].notna().all(axis=1).sum())}")
print("\n== 2) 뉴런별 동료 Jaccard (평균 묶음, 창·seed 평균) ==")
A = N[N.kind == "avg"]
print(f"전체 평균 {A.jac.mean():.3f} (무작위 {A.null_jac.mean():.3f})")
for l, g in A.groupby("layer"):
    print(f"  층 {l}: {g.jac.mean():.3f} (무작위 {g.null_jac.mean():.3f})")
per = A.groupby("node").agg(jac=("jac", "mean"), null=("null_jac", "mean"), layer=("layer", "first"))
per["lift"] = per.jac - per.null
per = per.loc[nodes]
print("뉴런별 Jaccard − 무작위 (seed 5개 평균) 분포: 10/50/90% =", np.round(np.nanpercentile(per.lift, [10, 50, 90]), 3).tolist())
print("상위 5:", ", ".join(f"{n}({r.jac:.2f})" for n, r in per.sort_values("lift", ascending=False).head(5).iterrows()))
print("하위 5:", ", ".join(f"{n}({r.jac:.2f})" for n, r in per.sort_values("lift").head(5).iterrows()))
# seed 간 일관성: 뉴런별 lift가 seed마다 같은 뉴런에서 높은가
P = A.assign(lift=A.jac - A.null_jac).groupby(["seed", "node"]).lift.mean().unstack()
C = np.corrcoef(P.fillna(0).values); print(f"뉴런별 안정성의 seed 간 상관(평균): {C[np.triu_indices(len(C), 1)].mean():.3f}")
S = N[N.kind == "single"]
print(f"\n참고 단일 batch: 동료 Jaccard {S.jac.mean():.3f} (무작위 {S.null_jac.mean():.3f})")

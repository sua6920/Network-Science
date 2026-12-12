"""v3 강건성: 서로 겹치지 않는 batch 묶음(probe 1–25 vs 26–50) 평균 그래디언트로 만든 네트워크의 일치도.
1) 같은 스냅샷(같은 5 step 창)의 Louvain 분할 ARI — 창별 평균 (step 구간별)
2) 기준 네트워크 분할(selection.json, L별) ARI
비교 기준: v2의 단일 batch(probe 1–5) 기준 분할 간 ARI 0.03–0.19 (analysis/batch_robustness.log)
사용: python analysis/v3_set_agreement.py
"""
import glob, json, re
from pathlib import Path
import numpy as np, networkx as nx
from sklearn.metrics import adjusted_rand_score as ari

nodes = [f"n{i}" for i in range(1, 41)]
def lab(path):
    g = nx.read_graphml(path)
    cs = nx.community.louvain_communities(g, weight="weight", seed=42) if g.number_of_edges() else [{n} for n in g]
    m = {n: k for k, c in enumerate(cs) for n in c}; return [m[n] for n in nodes]
# 단일 batch 비교용: v2의 probe1 vs probe2 (seed 0–3, 같은 창)
for d in sorted(Path("outputs/v3_avgnet").glob("seed*"), key=lambda p: int(p.name[4:])):
    src = Path(json.loads((d / "config.json").read_text())["source_run"])
    rows = {}
    for f in sorted((d / "networks").glob("steps*_avg01-25.graphml")):
        first = int(f.name[5:9]); g = f.name.replace("avg01-25", "avg26-50")
        r_avg = ari(lab(f), lab(d / "networks" / g))
        s1, s2 = src / "networks" / f"{f.name[:14]}_update1.graphml", src / "networks" / f"{f.name[:14]}_update2.graphml"
        r_single = ari(lab(s1), lab(s2)) if s1.exists() and s2.exists() else np.nan
        rows[first] = (r_avg, r_single)
    out = [f"{d.name}: 같은 창 분할 ARI (평균 묶음 1–25 vs 26–50 | 단일 batch 1 vs 2)"]
    for a, b in [(1, 50), (51, 100), (101, 150), (151, 200)]:
        v = [rows[k] for k in rows if a <= k <= b]
        out.append(f"  step {a:3d}-{b:3d}: {np.mean([x[0] for x in v]):.3f} | {np.nanmean([x[1] for x in v]):.3f}")
    sel = []
    for L in (50, 75, 100, 150, 200):
        f1, f2 = d / f"avg01-25_L{L:04d}_analysis/selection.json", d / f"avg26-50_L{L:04d}_analysis/selection.json"
        if f1.exists() and f2.exists():
            p1, p2 = json.loads(f1.read_text()), json.loads(f2.read_text())
            sel.append(f"L={L}: ARI {ari([p1['partition'][n] for n in nodes], [p2['partition'][n] for n in nodes]):.3f} "
                       f"(기준 {Path(p1['reference']).name[:14]} vs {Path(p2['reference']).name[:14]})")
    out.append("  기준 네트워크 분할: " + "; ".join(sel))
    print("\n".join(out), flush=True)

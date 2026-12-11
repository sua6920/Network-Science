"""현재 엣지 점수 vs 하이퍼그래디언트 신호 h_i(t) = −g_i(θ(t))·u_i(t) 상관 비교 (검증 배치 1).
u_i(t) = W_i(t) − W_i(t−1) (입력 가중치 행). 원본 파이프라인은 건드리지 않음.
사용: python analysis/hypergrad_edge_compare.py <run 폴더>"""
import sys, itertools, csv
from pathlib import Path
import numpy as np, torch, networkx as nx
from scipy.stats import spearmanr
from sklearn.metrics import adjusted_rand_score

run = Path(sys.argv[1]); probe = "update1"; wd = 5; T = 1000; thr = 0.5
nodes = [f"n{i}" for i in range(1, 41)]
where = {f"n{i}": ("layer1.weight", i-1) for i in range(1, 11)}
where |= {f"n{i}": ("layer2.weight", i-11) for i in range(11, 31)}
where |= {f"n{i}": ("layer3.weight", i-31) for i in range(31, 41)}
pairs = list(itertools.combinations(nodes, 2))

W = [torch.load(run/"weights"/f"step_{t:04d}.pt")["state_dict"] for t in range(T+1)]
with_bias = "--bias" in sys.argv  # 편향 항 −g_b·u_b 포함 여부
cache = run/"hypergrad_update1.npy"
H = np.zeros((T, 40))
if cache.exists():
    H = np.load(cache)
for t in range(1, T+1):
    if cache.exists(): break
    g = torch.load(run/"gradients"/f"step_{t:04d}.pt")[probe]
    for k, n in enumerate(nodes):
        key, i = where[n]; u = W[t][key][i] - W[t-1][key][i]
        H[t-1, k] = -(g[n].double() @ u.double()).item()
if not cache.exists(): np.save(cache, H)
print(f"h(가중치) : {H.shape}, 양수 비율 {np.mean(H>0):.3f}")
if with_bias:
    Hb = np.zeros((T, 40))
    for t in range(1, T+1):
        gb = torch.load(run/"bias_gradients"/f"step_{t:04d}.pt")[probe]
        for k, n in enumerate(nodes):
            key, i = where[n]; key = key.replace("weight", "bias")
            Hb[t-1, k] = -(gb[n].double() * (W[t][key][i] - W[t-1][key][i]).double()).item()
    np.save(run/"hypergrad_bias_update1.npy", Hb)
    Hf = H + Hb
    share = np.abs(Hb) / (np.abs(H) + np.abs(Hb) + 1e-30)
    flip = np.sign(Hf) != np.sign(H)
    print("== 편향 항의 효과 (층별: |편향항|/(|가중치항|+|편향항|) 중앙값, 부호 뒤집힘 비율, h_W와 h_W+b 시계열 상관 중앙값)")
    for name, sl in [("층1 n1-10", slice(0, 10)), ("층2 n11-30", slice(10, 30)), ("층3 n31-40", slice(30, 40)), ("전체", slice(0, 40))]:
        cc = [np.corrcoef(H[:, k], Hf[:, k])[0, 1] for k in range(40)[sl]]
        print(f"  {name:10s} 비중 {np.median(share[:, sl]):.3f}  부호 뒤집힘 {flip[:, sl].mean():.3f}  상관 {np.median(cc):.3f}")
    H = Hf
    print(f"이후 비교는 h = 가중치항 + 편향항 사용. 양수 비율 {np.mean(H>0):.3f}")

def corr(x, y):
    if np.ptp(x) == 0 or np.ptp(y) == 0: return np.nan
    return np.corrcoef(x, y)[0, 1]

def louvain(scores):
    G = nx.Graph(); G.add_nodes_from(nodes)
    for (a, b), s in zip(pairs, scores):
        if s > thr: G.add_edge(a, b, weight=s)
    comms = nx.community.louvain_communities(G, weight="weight", seed=42) if G.number_of_edges() else [{n} for n in G]
    lab = {n: k for k, c in enumerate(comms) for n in c}
    return np.array([lab[n] for n in nodes]), G.number_of_edges()

rows = []; parts_cur, parts_h = [], []
for w, first in enumerate(range(1, T+1, wd)):
    last = first + wd - 1
    with open(run/"edges"/f"steps{first:04d}-{last:04d}_{probe}.csv") as f:
        cur = {(r["i"], r["j"]): float(r["score"]) if r["score"] not in ("", "nan") else np.nan for r in csv.DictReader(f)}
    cs = np.array([cur[p] for p in pairs])
    Hw = H[first-1:last]
    hs = np.array([corr(Hw[:, nodes.index(a)], Hw[:, nodes.index(b)]) for a, b in pairs])
    ok = np.isfinite(cs) & np.isfinite(hs)
    rho = spearmanr(cs[ok], hs[ok])[0] if ok.sum() > 10 else np.nan
    ec, eh = cs > thr, hs > thr
    jac = (ec & eh).sum() / max(1, (ec | eh).sum())
    pc, nc = louvain(np.nan_to_num(cs, nan=-1)); ph, nh = louvain(np.nan_to_num(hs, nan=-1))
    parts_cur.append(pc); parts_h.append(ph)
    rows.append((rho, jac, nc, nh, adjusted_rand_score(pc, ph), len(set(pc)), len(set(ph))))
R = np.array(rows, float)
print("\n== 창 200개 평균 (중앙값)")
for k, name in enumerate(["점수 순위상관 ρ(현재, h)", "엣지 Jaccard 겹침", "엣지 수 현재", "엣지 수 h", "분할 ARI(현재, h)", "커뮤니티 수 현재", "커뮤니티 수 h"]):
    print(f"  {name:24s} {np.nanmean(R[:,k]):.3f} ({np.nanmedian(R[:,k]):.3f})")

# 목적 타당도: 창 w의 분할로 묶은 그룹이 다음 창(w+1)에서 h 부호가 얼마나 일관되는가
# 그룹 C의 다음 창 h 합 부호와 구성 뉴런 각각의 h 합 부호 일치율 (그룹 크기 가중), 무작위 분할(같은 크기) 대비
rng = np.random.default_rng(42)
def coherence(lab, Hn):
    s = np.sign(Hn.sum(0)); tot = agree = 0
    for c in set(lab):
        m = lab == c
        if m.sum() < 2: continue
        cs = np.sign(Hn[:, m].sum())
        agree += (s[m] == cs).sum(); tot += m.sum()
    return agree / tot if tot else np.nan
def h_corr_within(lab, Hn):
    vals = [corr(Hn[:, i], Hn[:, j]) for i, j in itertools.combinations(range(40), 2) if lab[i] == lab[j]]
    vals = [v for v in vals if np.isfinite(v)]
    return np.mean(vals) if vals else np.nan
out = {"현재": [], "h": [], "무작위(현재 크기)": [], "무작위(h 크기)": []}
outc = {k: [] for k in out}
for w in range(len(parts_cur) - 1):
    Hn = H[(w+1)*wd:(w+2)*wd]
    for name, lab in [("현재", parts_cur[w]), ("h", parts_h[w]),
                      ("무작위(현재 크기)", rng.permutation(parts_cur[w])), ("무작위(h 크기)", rng.permutation(parts_h[w]))]:
        out[name].append(coherence(lab, Hn)); outc[name].append(h_corr_within(lab, Hn))
print("\n== 다음 창에서 그룹 내 h 부호 일치율 / 그룹 내 h 상관 평균 (창 199개 평균)")
for k in out:
    print(f"  {k:16s} 부호 일치 {np.nanmean(out[k]):.3f}   h 상관 {np.nanmean(outc[k]):.3f}")

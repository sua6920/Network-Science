"""진단: 스냅샷 1장을 고르는 대신, step 1–L의 모든 스냅샷에서 '같은 커뮤니티에 묶인 빈도'(공동배정 행렬)로
합의 분할을 만들면 batch 묶음(1–25 vs 26–50) 간 일치도가 올라가는가.
합의 분할: 공동배정 빈도 C_ij를 가중치로 한 완전그래프에 Louvain(seed 42). C_ij ≤ 0.5인 쌍은 엣지 제외.
"""
from pathlib import Path
import numpy as np, networkx as nx, itertools
from sklearn.metrics import adjusted_rand_score as ari
nodes = [f"n{i}" for i in range(1, 41)]
def lab(path):
    g = nx.read_graphml(path)
    cs = nx.community.louvain_communities(g, weight="weight", seed=42) if g.number_of_edges() else [{n} for n in g]
    m = {n: k for k, c in enumerate(cs) for n in c}; return np.array([m[n] for n in nodes])
def consensus(d, pr, L):
    Ls = [lab(f) for f in sorted((d / "networks").glob(f"steps*_{pr}.graphml")) if int(f.name[5:9]) <= L]
    C = np.mean([(l[:, None] == l[None, :]) for l in Ls], axis=0)
    g = nx.Graph(); g.add_nodes_from(range(40))
    for i, j in itertools.combinations(range(40), 2):
        if C[i, j] > 0.5: g.add_edge(i, j, weight=C[i, j])
    cs = nx.community.louvain_communities(g, weight="weight", seed=42)
    m = {n: k for k, c in enumerate(cs) for n in c}; lab_ = [m[i] for i in range(40)]
    return lab_, sorted(map(len, cs), reverse=True)
for d in sorted(Path("outputs/v3_avgnet").glob("seed*"), key=lambda p: int(p.name[4:])):
    row = []
    for L in (100, 150, 200):
        a, sa = consensus(d, "avg01-25", L); b, sb = consensus(d, "avg26-50", L)
        row.append(f"L={L}: ARI {ari(a, b):.3f} (크기 {sa} vs {sb})")
    print(d.name, "; ".join(row), flush=True)

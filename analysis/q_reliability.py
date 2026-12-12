"""R2 입력 q̄(커뮤니티 평균 방향 유지도)의 커뮤니티 간 차이가 재현되는지: probe 절반(1–25 vs 26–50), 시간 절반(976–988 vs 988–1000) 분할 비교.
사용: python analysis/q_reliability.py outputs/run_v2_seed0_* ..."""
import sys, json
from pathlib import Path
import numpy as np, torch
L = 1000; K = 25
for run in map(Path, sys.argv[1:]):
    sel = json.loads((run / "probe1_analysis" / "selection.json").read_text())
    lab = sel["partition"]; nodes = list(lab)
    G = [torch.load(run / "gradients" / f"step_{t:04d}.pt") for t in range(L - K + 1, L + 1)]
    def q_of(probes, tsl):
        out = {}
        for n in nodes:
            v = []
            for p in probes:
                g = torch.stack([G[t][p][n] for t in tsl]).double()
                num = (g[:-1] * g[1:]).sum(1); den = g[:-1].norm(dim=1) * g[1:].norm(dim=1); ok = den > 0
                v += (num[ok] / den[ok]).tolist()
            out[n] = np.mean(v) if v else np.nan
        return out
    comms = {}
    for n, c in lab.items(): comms.setdefault(c, []).append(n)
    big = [m for m in comms.values() if len(m) >= 2]
    def cq(q): return np.array([np.nanmean([q[n] for n in m]) for m in big])
    P1 = [f"update{i}" for i in range(1, 26)]; P2 = [f"update{i}" for i in range(26, 51)]
    full = cq(q_of(P1 + P2, range(K)))
    a, b = cq(q_of(P1, range(K))), cq(q_of(P2, range(K)))
    c, d = cq(q_of(P1 + P2, range(13))), cq(q_of(P1 + P2, range(12, K)))
    # 뉴런 수준 분산 대비 커뮤니티 간 분산 (순열 검정: 라벨 섞기 1000회)
    qn = q_of(P1 + P2, range(K)); live = [n for n in nodes if qn[n] > 0]
    sizes = [len([n for n in m if n in live]) for m in big]
    obs = np.var([np.mean([qn[n] for n in m if n in live]) for m in big])
    rng = np.random.default_rng(0); null = []
    for _ in range(1000):
        perm = rng.permutation(live); i = 0; means = []
        for s in sizes: means.append(np.mean([qn[n] for n in perm[i:i+s]])); i += s
        null.append(np.var(means))
    p = np.mean(np.array(null) >= obs)
    print(f"seed {run.name.split('_')[2]}: 1−q̄ {np.round(1-full,4).tolist()} | probe 절반 {np.round(1-a,4).tolist()} vs {np.round(1-b,4).tolist()} | 시간 절반 {np.round(1-c,4).tolist()} vs {np.round(1-d,4).tolist()} | 순위 일치(probe) {np.array_equal(np.argsort(a), np.argsort(b))} (시간) {np.array_equal(np.argsort(c), np.argsort(d))} | 커뮤니티 간 차이 순열 p={p:.3f}")

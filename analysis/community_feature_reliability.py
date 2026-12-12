"""학습률 배정 후보 특징이 커뮤니티 간에 재현성 있게 다른지 검정 (기준 분할 = 각 seed의 core 선정 분할, L=1000).
관측: step 1000−K+1..1000, probe 1–50. 특징(뉴런 단위 → 커뮤니티 평균, BB는 커뮤니티 합산):
 trend  : 정규화 크기 s/mean(s)의 기울기 (+면 그래디언트가 커지는 중)
 osc    : Δs의 lag-1 자기상관 (−면 진동)
 vol    : std(Δs)/mean(s)
 turn   : log(1−q) (방향 변화율)
 bb     : 곡률 λ_C = Σ u·Δg / Σ‖u‖² (u: 실제 가중치 이동, Δg: 같은 probe 그래디언트 변화) → 최적 lr ∝ 1/λ
검정: (1) 순열 p: 같은 크기 무작위 그룹 대비 커뮤니티 간 분산 (1000회)  (2) 반분 일치: probe 1–25 vs 26–50, 시간 앞/뒤 절반에서 커뮤니티 편차 부호 일치율
사용: python analysis/community_feature_reliability.py K run[:gradient_dir] ..."""
import sys, json
from pathlib import Path
import numpy as np, torch
K = int(sys.argv[1]); L = 1000
where = {f"n{i}": ("layer1.weight", i-1) for i in range(1, 11)} | {f"n{i}": ("layer2.weight", i-11) for i in range(11, 31)} | {f"n{i}": ("layer3.weight", i-31) for i in range(31, 41)}
FEATS = ["trend", "osc", "vol", "turn", "bb"]
rng = np.random.default_rng(0)
summary = {f: [] for f in FEATS}
for arg in sys.argv[2:]:
    run, gdir = (arg.split(":") + [None])[:2]; run = Path(run); gdir = Path(gdir) if gdir else run / "gradients"
    seed = json.loads((run / "config.json").read_text())["seed"]
    lab = json.loads((run / "probe1_analysis" / "selection.json").read_text())["partition"]; nodes = list(lab)
    ts = list(range(L - K + 1, L + 1))
    G = [torch.load(gdir / f"step_{t:04d}.pt") for t in ts]
    W = [torch.load(run / "weights" / f"step_{t:04d}.pt")["state_dict"] for t in range(L - K, L + 1)]
    probes = [f"update{i}" for i in range(1, 51)]
    # 뉴런 × probe × 시간 배열
    S = np.zeros((40, 50, K)); TURN = np.full((40, 50, K - 1), np.nan); BBn = np.zeros((40, 50, K - 1)); BBd = np.zeros((40, 50, K - 1))
    for i, n in enumerate(nodes):
        key, r = where[n]
        U = [(W[k + 1][key][r] - W[k][key][r]).double() for k in range(K + 1 - 1)]  # U[k] = θ(ts[k]) − θ(ts[k]−1)
        for j, p in enumerate(probes):
            g = torch.stack([Gt[p][n] for Gt in G]).double()
            S[i, j] = g.norm(dim=1).numpy()
            den = g[:-1].norm(dim=1) * g[1:].norm(dim=1); num = (g[:-1] * g[1:]).sum(1)
            TURN[i, j] = np.where(den > 0, np.log(np.clip(1 - (num / den.clamp_min(1e-30)).numpy(), 1e-12, None)), np.nan)
            dg = g[1:] - g[:-1]                                   # g(ts[k+1]) − g(ts[k])
            u = torch.stack(U[1:K])                                # θ(ts[k+1]) − θ(ts[k])
            BBn[i, j] = (u * dg).sum(1).numpy(); BBd[i, j] = (u * u).sum(1).numpy()
    live = [i for i in range(40) if S[i].mean() > 0]
    def neuron_feats(js, ks):
        s = S[:, js][:, :, ks]; f = {}
        sn = s / np.where(s.mean(2, keepdims=True) > 0, s.mean(2, keepdims=True), np.nan)
        x = np.arange(len(ks)) - (len(ks) - 1) / 2
        f["trend"] = np.nanmean((sn * x).sum(2) / (x ** 2).sum(), 1)
        ds = np.diff(s, axis=2)
        a, b = ds[:, :, :-1], ds[:, :, 1:]
        ac = ((a - a.mean(2, keepdims=True)) * (b - b.mean(2, keepdims=True))).mean(2) / (a.std(2) * b.std(2) + 1e-30)
        f["osc"] = np.nanmean(ac, 1)
        f["vol"] = np.nanmean(ds.std(2) / (s.mean(2) + 1e-30), 1)
        f["turn"] = np.nanmean(TURN[:, js][:, :, ks[:-1]], (1, 2))
        f["bb_num"] = BBn[:, js][:, :, ks[:-1]].sum((1, 2)); f["bb_den"] = BBd[:, js][:, :, ks[:-1]].sum((1, 2))
        return f
    def comm_vals(f, groups):
        out = {}
        for name in FEATS[:-1]: out[name] = np.array([np.nanmean(f[name][g]) for g in groups])
        out["bb"] = np.array([f["bb_num"][g].sum() / f["bb_den"][g].sum() for g in groups])
        return out
    comms = {}
    for i, n in enumerate(nodes):
        if i in live: comms.setdefault(lab[n], []).append(i)
    groups = [g for g in comms.values() if len(g) >= 2]
    full = neuron_feats(range(50), list(range(K)))
    obs = comm_vals(full, groups)
    sizes = [len(g) for g in groups]
    null = {f: [] for f in FEATS}
    for _ in range(1000):
        perm = rng.permutation(live); gg, i0 = [], 0
        for s_ in sizes: gg.append(list(perm[i0:i0 + s_])); i0 += s_
        v = comm_vals(full, gg)
        for f in FEATS: null[f].append(np.var(v[f]))
    halves = [(range(25), range(25, 50), "probe"), ]
    hA = comm_vals(neuron_feats(range(25), list(range(K))), groups); hB = comm_vals(neuron_feats(range(25, 50), list(range(K))), groups)
    tA = comm_vals(neuron_feats(range(50), list(range(K // 2 + 1))), groups); tB = comm_vals(neuron_feats(range(50), list(range(K // 2, K))), groups)
    def agree(x, y): return float(np.mean(np.sign(x - x.mean()) == np.sign(y - y.mean())))
    print(f"seed {seed} (커뮤니티 {len(groups)}개, 크기 {sizes}, 죽은 뉴런 {40 - len(live)}개)")
    for f in FEATS:
        p = float(np.mean(np.array(null[f]) >= np.var(obs[f])))
        pa, ta = agree(hA[f], hB[f]), agree(tA[f], tB[f])
        summary[f].append((p, pa, ta))
        print(f"  {f:5s} 값 {np.round(obs[f], 5).tolist()} | 순열 p={p:.3f} | 반분 일치 probe {pa:.2f} 시간 {ta:.2f}")
print(f"\n== 요약 (K={K}): seed별 [순열 p<0.05 이고 probe·시간 반분 모두 일치(1.0)] 개수")
for f in FEATS:
    ok = sum(1 for p, pa, ta in summary[f] if p < 0.05 and pa == 1 and ta == 1)
    print(f"  {f:5s}: {ok}/{len(summary[f])}  (p<0.05: {sum(p < 0.05 for p, _, _ in summary[f])}, 평균 p {np.mean([p for p, _, _ in summary[f]]):.3f})")

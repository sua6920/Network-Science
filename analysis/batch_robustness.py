"""batch(검증 probe) 의존성 점검 (2026-12-12).
1) seed 0–3: probe 1–5 각각으로 고른 기준 네트워크 분할의 ARI (selection.json 사용)
2) seed 0: 같은 step·같은 뉴런에서 서로 다른 val batch(probe 1–10) 그래디언트 방향 코사인, 시기별
3) seed 0: step 901–1000 뉴런별 s, Δs 시계열의 batch 간 상관
사용: python analysis/batch_robustness.py
"""
import glob, itertools, json, collections
from math import comb
import numpy as np, torch

def ari(a, b):
    ct = collections.Counter(zip(a, b)); A = collections.Counter(a); B = collections.Counter(b); n = len(a)
    s = sum(comb(v, 2) for v in ct.values()); sa = sum(comb(v, 2) for v in A.values()); sb = sum(comb(v, 2) for v in B.values())
    e = sa * sb / comb(n, 2); m = (sa + sb) / 2
    return (s - e) / (m - e) if m != e else 1.0

nodes = [f"n{i}" for i in range(1, 41)]
print("== 1) batch별 기준 네트워크 분할 일치도 (L=1000) ==")
for run in sorted(glob.glob("outputs/run_v2_seed[0-3]_*/")):
    P, ref, core = {}, {}, {}
    for pr in range(1, 6):
        d = json.load(open(run + ("probe1_analysis" if pr == 1 else f"update{pr}_L1000_analysis") + "/selection.json"))
        P[pr] = [d["partition"][n] for n in nodes]; ref[pr] = d["reference"].split("/")[-1].split("_")[0]; core[pr] = d["core"]
    print(run.split("_")[2], "기준:", [ref[p] for p in P], "core:", [core[p] for p in P])
    print("   ARI probe1 vs 2..5:", [round(ari(P[1], P[p]), 3) for p in range(2, 6)],
          " 모든 쌍 평균:", round(np.mean([ari(P[i], P[j]) for i, j in itertools.combinations(range(1, 6), 2)]), 3))

run = glob.glob("outputs/run_v2_seed0_*/")[0]
pr = [f"update{i}" for i in range(1, 11)]
print("\n== 2) seed 0: batch 간 그래디언트 방향 코사인 (같은 step·뉴런, probe 1–10) ==")
for a, b in [(1, 20), (21, 100), (101, 200), (201, 400), (401, 600), (601, 800), (801, 1000)]:
    cos = []
    for t in range(a, b + 1, max(1, (b - a) // 20)):
        G = torch.load(f"{run}gradients/step_{t:04d}.pt")
        for n in nodes:
            v = torch.stack([G[p][n].flatten().double() for p in pr]); nr = v.norm(dim=1); ok = nr > 0; v = v[ok] / nr[ok, None]
            if len(v) > 1: cos += (v @ v.T)[np.triu_indices(len(v), 1)].tolist()
    print(f"step {a:4d}-{b:4d}: 평균 {np.mean(cos):.3f}, 중앙 {np.median(cos):.3f}, 10–90% [{np.percentile(cos,10):.3f}, {np.percentile(cos,90):.3f}]")

print("\n== 3) seed 0, step 901–1000: 뉴런별 s·Δs 시계열의 batch 간 상관 ==")
S = {p: {n: [] for n in nodes} for p in pr}
for t in range(901, 1001):
    G = torch.load(f"{run}gradients/step_{t:04d}.pt")
    for p in pr:
        for n in nodes: S[p][n].append(G[p][n].double().norm().item())
for name, f in [("s", lambda M: M), ("Δs", lambda M: np.diff(M, axis=1))]:
    r = []
    for n in nodes:
        C = np.corrcoef(f(np.array([S[p][n] for p in pr]))); r += C[np.triu_indices(len(pr), 1)].tolist()
    print(f"{name}: 평균 {np.nanmean(r):.3f}, 중앙 {np.nanmedian(r):.3f}")

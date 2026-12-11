"""N_ℓ(길이 ℓ 이상 run 수)와 공백 허용(gap ≤ g 병합) 지표가 의미 있는지 v2 update1 분할로 검사.
원본 파이프라인 파일은 건드리지 않음. 사용: python analysis/run_metric_check.py <run 폴더>"""
import sys, pickle, itertools
from pathlib import Path
import numpy as np
from scipy.stats import spearmanr

run = Path(sys.argv[1])
series = pickle.load(open(run / "probe1_analysis.pkl", "rb"))["series"]
nodes = [f"n{i}" for i in range(1, 41)]
lab = np.array([[next(k for k, c in enumerate(comms) if n in c) for n in nodes] for _, comms in series])  # T x 40
T = len(lab)
pairs = list(itertools.combinations(range(40), 2))
rng = np.random.default_rng(42)
import json
RES = {}

def co(L):  # T x 780 bool
    return np.stack([L[:, a] == L[:, b] for a, b in pairs], axis=1)

def runs(x):
    d = np.diff(np.r_[0, x.astype(int), 0]); s = np.flatnonzero(d == 1); e = np.flatnonzero(d == -1)
    return s, e  # run [s,e)

def merge(x, g):  # gap ≤ g 인 내부 공백을 1로 채움
    x = x.copy(); s, e = runs(x)
    for i in range(1, len(s)):
        if s[i] - e[i-1] <= g: x[e[i-1]:s[i]] = True
    return x

def feats(X, g, l):
    out = []
    for k in range(X.shape[1]):
        x = merge(X[:, k], g) if g else X[:, k]
        s, e = runs(x); L = e - s
        out.append(((L >= l).sum(), L.max(initial=0), X[:, k].mean()))
    return np.array(out, float)  # N_l, longest, coverage(원본)

def null_lab():  # 스냅샷마다 노드 라벨을 독립적으로 섞음 (커뮤니티 크기 유지, 시간 상관 제거)
    return np.stack([rng.permutation(r) for r in lab])

X = co(lab)
NPERM = 200
nulls = [co(null_lab()) for _ in range(NPERM)]

# 1) run·공백 길이 분포: 관측 vs null
def lengths(Xs):
    R, G = [], []
    for k in range(Xs.shape[1]):
        s, e = runs(Xs[:, k]); R += list(e - s); G += list(s[1:] - e[:-1])
    return np.array(R), np.array(G)
R, G = lengths(X); Rn, Gn = lengths(np.concatenate(nulls[:20], axis=1))
RES["run_len"] = {"obs": np.bincount(np.minimum(R, 10))[1:].tolist(), "null": (np.bincount(np.minimum(Rn, 10))[1:] / 20).tolist()}
RES["gap_len"] = {"obs": np.bincount(np.minimum(G, 10))[1:].tolist(), "null": (np.bincount(np.minimum(Gn, 10))[1:] / 20).tolist()}
print("== run 길이 (스냅샷) 분포: 관측 / null")
for v in [1, 2, 3, 4, 6, 10]:
    print(f"  run={v}{'+' if v==10 else ''}: {np.mean(R>=v if v==10 else R==v):.3f} / {np.mean(Rn>=v if v==10 else Rn==v):.3f}")
print("== 공백(gap) 길이 분포: 관측 / null")
for v in [1, 2, 3, 5, 10]:
    print(f"  gap={v}{'+' if v==10 else ''}: {np.mean(G>=v if v==10 else G==v):.3f} / {np.mean(Gn>=v if v==10 else Gn==v):.3f}")
print(f"  run 수 {len(R)}, 공백 수 {len(G)}; null 평균 run 수 {len(Rn)/20:.0f}")

# 2) 쌍별 유의성: 지표 > null 95분위 인 쌍 수와 그 쌍이 덮는 뉴런 수
print("\n== 쌍별 유의성 (null 200회, 쌍마다 상위 5% 초과), 덮는 뉴런 수")
print(" g  l | N_l 유의쌍 뉴런 | longest 유의쌍 뉴런 | N_l 평균(관측/null)")
for g in [0, 1, 2]:
    for l in [1, 2, 3, 4]:
        F = feats(X, g, l); Fn = np.stack([feats(N, g, l) for N in nulls[:NPERM]])
        res = []
        for j in (0, 1):
            thr = np.quantile(Fn[:, :, j], 0.95, axis=0)
            sig = F[:, j] > thr
            cov = len({i for k in np.flatnonzero(sig) for i in pairs[k]})
            res.append((sig.sum(), cov))
        RES.setdefault("sig", []).append(dict(g=g, l=l, n_sig=int(res[0][0]), neurons=int(res[0][1]), longest_sig=int(res[1][0])))
        print(f" {g}  {l} | {res[0][0]:4d} {res[0][1]:3d} | {res[1][0]:4d} {res[1][1]:3d} | {F[:,0].mean():.2f}/{Fn[:,:,0].mean():.2f}")

# 3) 예측 타당도: 앞 100장 지표 → 뒤 100장 동시소속률 (Spearman)
print("\n== 앞 100장 지표로 뒤 100장 동시소속률 예측 (Spearman ρ, 780쌍)")
half = T // 2; Xa, Xb = X[:half], X[half:]; future = Xb.mean(0)
def returns(x):
    s, _ = runs(x); return max(0, len(s) - 1)
cand = {"coverage(앞)": Xa.mean(0), "returns(원본)": np.array([returns(Xa[:, k]) for k in range(780)])}
for g in [0, 1, 2]:
    for l in [1, 2, 3, 4]:
        cand[f"N_l g={g} l={l}"] = feats(Xa, g, l)[:, 0]
    cand[f"longest g={g}"] = feats(Xa, g, 1)[:, 1]
for k, v in cand.items():
    r, p = spearmanr(v, future); print(f"  {k:18s} ρ={r:.3f}"); RES.setdefault("rho", {})[k] = r
# coverage를 통제한 부분 순위상관 (지표가 단순 빈도 이상의 정보를 주는지)
from scipy.stats import rankdata
def partial(a, b, c):
    a, b, c = map(rankdata, (a, b, c))
    ra = a - np.polyval(np.polyfit(c, a, 1), c); rb = b - np.polyval(np.polyfit(c, b, 1), c)
    return np.corrcoef(ra, rb)[0, 1]
print("== 앞 100장 coverage 통제 후 부분 ρ")
for k, v in cand.items():
    if k != "coverage(앞)":
        pr = partial(v, future, Xa.mean(0)); RES.setdefault("partial", {})[k] = pr
        print(f"  {k:18s} ρ|cov={pr:.3f}")

# 4) v2 선정 core {n7,n12,n17}
idx = [6, 11, 16]; x = (lab[:, idx] == lab[:, idx[:1]]).all(1)
for g in [0, 1, 2]:
    xm = merge(x, g) if g else x; s, e = runs(xm); L = e - s
    print(f"\ncore n7,n12,n17 g={g}: run 수 {len(L)}, 길이 분포 {np.bincount(L)[1:].tolist()}, 최장 {L.max()}장, coverage {x.mean():.3f}")

Path("analysis/results").mkdir(parents=True, exist_ok=True)
Path("analysis/results/run_metric_check_v2seed42.json").write_text(json.dumps(RES, ensure_ascii=False, indent=1, default=float))

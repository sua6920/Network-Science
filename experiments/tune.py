"""학습률 튜닝 비교 실험 (SGD·Adam). 2026-12-12 사용자 결정:
 "골라진 네트워크 기준으로 배당하고 val(step 1000 이후) 돌리고, 다시 고쳐서 또 val 돌리는" 반복 튜닝.

절차 (분기: weights/step_L, Adam은 optimizer/step_L 상태도 이어받음, SGD는 상태 없음)
 1) 전역 학습률: 단일 학습률 격자(×2 간격)를 튜닝 세트에서 평가해 최선 선택 → 'single' 조건.
 2) 그룹 학습률: 전역 최선 학습률에서 출발, 그룹마다 배수 후보 ×{1/4,1/2,2,4}를 차례로 시험해
    튜닝 목적함수가 좋아지면 채택 (좌표 탐색, PASSES회 반복). 모든 그룹 방식에 같은 규칙.
    - network: 지정한 분할(기본: probe1 기준 그래프의 Louvain 분할)
    - layer: 층별 3그룹 (흔한 기준선)
    - random00..: network와 같은 그룹 크기의 무작위 분할 (같은 튜닝 예산)
    - r2: network 분할 + 기존 R2 배수(튜닝 없음, 전역 최선 학습률 위에)
 - layernet: 층 × 커뮤니티 교차 세분 / layerrandNN: 층 안에서 라벨을 섞은 같은 크기 무작위 세분 (2026-12-13 사용자 승인)
 - default: 튜닝 없음 (Adam 0.001, SGD 0.1) — 적응형 기본값 기준선
 3) 최종 평가: 튜닝된 설정으로 FINAL_STEPS 학습, 배치 순서 r=0,1,2, 평가 세트에서 20 step마다 NLL·정확도.
세트 (데이터 분할은 v2와 동일):
 - 튜닝 세트: --tune-probes (v3 기본 운용: 네트워크 probe 1–25 → 튜닝 26–50, 네트워크 26–50 → 튜닝 1–25)
 - 평가 세트: val 1500–2999 (probe 51–100) + test 1,000 = 2,500장 (compare.py와 동일)
 - 튜닝 목적함수: 튜닝 세트 NLL의 20 step 간격 평균 (step 20..HORIZON), 배치 순서 r=0
"""
import argparse, json, math, time
from pathlib import Path
import numpy as np, torch
from torch import nn
from torch.utils.data import DataLoader, random_split, Subset, ConcatDataset
from torchvision.datasets import MNIST
from torchvision.transforms import ToTensor

p = argparse.ArgumentParser()
p.add_argument("--run", type=Path, required=True)
p.add_argument("--opt", choices=["sgd", "adam"], required=True)
p.add_argument("--grouping", required=True, help="single | network | layer | randomNN | r2")
p.add_argument("--partition", type=Path, default=None, help="node->label JSON (기본: run/probe1_analysis/selection.json의 partition)")
p.add_argument("--end", type=int, default=1000)
p.add_argument("--horizon", type=int, default=1000)
p.add_argument("--passes", type=int, default=2)
p.add_argument("--final-steps", type=int, default=2000)
p.add_argument("--orders", default="0,1,2")
p.add_argument("--out", type=Path, required=True)
p.add_argument("--tune-probes", default="2-50", help="튜닝 채점 세트 probe 범위 (네트워크 측정에 쓴 probe와 겹치지 않게)")
p.add_argument("--tag", default="", help="출력 파일명 꼬리표 (예: 네트워크 측정 묶음)")
a = p.parse_args()
torch.set_num_threads(1)
a.out.mkdir(parents=True, exist_ok=True)
cfg = json.loads((a.run / "config.json").read_text()); SEED, L = cfg["seed"], a.end

nodes = [f"n{i}" for i in range(1, 41)]
where = {f"n{i}": ("layer1", i - 1) for i in range(1, 11)}
where |= {f"n{i}": ("layer2", i - 11) for i in range(11, 31)}
where |= {f"n{i}": ("layer3", i - 31) for i in range(31, 41)}

class MLP(nn.Module):
    def __init__(self):
        super().__init__()
        self.layer1, self.layer2, self.layer3 = nn.Linear(784, 10), nn.Linear(10, 20), nn.Linear(20, 10)
    def forward(self, x):
        return self.layer3(torch.relu(self.layer2(torch.relu(self.layer1(x.flatten(1))))))

data = MNIST(root="./data/", download=False, train=False, transform=ToTensor())
train, val, test = random_split(data, [0.6, 0.3, 0.1], generator=torch.Generator().manual_seed(42))
load = lambda ds: next(iter(DataLoader(ds, batch_size=len(ds))))
TRX, TRY = load(train)
_tidx = [i for r_ in a.tune_probes.split(",") for k in range(int(r_.split("-")[0]), int(r_.split("-")[-1]) + 1)
         for i in range((k - 1) * 30, k * 30)]  # probe k = val[(k-1)*30 : k*30]; "1-10,21-50" 형식 허용
TUX, TUY = load(Subset(val, _tidx))
EVX, EVY = load(ConcatDataset([Subset(val, range(1500, 3000)), test]))
TEX, TEY = load(test)
crit = nn.CrossEntropyLoss()

part_path = a.partition or (a.run / "probe1_analysis" / "selection.json")
pj = json.loads(Path(part_path).read_text()); net_lab = {n: int(c) for n, c in (pj.get("partition", pj)).items()}

def groups_of(lab):
    g = {}
    for n in nodes: g.setdefault(lab[n], []).append(n)  # 라벨은 int 또는 (층, 커뮤니티)
    return sorted(g.values(), key=lambda m: (-len(m), m))

if a.grouping in ("network", "r2"):
    groups = groups_of(net_lab)
elif a.grouping == "layer":
    groups = [[n for n in nodes if where[n][0] == l] for l in ("layer1", "layer2", "layer3")]
elif a.grouping.startswith("random"):
    k = int(a.grouping[6:]); rng = np.random.default_rng(SEED * 1000 + 7 + k)
    groups = groups_of(dict(zip(nodes, rng.permutation([net_lab[n] for n in nodes]).tolist())))
elif a.grouping == "layernet":  # 층 × 네트워크 커뮤니티 교차 (각 층을 커뮤니티로 세분)
    groups = groups_of({n: (where[n][0], net_lab[n]) for n in nodes})
elif a.grouping.startswith("layerrand"):  # 층 안에서만 커뮤니티 라벨을 섞음 → 층별 그룹 크기 구성 동일한 무작위 세분
    k = int(a.grouping[9:]); rng = np.random.default_rng(SEED * 1000 + 500 + k); lab = {}
    for l in ("layer1", "layer2", "layer3"):
        ms = [n for n in nodes if where[n][0] == l]
        for n, c in zip(ms, rng.permutation([net_lab[n] for n in ms]).tolist()): lab[n] = (l, c)
    groups = groups_of(lab)
elif a.grouping in ("single", "default"):
    groups = [nodes]
else:
    raise SystemExit(f"unknown grouping {a.grouping}")

def train_eval(lr, mult, r, steps, X, Y, with_acc=False):
    """mult: node->배수. 반환: [(step, nll, acc, test_acc)] 또는 [(step, nll)]"""
    model = MLP(); model.load_state_dict(torch.load(a.run / "weights" / f"step_{L:04d}.pt")["state_dict"])
    if a.opt == "adam":
        opt = torch.optim.Adam(model.parameters(), lr=lr)
        opt.load_state_dict(torch.load(a.run / "optimizer" / f"step_{L:04d}.pt")); opt.param_groups[0]["lr"] = lr
    else:
        opt = torch.optim.SGD(model.parameters(), lr=lr)
    rows = {}
    for lname in ("layer1", "layer2", "layer3"):
        lay = getattr(model, lname); mv = torch.ones(lay.out_features)
        for n in nodes:
            if where[n][0] == lname: mv[where[n][1]] = mult[n]
        rows[lay.weight] = mv[:, None]; rows[lay.bias] = mv
    uniform = all(abs(v - 1) < 1e-12 for v in mult.values())
    def ev():
        with torch.no_grad():
            o = model(X); out = [crit(o, Y).item()]
            if with_acc: out += [(o.argmax(1) == Y).float().mean().item(), (model(TEX).argmax(1) == TEY).float().mean().item()]
            return out
    g = torch.Generator().manual_seed(SEED * 1000 + r)
    curve = [(0, *ev())]; step = 0
    while step < steps:
        perm = torch.randperm(len(TRX), generator=g)
        for i in range(0, len(perm), 30):
            idx = perm[i:i + 30]; opt.zero_grad()
            loss = crit(model(TRX[idx]), TRY[idx])
            if not torch.isfinite(loss): return curve + [(step + 1, float("inf"))] * 0, True
            loss.backward()
            if uniform: opt.step()
            else:
                before = {q: q.detach().clone() for q in model.parameters()}; opt.step()
                with torch.no_grad():
                    for q in model.parameters(): q.copy_(before[q] + rows[q] * (q - before[q]))
            step += 1
            if step % 20 == 0: curve.append((step, *ev()))
            if step >= steps: break
    return curve, False

evals = []
def objective(lr, mult):
    curve, diverged = train_eval(lr, mult, 0, a.horizon, TUX, TUY)
    v = float("inf") if diverged else float(np.mean([c[1] for c in curve[1:]]))
    if not math.isfinite(v): v = float("inf")
    evals.append(dict(lr=lr, mult={str(i): mult[g[0]] for i, g in enumerate(groups)}, obj=v)); return v

t0 = time.perf_counter()
base_file = a.out / f"base_{a.opt}.json"
ones = {n: 1.0 for n in nodes}
if a.grouping == "default":  # 튜닝 없는 기본 설정 (Adam lr 0.001 = v2 학습과 동일)
    lr, mult = (1e-3 if a.opt == "adam" else 0.1), ones
elif a.grouping == "single":
    grid = [1e-3 * 2 ** k for k in range(-4, 4)] if a.opt == "adam" else [0.1 * 2 ** k for k in range(-5, 3)]
    scores = {lr: objective(lr, ones) for lr in grid}
    best = min(scores, key=scores.get)
    # 격자 끝이 최선이면 한 칸 더
    while best in (min(scores), max(scores)):
        nxt = best / 2 if best == min(scores) else best * 2
        scores[nxt] = objective(nxt, ones)
        if scores[nxt] >= scores[best]: break
        best = nxt
    base_file.write_text(json.dumps(dict(lr=best, grid={str(k): v for k, v in scores.items()})))
    lr, mult = best, ones
else:
    base = json.loads(base_file.read_text()); lr = base["lr"]
    gm = [1.0] * len(groups)
    def m_of(gm): return {n: gm[i] for i, g in enumerate(groups) for n in g}
    if a.grouping == "r2":
        # 기존 R2 배수(compare.py와 같은 정의)를 curves.json에서 그대로 가져옴
        cj = json.loads((a.run / "compare" / f"update1_L{L:04d}" / "curves.json").read_text())
        mult = {n: float(cj["arms"]["core"]["mult"][n]) for n in nodes}
    else:
        cur = objective(lr, m_of(gm))
        for ps in range(a.passes):
            for i in range(len(groups)):
                cand = {}
                for f in (0.25, 0.5, 2.0, 4.0):
                    t = gm.copy(); t[i] *= f; cand[f] = objective(lr, m_of(t))
                f = min(cand, key=cand.get)
                if cand[f] < cur: gm[i] *= f; cur = cand[f]
            print(f"pass {ps+1}: obj {cur:.5f}, mult {np.round(gm, 4).tolist()} ({time.perf_counter()-t0:.0f}s)", flush=True)
        mult = m_of(gm)

final = []
for r in [int(x) for x in a.orders.split(",")]:
    curve, div = train_eval(lr, mult, r, a.final_steps, EVX, EVY, with_acc=True)
    final.append(dict(order=r, curve=curve, diverged=div))
(a.out / f"{a.opt}_{a.grouping}{a.tag}.json").write_text(json.dumps(dict(
    run=str(a.run), seed=SEED, opt=a.opt, grouping=a.grouping, partition=str(part_path), branch_after=L,
    tune_probes=a.tune_probes, horizon=a.horizon, passes=a.passes, lr=lr, groups=groups, mult=mult, n_evals=len(evals), evals=evals,
    final=final, seconds=time.perf_counter() - t0), ensure_ascii=False))
print(f"done {a.opt} {a.grouping}: lr={lr:g}, evals={len(evals)}, {time.perf_counter()-t0:.0f}s", flush=True)

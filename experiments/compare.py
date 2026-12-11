"""비교 실험: 분기 step L 이후 학습률 배정 방식 비교 (docs/comparison_design_v3.md 개정 2).

사용:
  python experiments/compare.py --run outputs/run_v2_seed42_... --probe update1 --end 1000 [--steps 2000]

- 분기: weights/step_L, optimizer/step_L (같은 run) 에서 step L+1부터 학습.
- 배치 순서: Generator(seed*1000 + r), r = 0,1,2. 같은 r 안에서 모든 조건이 같은 순서.
- 평가: 검증 probe 51–100 (val 인덱스 1500–2999) + test 1,000 = 2,500장, 20 step마다 NLL·정확도.
- 학습률 배정 R2 (네트워크 동역학만): probe 1–50, step L-24..L 의 연속 그래디언트 방향 코사인 q의
  뉴런 평균 → 커뮤니티 평균 q̄_C → 커뮤니티 간 z점수 → 배수 2^clip(z,-1,1). 단독 커뮤니티는 1.
  배수는 분기 후 고정. 행별 배수는 Adam 이동량(=lr 비례)에 곱해 적용.
- 조건: adam, adam_hd(β=1e-7, 저장소 노트북 방식), core, last(직전 스냅샷), random×N_RANDOM, shufmult×N_SHUF.
- 지표: auc = 평가 NLL 곡선의 평균(면적/길이), accel = t_adam* / t_method
  (t_adam* = 같은 r의 Adam이 최소 NLL에 처음 도달한 step, t_method = 그 NLL 이하에 처음 도달한 step).
"""
import argparse, json, math, sys, time
from pathlib import Path
import numpy as np, torch, networkx as nx
from torch import nn
from torch.utils.data import DataLoader, random_split, Subset, ConcatDataset
from torchvision.datasets import MNIST
from torchvision.transforms import ToTensor

p = argparse.ArgumentParser()
p.add_argument("--run", type=Path, required=True)
p.add_argument("--probe", default="update1")
p.add_argument("--end", type=int, default=1000)
p.add_argument("--steps", type=int, default=2000)
p.add_argument("--orders", default="0,1,2")
p.add_argument("--n-random", type=int, default=20)
p.add_argument("--n-shuf", type=int, default=5)
p.add_argument("--baselines", default="1", help="0이면 adam/adam_hd 생략 (같은 seed·L의 다른 배치 결과에서 재사용)")
p.add_argument("--out", type=Path, default=None)
a = p.parse_args()
torch.set_num_threads(1)

cfg = json.loads((a.run / "config.json").read_text())
SEED, L = cfg["seed"], a.end
ANALYSIS = "probe1_analysis" if (a.probe, L) == ("update1", 1000) else f"{a.probe}_L{L:04d}_analysis"
sel = json.loads((a.run / ANALYSIS / "selection.json").read_text())
out = a.out or (a.run / "compare" / f"{a.probe}_L{L:04d}")
out.mkdir(parents=True, exist_ok=True)

nodes = [f"n{i}" for i in range(1, 41)]
where = {f"n{i}": ("layer1", i - 1) for i in range(1, 11)}
where |= {f"n{i}": ("layer2", i - 11) for i in range(11, 31)}
where |= {f"n{i}": ("layer3", i - 31) for i in range(31, 41)}

class MLP(nn.Module):
    def __init__(self):
        super().__init__()
        self.layer1, self.layer2, self.layer3 = nn.Linear(784, 10), nn.Linear(10, 20), nn.Linear(20, 10)
    def forward(self, x):
        x = x.flatten(1)
        return self.layer3(torch.relu(self.layer2(torch.relu(self.layer1(x)))))

data = MNIST(root="./data/", download=False, train=False, transform=ToTensor())
train, val, test = random_split(data, [0.6, 0.3, 0.1], generator=torch.Generator().manual_seed(42))
ev = ConcatDataset([Subset(val, range(1500, 3000)), test])
EX, EY = next(iter(DataLoader(ev, batch_size=len(ev))))
TX, TY = next(iter(DataLoader(test, batch_size=len(test))))
crit = nn.CrossEntropyLoss()

# ---- R2 특징: 뉴런별 방향 유지도 q (probe 1–50, step L-24..L)
K = 25
G = [torch.load(a.run / "gradients" / f"step_{t:04d}.pt") for t in range(L - K + 1, L + 1)]
q = {}
for n in nodes:
    vals = []
    for pr in [f"update{i}" for i in range(1, 51)]:
        g = torch.stack([Gt[pr][n] for Gt in G]).double()
        num = (g[:-1] * g[1:]).sum(1); den = g[:-1].norm(dim=1) * g[1:].norm(dim=1)
        ok = den > 0
        vals += (num[ok] / den[ok]).tolist()
    q[n] = float(np.mean(vals)) if vals else 0.0
del G

def r2_mults(labels):
    comms = {}
    for n, c in labels.items():
        comms.setdefault(c, []).append(n)
    big = {c: m for c, m in comms.items() if len(m) >= 2}
    qc = {c: np.mean([q[n] for n in m]) for c, m in big.items()}
    mu, sd = (np.mean(list(qc.values())), np.std(list(qc.values()))) if qc else (0, 0)
    mult_c = {c: (2 ** float(np.clip((qc[c] - mu) / sd, -1, 1)) if sd > 0 else 1.0) if c in big else 1.0 for c in comms}
    return {n: mult_c[labels[n]] for n in nodes}, {str(c): dict(members=m, q=float(np.mean([q[n] for n in m])), mult=mult_c[c]) for c, m in comms.items()}

def louvain_labels(path):
    g = nx.read_graphml(path)
    cs = nx.community.louvain_communities(g, weight="weight", seed=42) if g.number_of_edges() else [{n} for n in g]
    return {n: k for k, c in enumerate(cs) for n in c}

core_lab = {n: int(c) for n, c in sel["partition"].items()}
last_lab = louvain_labels(a.run / "networks" / f"steps{L-4:04d}-{L:04d}_{a.probe}.graphml")
rng = np.random.default_rng(SEED * 100 + L)

arms = {}
if a.baselines == "1":
    arms["adam"] = dict(kind="adam"); arms["adam_hd"] = dict(kind="adam_hd")
for name, lab in [("core", core_lab), ("last", last_lab)]:
    m, info = r2_mults(lab); arms[name] = dict(kind="group", mult=m, info=info)
core_vals = [core_lab[n] for n in nodes]
for k in range(a.n_random):
    lab = dict(zip(nodes, rng.permutation(core_vals).tolist()))
    m, info = r2_mults(lab); arms[f"random{k:02d}"] = dict(kind="group", mult=m, info=info)
m_core, info_core = r2_mults(core_lab)
big = [c for c, v in info_core.items() if len(v["members"]) >= 2]
seen = set()
for k in range(a.n_shuf):
    perm = rng.permutation([info_core[c]["mult"] for c in big])
    key = tuple(np.round(perm, 9))
    if key in seen or key == tuple(np.round([info_core[c]["mult"] for c in big], 9)):
        continue
    seen.add(key)
    cm = dict(zip(big, perm))
    arms[f"shufmult{k}"] = dict(kind="group", mult={n: float(cm.get(str(core_lab[n]), 1.0)) for n in nodes})

def evaluate(model):
    with torch.no_grad():
        o = model(EX); ot = model(TX)
        return crit(o, EY).item(), (o.argmax(1) == EY).float().mean().item(), (ot.argmax(1) == TY).float().mean().item()

def run_arm(spec, r):
    model = MLP()
    sd = torch.load(a.run / "weights" / f"step_{L:04d}.pt")["state_dict"]
    model.load_state_dict(sd)
    opt = torch.optim.Adam(model.parameters(), lr=0.001)
    opt.load_state_dict(torch.load(a.run / "optimizer" / f"step_{L:04d}.pt"))
    opt.param_groups[0]["lr"] = 0.001
    rows_mult = None
    if spec["kind"] == "group":
        rows_mult = {}
        for lname in ("layer1", "layer2", "layer3"):
            mvec = torch.ones(getattr(model, lname).out_features)
            for n in nodes:
                ln, i = where[n]
                if ln == lname: mvec[i] = spec["mult"][n]
            rows_mult[getattr(model, lname).weight] = mvec[:, None]
            rows_mult[getattr(model, lname).bias] = mvec
    loader_gen = torch.Generator().manual_seed(SEED * 1000 + r)
    curve, lrs = [(0, *evaluate(model))], []
    step = 0
    while step < a.steps:
        for x, y in DataLoader(train, batch_size=30, shuffle=True, generator=loader_gen):
            model.train(); opt.zero_grad()
            loss = crit(model(x), y); loss.backward()
            if spec["kind"] == "adam_hd":  # Baydin/저장소 노트북 방식: lr += β · g·(이전 Adam 방향)
                b1, b2 = opt.param_groups[0]["betas"]; eps = opt.param_groups[0]["eps"]; h = 0.0
                for prm in model.parameters():
                    st = opt.state[prm]; k = int(st["step"])
                    if k:
                        scale = math.sqrt(1 - b2 ** k) / (1 - b1 ** k)
                        h += (prm.grad * st["exp_avg"] / (st["exp_avg_sq"].sqrt() + eps)).sum().item() * scale
                opt.param_groups[0]["lr"] += 1e-7 * h
                lrs.append(opt.param_groups[0]["lr"])
            before = {prm: prm.detach().clone() for prm in model.parameters()} if rows_mult else None
            opt.step()
            if rows_mult:
                with torch.no_grad():
                    for prm in model.parameters():
                        prm.copy_(before[prm] + rows_mult[prm] * (prm - before[prm]))
            step += 1
            if step % 20 == 0: curve.append((step, *evaluate(model)))
            if step >= a.steps: break
    return curve, lrs

results = []
t0 = time.perf_counter()
for r in [int(x) for x in a.orders.split(",")]:
    for name, spec in arms.items():
        curve, lrs = run_arm(spec, r)
        results.append(dict(arm=name, order=r, curve=curve, final_lr=lrs[-1] if lrs else None))
    print(f"order {r} 완료 ({len(arms)}개 조건), {time.perf_counter() - t0:.0f}s", flush=True)

(out / "curves.json").write_text(json.dumps(dict(
    run=str(a.run), seed=SEED, probe=a.probe, branch_after=L, steps=a.steps, q=q,
    selection=sel, last_partition=last_lab,
    arms={k: {kk: vv for kk, vv in v.items() if kk != "kind"} | {"kind": v["kind"]} for k, v in arms.items()},
    results=results), ensure_ascii=False))
print("저장:", out / "curves.json")

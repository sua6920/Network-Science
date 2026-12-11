import networkx
import torch
from torch import nn
from torchvision.datasets import MNIST
from torchvision.transforms import ToTensor
from torch.utils.data import DataLoader, random_split
from pathlib import Path
from datetime import datetime
import matplotlib.pyplot as plt
import csv

# [수정: seed·실행 기록] SEED는 모델 초기화와 학습 셔플에 사용. 데이터 분할은 원본대로 42 고정.
# seed를 바꿔 실행해도 이전 run 폴더는 덮어쓰지 않고, outputs/runs_log.csv에 실행마다 한 줄씩 누적.
import os, sys, json, platform, subprocess, time
VERSION = "v2"
SEED = int(os.environ.get("SEED", 42))
MAX_STEPS = int(os.environ.get("MAX_STEPS", 0))  # 0이면 전체 1000 step. 시간 측정용
# [수정: 그림 생략, 사용자 결정 2026-12-12] 기본은 스냅샷·ARI 그림을 그리지 않음(값은 저장). FIGURES=1이면 원본처럼 그림
DRAW_FIGURES = os.environ.get("FIGURES", "0") == "1"
# [수정: 그래프 범위, 사용자 승인 2026-12-12] core 선정에 쓰는 검증 배치만 그래프(graphml·edges) 생성. GRAPH_PROBES=all이면 원본처럼 100개 전부
_gp = os.environ.get("GRAPH_PROBES", "1-5")
GRAPH_PROBES = None if _gp == "all" else {f"update{i}" for a, b in [(r.split("-") + r.split("-"))[:2] for r in _gp.split(",")] for i in range(int(a), int(b) + 1)}
started = datetime.now()
run = Path("outputs") / started.strftime(f"run_{VERSION}_seed{SEED}_%Y%m%d_%H%M%S_%f")
run.mkdir(parents=True, exist_ok=False)
for folder in ("gradients", "networks", "edges", "figures"):
    (run / folder).mkdir(parents=True, exist_ok=True)
# [저장 추가] 실제 이동량 u = θ(t) − θ(t−1) 복원용 가중치·편향, Adam 상태, 편향 그래디언트, 셔플 RNG 상태
for folder in ("weights", "optimizer", "bias_gradients", "rng"):
    (run / folder).mkdir(parents=True, exist_ok=True)

data = MNIST( root='./data/', download=True,   train=False, transform=ToTensor())
split = [0.6, 0.3, 0.1]
train, val, test = random_split(data, split, generator=torch.Generator().manual_seed(42))


# [수정: seed] 모델 초기화·셔플 고정
torch.manual_seed(SEED)

# MLP
class MLP(nn.Module):
    def __init__(self):
        super().__init__()

        self.layer1 = nn.Linear(784, 10)
        self.layer2 = nn.Linear(10, 20)
        self.layer3 = nn.Linear(20, 10)
        self.activation = nn.ReLU()

        # 뉴런 매핑
        self.nodes1, self.nodes2, self.nodes3 = {}, {}, {}

        for i in range(1, 11):
            self.nodes1['n'+str(i)] = (self.layer1, i-1)

        for i in range(11, 31):
            self.nodes2['n'+str(i)] = (self.layer2, i-11)

        for i in range(31, 41):
            self.nodes3['n'+str(i)] = (self.layer3, i-31)

        self.nodes = {**self.nodes1, **self.nodes2, **self.nodes3}

    def forward(self, x):
        x = x.flatten(start_dim=1)

        z = self.layer1(x)
        self.h1 = self.activation(z)

        z = self.layer2(self.h1)
        self.h2 = self.activation(z)

        z = self.layer3(self.h2)
        self.h3 = z  # 출력층 ReLU 제거

        return self.h3

# info 
criterion = nn.CrossEntropyLoss()
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")  # [수정: 원본은 cuda 고정]

# [수정: 실행 기록] 재현에 필요한 정보 저장
try:
    commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
except Exception:
    commit = ""
import numpy, torchvision
run_info = dict(
    version=VERSION, seed=SEED, split_seed=42, max_steps=MAX_STEPS or None, device=str(device),
    started=started.isoformat(), git_commit=commit, python=sys.version.split()[0],
    platform=platform.platform(), torch=torch.__version__, torchvision=torchvision.__version__,
    numpy=numpy.__version__, networkx=networkx.__version__, num_threads=torch.get_num_threads(),
    draw_figures=DRAW_FIGURES, graph_probes=_gp, lr=0.001, batch_size=30, epochs=5, probes=100, window=5, threshold=0.5, louvain_seed=42,
)
(run / "config.json").write_text(json.dumps(run_info, indent=2, ensure_ascii=False))
log = Path("outputs") / "runs_log.csv"
new_log = not log.exists()
with log.open("a", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["run", "version", "seed", "max_steps", "device", "started", "git_commit", "torch"])
    if new_log:
        w.writeheader()
    w.writerow(dict(run=run.name, **{k: run_info[k] for k in ["version", "seed", "max_steps", "device", "started", "git_commit", "torch"]}))
t0 = time.perf_counter()
model = MLP().to(device)
optimizer = torch.optim.Adam(model.parameters(), lr=0.001) #train: adam, lr=0.001
train_loader = DataLoader(
    dataset=train,
    batch_size=30,
    shuffle=True
)
val_loader = DataLoader(
    dataset=val,
    batch_size=30,
    shuffle=False
)
step = 0

# [저장 추가] step별 저장 함수. weights/step_0000.pt = 학습 전 초기값
def save_state(step, epoch, train_loss):
    torch.save({
        "step": step, "epoch": epoch, "train_loss": train_loss,
        "state_dict": {k: v.detach().cpu().clone() for k, v in model.state_dict().items()},
    }, run / "weights" / f"step_{step:04d}.pt")
    torch.save(optimizer.state_dict(), run / "optimizer" / f"step_{step:04d}.pt")

save_state(0, 0, None)

# 전체 epoch의 gradient 기록
gradient_history = {}

#train 
for epoch in range(1, 6): #epoch: 5
    model.train()
    epoch_loss = 0.0
    # [저장 추가] 이 epoch의 셔플 순서를 재현할 수 있도록 DataLoader 반복 직전 RNG 상태 저장
    torch.save(torch.get_rng_state(), run / "rng" / f"epoch_{epoch:04d}_before_shuffle.pt")


    for images, labels in train_loader: # [30, 1, 2, 28]의 1 probe를 보고 가중치 업데이트 1번  * 200번(probe 수)
        
        images, labels = images.to(device), labels.to(device)
        optimizer.zero_grad()
        output = model(images)
        batch_loss = criterion(output, labels)
        batch_loss.backward() #계산 
        optimizer.step() #업데이트
        step += 1
        save_state(step, epoch, batch_loss.item())  # [저장 추가] 업데이트 직후 θ(t)와 Adam 상태

#val
        model.eval()
        batch_g = {}
        batch_bias_g = {}  # [저장 추가]

        for i, (images, labels) in enumerate(val_loader, start=1): # 200번 가중치 업데이트시마다 
            images, labels = images.to(device), labels.to(device)
            g = {}
            optimizer.zero_grad() 
            val_output = model(images)
            val_loss = criterion(val_output, labels) 
            val_loss.backward()  # gradient 수집. train/val 모두 원래 zero_grad로 gradient는 저장하지 않는다. 저장한 w로 그 자리에서 즉시 계산 
    
            for neuron, (layer, idx) in model.nodes.items():
                g[neuron] = (
                    layer.weight.grad[idx]
                    .detach().cpu().clone()
                )
            # probe별 gradient 저장
            batch_g["update" + str(i)] = g
            # [저장 추가] 같은 probe backward의 편향 그래디언트 (기존 gradients 파일 형식은 그대로 둠)
            batch_bias_g["update" + str(i)] = {
                neuron: layer.bias.grad[idx].detach().cpu().clone()
                for neuron, (layer, idx) in model.nodes.items()
            }

        torch.save(batch_g, run / "gradients" / f"step_{step:04d}.pt")
        torch.save(batch_bias_g, run / "bias_gradients" / f"step_{step:04d}.pt")  # [저장 추가]
        model.train()
    
        epoch_loss += batch_loss.item()  # epoch_loss: batch별 loss(matrix) 선형합
        if step % 50 == 0 or step <= 10:  # [수정: 진행 표시]
            print(f"step {step}: train loss={batch_loss.item():.4f}, elapsed={time.perf_counter() - t0:.1f}s", flush=True)
        if MAX_STEPS and step >= MAX_STEPS:  # [수정: 시간 측정용 조기 종료]
            break
    print(f"Epoch {epoch}: loss={epoch_loss / len(train_loader):.4f}") #정규화
    if MAX_STEPS and step >= MAX_STEPS:  # [수정: 시간 측정용 조기 종료]
        break

  

#상관계수 분석(엣지형성)
import numpy as np
import networkx as nx 
import itertools 

def correlation(x, y):
    ok = np.isfinite(x) & np.isfinite(y)
    x, y = x[ok], y[ok]
    if len(x) < 3 or np.ptp(x) == 0 or np.ptp(y) == 0:
        return float('nan')
    return float(np.corrcoef(x, y)[0, 1])

def write_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["i", "j", "a", "b", "c", "score"])
        writer.writeheader()
        writer.writerows(rows)


def make_network(history, threshold, path):
    graph = nx.Graph()
    graph.add_nodes_from(history[0].keys())

    signals = {}
    for neuron in graph:
        # 동일 뉴런의 그래디언트를 배치 순서대로 쌓음
        g = np.stack([obs[neuron].numpy() for obs in history]).astype(float)

        # 배치 5개이면 크기 s는 5개, 증감량과 방향 코사인 q는 각각 4개
        s = np.linalg.norm(g, axis=1)
        denom = s[:-1] * s[1:]
        q = np.divide(
            (g[:-1] * g[1:]).sum(axis=1),
            denom,
            out=np.full_like(denom, np.nan),
            where=denom > 0,
        )
        signals[neuron] = np.diff(s), s, q

    rows = []
    for i, j in itertools.combinations(graph, 2):
        a, b, c = [correlation(x, y) for x, y in zip(signals[i], signals[j])]
        score = (a + b + c) / 3
        rows.append(dict(i=i, j=j, a=a, b=b, c=c, score=score))

        if score > threshold:
            graph.add_edge(i, j, weight=score)

    if graph.number_of_edges() == 0:
        communities = [{node} for node in graph]
    else:
        communities = nx.community.louvain_communities(
            graph, weight="weight", seed=42
        )

    nx.write_graphml(graph, path.with_suffix(".graphml"))
    write_csv(path.parent.parent / "edges" / path.with_suffix(".csv").name, rows)

    return graph, communities

# 그래프그리기
t_graph = time.perf_counter(); print(f"학습+probe 완료: {t_graph - t0:.1f}s", flush=True)  # [수정: 단계 시간]
pos = nx.circular_layout(list(model.nodes))
wd = 5
snapshots ={}
for first in range(1, step - wd + 2, wd):
    last = first + wd - 1

    # 연속 5개 step의 검증 그래디언트를 한 번만 읽음
    updates = [
        torch.load(run / "gradients" / f"step_{t:04d}.pt", map_location="cpu")
        for t in range(first, last + 1)
    ]
    for probe in updates[0]:
        if GRAPH_PROBES is not None and probe not in GRAPH_PROBES:  # [수정: 그래프 범위]
            continue
        # 예: probe1의 step 1, 2, 3, 4, 5만 묶음
        history = [update[probe] for update in updates]
        name = f"steps{first:04d}-{last:04d}_{probe}"
        path = run / "networks" / f"{name}.graphml"

        graph, communities = make_network(history, threshold=0.5, path=path)
        snapshots.setdefault(probe, []).append((graph, communities)) #snapshots[update_batch][step][graph, communiites]
        
        if not DRAW_FIGURES:  # [수정: 그림 생략]
            continue
        fig, ax = plt.subplots(figsize=(8, 8))
        nx.draw_networkx(
            graph, pos=pos, ax=ax,
            # [수정: 원본 graph.nodes[n]["group"]은 설정된 적 없어 KeyError. Louvain 커뮤니티 번호로 색칠]
            node_color=[next(k for k, c in enumerate(communities) if n in c) for n in graph],
            cmap=plt.cm.tab20, node_size=350, font_size=7, edge_color="gray",
        )
        ax.set_title(name)
        ax.set_axis_off()
        fig.savefig(run / "figures" / f"{name}.png", bbox_inches="tight")
        plt.close(fig)
    
print(f"그래프 단계 완료: {time.perf_counter() - t_graph:.1f}s", flush=True)  # [수정: 단계 시간]
# ari
#graph의 개수: 100개 배치가 200번/5(step)=40 *5 
#snapshots[update_batch][step][graph, communiites]
from sklearn.metrics import adjusted_rand_score
out = run / "ari"
out.mkdir(exist_ok=True)

def ari_labels(communities, nodes):
    label = {}
    for k, community in enumerate(communities):
        for node in community:
            label[node] = k
    return [label[node] for node in nodes]

for probe, series in snapshots.items():
    nodes = list(series[0][0].nodes)  # 이 검증 배치에서 비교할 뉴런 40개의 고정 순서
    steps = []
    ari_scores = []

    prev_labels = ari_labels(series[0][1], nodes)

    for i in range(1, len(series)):
        _, communities = series[i]
        curr_labels = ari_labels(communities, nodes)

        ari_scores.append(adjusted_rand_score(prev_labels, curr_labels))
        steps.append((i + 1) * wd)
        prev_labels = curr_labels

    # [수정: 그림 대신 값 저장] 인접 스냅샷 ARI 값을 CSV로 저장
    with (out / f"{probe}_ari.csv").open("w", newline="") as f:
        csv.writer(f).writerows([("end_step", "ari"), *zip(steps, ari_scores)])
    if not DRAW_FIGURES:
        continue
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.plot(steps, ari_scores, marker="o", markersize=3)
    ax.set(xlabel="Training step", ylabel="ARI", title=probe)
    fig.tight_layout()
    fig.savefig(out / f"{probe}_ari.png", dpi=150)
    plt.close(fig)

import pickle

analysis_path = run / "probe1_analysis.pkl"

with analysis_path.open("wb") as f:
    pickle.dump({
        "series": snapshots["update1"],
        "wd": wd,
        "layers": [list(model.nodes1), list(model.nodes2), list(model.nodes3)],
    }, f, protocol=pickle.HIGHEST_PROTOCOL)

print(analysis_path.resolve())

# [수정: 실행 기록] 종료 시각과 소요 시간
run_info.update(finished=datetime.now().isoformat(), elapsed_seconds=time.perf_counter() - t0, steps=step)
(run / "config.json").write_text(json.dumps(run_info, indent=2, ensure_ascii=False))

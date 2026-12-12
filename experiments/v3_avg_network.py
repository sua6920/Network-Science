"""v3 네트워크: 여러 검증 batch의 그래디언트를 평균한 뒤 이른 구간에서 네트워크 생성 (2026-12-12 사용자 결정).
- 평균 그래디언트: step·뉴런마다 probe 묶음(기본 1–25, 750장; 강건성 비교용 26–50)의 그래디언트 평균
  (모든 probe가 30장이므로 750장 전체에 대한 그래디언트와 같음)
- 엣지 점수·문턱·Louvain: step_probe/exp.py의 make_network와 동일 (아래 함수는 그대로 복사, 저장 경로만 v3 폴더)
- 스냅샷: step 1–MAX_STEP을 5 step 창으로 (기본 200 → 40장)
- 출력: outputs/v3_avgnet/seed{S}/networks/steps####-####_avg{a}-{b}.graphml, edges/*.csv, config.json
  weights·optimizer는 원 run 폴더로 심볼릭 링크 (분기·튜닝용)
사용: python experiments/v3_avg_network.py --run outputs/run_v2_seed42_... [--sets 1-25,26-50] [--max-step 200]
"""
import argparse, csv, itertools, json, os, time
from pathlib import Path
import numpy as np, torch, networkx as nx

p = argparse.ArgumentParser()
p.add_argument("--run", type=Path, required=True)
p.add_argument("--sets", default="1-25,26-50")
p.add_argument("--max-step", type=int, default=200)
p.add_argument("--root", type=Path, default=Path("outputs/v3_avgnet"))
a = p.parse_args()
cfg = json.loads((a.run / "config.json").read_text()); SEED = cfg["seed"]
out = a.root / f"seed{SEED}"
for d in ("networks", "edges"): (out / d).mkdir(parents=True, exist_ok=True)
for d in ("weights", "optimizer"):
    if not (out / d).exists(): os.symlink(os.path.relpath(a.run / d, out), out / d)

# ---- step_probe/exp.py 에서 그대로 복사 (correlation, write_csv, make_network)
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
        g = np.stack([obs[neuron].numpy() for obs in history]).astype(float)
        s = np.linalg.norm(g, axis=1)
        denom = s[:-1] * s[1:]
        q = np.divide((g[:-1] * g[1:]).sum(axis=1), denom, out=np.full_like(denom, np.nan), where=denom > 0)
        signals[neuron] = np.diff(s), s, q
    rows = []
    for i, j in itertools.combinations(graph, 2):
        a_, b_, c_ = [correlation(x, y) for x, y in zip(signals[i], signals[j])]
        score = (a_ + b_ + c_) / 3
        rows.append(dict(i=i, j=j, a=a_, b=b_, c=c_, score=score))
        if score > threshold:
            graph.add_edge(i, j, weight=score)
    if graph.number_of_edges() == 0:
        communities = [{node} for node in graph]
    else:
        communities = nx.community.louvain_communities(graph, weight="weight", seed=42)
    nx.write_graphml(graph, path.with_suffix(".graphml"))
    write_csv(path.parent.parent / "edges" / path.with_suffix(".csv").name, rows)
    return graph, communities
# ----

sets = [tuple(map(int, s.split("-"))) for s in a.sets.split(",")]
t0 = time.perf_counter(); wd = 5
for first in range(1, a.max_step - wd + 2, wd):
    last = first + wd - 1
    ups = [torch.load(a.run / "gradients" / f"step_{t:04d}.pt", map_location="cpu") for t in range(first, last + 1)]
    for lo, hi in sets:
        probes = [f"update{i}" for i in range(lo, hi + 1)]
        history = [{n: torch.stack([u[pr][n] for pr in probes]).double().mean(0) for n in u[probes[0]]} for u in ups]
        name = f"steps{first:04d}-{last:04d}_avg{lo:02d}-{hi:02d}"
        make_network(history, threshold=0.5, path=out / "networks" / f"{name}.graphml")
prev = json.loads((out / "config.json").read_text()) if (out / "config.json").exists() else {}
done_sets = sorted(set(prev.get("sets_all", [prev["sets"]] if "sets" in prev else [])) | {a.sets})
(out / "config.json").write_text(json.dumps(dict(
    version="v3_avgnet", seed=SEED, source_run=str(a.run), sets=a.sets, sets_all=done_sets, max_step=a.max_step, window=wd, threshold=0.5,
    louvain_seed=42, gradient="probe 묶음 평균 (입력 가중치 행만, exp.py 저장분)", note="2026-12-12 사용자 결정: batch 평균 + 이른 구간"),
    ensure_ascii=False, indent=1))
print(f"seed {SEED}: {len(range(1, a.max_step - wd + 2, wd))}창 × {len(sets)}묶음, {time.perf_counter()-t0:.0f}s", flush=True)

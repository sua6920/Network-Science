# %%
from pathlib import Path
import networkx as nx

# [수정: 실험 인자, 2026-12-12 사용자 실험 지시] RUN(run 폴더), PROBE(검증 배치, 기본 update1), END(관측 마지막 step, 기본 1000)
import os
PROBE = os.environ.get("PROBE", "update1")
END = int(os.environ.get("END", 1000))
ANALYSIS = "probe1_analysis" if (PROBE, END) == ("update1", 1000) else f"{PROBE}_L{END:04d}_analysis"
wd = 5

for run in ([Path(os.environ["RUN"])] if "RUN" in os.environ else sorted(Path("outputs").glob("run_*"), reverse=True)):
    paths = [
        run / "networks" / f"steps{first:04d}-{first + wd - 1:04d}_{PROBE}.graphml"
        for first in range(1, END + 1, wd)
    ]
    if all(path.is_file() for path in paths):
        break
else:
    raise FileNotFoundError(
        f"{Path('outputs').resolve()}에서 배치 1의 GraphML 200개를 모두 찾지 못했습니다. "
        "기존 실행 폴더의 networks와 gradients를 확인하세요."
    )

series = []
for path in paths:
    graph = nx.read_graphml(path)
    if graph.number_of_edges() == 0:
        communities = [{node} for node in graph]
    else:
        communities = nx.community.louvain_communities(
            graph, weight="weight", seed=42
        )
    series.append((graph, communities))

nodes = list(series[0][0].nodes)
layers = [
    [f"n{i}" for i in range(1, 11)],
    [f"n{i}" for i in range(11, 31)],
    [f"n{i}" for i in range(31, 41)],
]

print(f"{run} | 검증 배치 1 | 그래프 {len(series)}개 | 뉴런 {len(nodes)}개")


import numpy as np
import pandas as pd
from sklearn.metrics import adjusted_rand_score

# %%
import pandas as pd

def community_map(communities):
    node_map = {}
    for community in communities:
        members = frozenset(community)
        for node in members:
            node_map[node] = members
    return node_map


def continued_communities(previous, current):
    # 구성원이 양쪽 군집 크기의 절반을 각각 초과해 겹치면
    # 이전 군집이 현재 군집으로 이어졌다고 판정
    successors = {}
    for old in previous:
        for new in current:
            overlap = len(old & new)
            if 2 * overlap > len(old) and 2 * overlap > len(new):
                successors[frozenset(old)] = frozenset(new)
    return successors


# 검증 배치 1에서 인접한 두 스냅샷씩 비교
rows = []

for t in range(1, len(series)):
    previous = series[t - 1][1]  # 첫 비교에서는 step 1~5의 군집
    current = series[t][1]       # 첫 비교에서는 step 6~10의 군집

    old_map = community_map(previous)
    new_map = community_map(current)
    successors = continued_communities(previous, current)
    continued_targets = set(successors.values())

    for node in old_map:
        old = old_map[node]
        new = new_map[node]

        old_peers = old - {node}
        new_peers = new - {node}
        lost = len(old_peers - new_peers)
        gained = len(new_peers - old_peers)
        total = len(old_peers | new_peers)

        if successors.get(old) == new:
            status = "stayed"
        elif old in successors and new in continued_targets:
            status = "moved"
        else:
            status = "ambiguous"

        rows.append({
            "step": (t + 1) * wd,
            "node": node,
            "D": lost + gained,
            "J": (lost + gained) / total if total else 0.0,
            "lost": lost,
            "gained": gained,
            "status": status,
        })

node_changes = pd.DataFrame(rows)

out = run / ANALYSIS
out.mkdir(exist_ok=True)
node_changes.to_csv(out / "node_changes.csv", index=False)
'''
print(node_changes)
print(f"{len(node_changes)}행 저장 완료: {out / 'node_changes.csv'}")
'''


avg = {}
for i in range(1,41):
    df = node_changes[node_changes["node"]== f"n{i}"]
    avg[f"n{i}'s J avg"]= df["J"].mean()

print(np.median(list(avg.values()))) #0.795


threshold = 0.795

max_J = node_changes.groupby("node")["J"].max()
selected = [f"n{i}" for i in range(1, 41) if max_J[f"n{i}"] <= threshold]

print(selected) #1,000번의 업데이트 동안 첫 스텝에서 묶인 20%의 뉴런들과 같은 군집을 유지함. n16, n19.

import pandas as pd

threshold = 0.79
memberships = [community_map(communities) for _, communities in series]
j_table = node_changes.pivot(index="step", columns="node", values="J")
span_rows = []

for node in nodes:
    # peer -> 해당 동료와의 연속 구간이 시작된 스냅샷 인덱스
    active = {}

    # 마지막 반복은 끝까지 살아 있는 구간을 닫기 위한 것
    for t in range(1, len(series) + 1):
        continuing = set()

        if t < len(series):
            end_step = (t + 1) * wd
            if j_table.at[end_step, node] < threshold:
                old_peers = memberships[t - 1][node] - {node}
                new_peers = memberships[t][node] - {node}
                continuing = old_peers & new_peers

        # 이번 전이에서 조건이 끊긴 동료의 구간을 저장
        for peer in active.keys() - continuing:
            first = active.pop(peer)
            last = t - 1

            span_rows.append({
                "node": node,
                "peer": peer,
                "start_step": first * wd + 1,
                "end_step": (last + 1) * wd,
                "snapshots": last - first + 1,
                "span_steps": (last - first + 1) * wd,
            })

        for peer in continuing:
            if peer not in active:
                active[peer] = t - 1

columns = ["node", "peer", "start_step", "end_step", "snapshots", "span_steps"]
pair_spans = pd.DataFrame(span_rows, columns=columns)

# 각 구간 전체에서 기준 뉴런과 함께 있었던 동료를 모두 복원
spans = pair_spans.drop(columns="peer").drop_duplicates().copy()
cores = []

for row in spans.itertuples(index=False):
    first = (row.start_step - 1) // wd
    last = row.end_step // wd - 1
    core = set(memberships[first][row.node])

    for t in range(first + 1, last + 1):
        core.intersection_update(memberships[t][row.node])

    cores.append(", ".join(sorted(core, key=lambda n: int(n[1:]))))

spans["core"] = cores
spans = spans.sort_values(
    ["span_steps", "start_step"], ascending=[False, True]
)

out = run / ANALYSIS
out.mkdir(exist_ok=True)
spans.to_csv(out / "stable_spans.csv", index=False)

print(spans.head(20).to_string(index=False))


# %%
import numpy as np
import pandas as pd
from itertools import combinations

wd = 5
spark_min, spark_max = 3, 6     # 단위: 스냅샷
persistent_cut = 0.80

# 전체 1,000 step의 사후 분석은 len(series).
# 첫 epoch만 보고 다음 학습에 적용하려면 40으로 바꾸세요.
n_observe = len(series)
observed = series[:n_observe]

nodes = sorted(observed[0][0].nodes, key=lambda n: int(n[1:]))
pairs = list(combinations(nodes, 2))
T = len(observed)

# X[t, k] = 스냅샷 t에서 k번째 뉴런 쌍이 같은 군집이면 1
X = np.empty((T, len(pairs)), dtype=bool)
for t, (_, communities) in enumerate(observed):
    label = {node: k for k, group in enumerate(communities) for node in group}
    X[t] = [label[a] == label[b] for a, b in pairs]

# 빨간 폭과 독립적으로 spark를 먼저 검출
# [start, stop)은 스냅샷 인덱스. stop 위치는 포함하지 않음.
sparks = []
for k, (a, b) in enumerate(pairs):
    x = X[:, k].astype(int)
    changes = np.diff(np.r_[0, x, 0])
    starts = np.flatnonzero(changes == 1)
    stops = np.flatnonzero(changes == -1)

    for start, stop in zip(starts, stops):
        if start > 0 and stop < T and spark_min <= stop - start <= spark_max:
            sparks.append((a, b, start, stop))

# 1) 정확히 등분되는 고정 폭만 검사
# 2) 한 폭에 최소 5개 스냅샷: 80%와 100%를 구분할 수 있게 함
# 3) 적어도 3개 폭: 대표 구간을 다른 구간들과 비교하기 위함
rows = []
for width in range(5, T // 3 + 1):
    if T % width:
        continue

    blocks = X.reshape(T // width, width, len(pairs))
    counts = blocks.sum(axis=1)
    persistent = counts / width >= persistent_cut

    # 한 spark가 두 폭에 걸치면 잘린 사건 1개
    n_cut = sum(start // width != (stop - 1) // width
                for _, _, start, stop in sparks)

    # 모든 폭에서 분모가 같도록 전체 '같이 있었던 쌍×시점 수'로 정규화
    total = counts.sum()
    coverage = counts[persistent].sum() / total if total else 0.0

    rows.append({
        "width_snapshots": width,
        "width_steps": width * wd,
        "n_bands": T // width,
        "spark_total": len(sparks),
        "spark_cut": n_cut,
        "persistent_coverage": coverage,
    })

scores = pd.DataFrame(rows)
if scores.empty:
    raise ValueError("현재 관측 길이에서 최소 폭·등분·구간 수 조건을 만족하는 후보가 없습니다.")

scores = scores.sort_values(
    ["spark_cut", "persistent_coverage", "width_steps"],
    ascending=[True, False, False],
)
print(scores.to_string(index=False))

valid = scores[scores["spark_cut"] == 0]
band_edges = None

if valid.empty:
    print("\n판정: 검출된 spark를 모두 보존하는 고정 폭이 없습니다.")
    print("가장 적게 잘리는 후보:", int(scores.iloc[0]["width_steps"]), "step")
else:
    # 지속형 포함률 동률이면 더 긴 폭을 선택
    W = int(valid.iloc[0]["width_snapshots"])
    band_edges = list(range(1, T * wd + 2, W * wd))
    print("\n선택된 고정 폭:", W * wd, "step")
    print("band_edges =", band_edges)





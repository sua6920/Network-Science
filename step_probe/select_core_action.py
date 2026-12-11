from pathlib import Path
from select_core import select_core

# [수정: 경로 재지정] 원본은 cwd의 SVG와 v1 run 폴더를 고정 사용.
# image2.py가 저장한 최신 run의 SVG와 같은 run의 networks 폴더를 사용
svg = sorted(Path("outputs").glob("run_*/probe1_analysis/core_events_1-1000.svg"))[-1]
networks = svg.parent.parent / "networks"

print("SVG:", svg.resolve(), flush=True)
print("네트워크 폴더:", networks.resolve(), flush=True)

if not svg.is_file():
    raise FileNotFoundError(f"SVG 경로를 확인해: {svg.resolve()}")

files = list(networks.glob("steps*-*_update1.graphml"))
print(f"검증 배치 1의 GraphML: {len(files)}개 / 예상 200개", flush=True)

if len(files) != 200:
    raise ValueError("step 1~1000의 update1 GraphML 200개가 있는 폴더를 지정해.")

print("core 점수와 후보 네트워크의 평균 ARI를 계산하는 중...", flush=True)
core_scores, candidate_networks, selected_partition = select_core(
    svg, networks, end_step=1000
)

print("\n선정된 core:", sorted(core_scores.iloc[0]["core"], key=lambda n: int(n[1:])))
print("기준 네트워크:", candidate_networks.iloc[0]["path"])
print("뉴런별 커뮤니티:", selected_partition) #0641 -0645


import networkx as nx

path = candidate_networks.iloc[0]["path"]
graph = nx.read_graphml(path)
core = core_scores.iloc[0]["core"]

for node in graph:
    graph.nodes[node]["community"] = str(selected_partition[node])
    graph.nodes[node]["is_core"] = int(node in core)
    graph.nodes[node]["label"] = node

nx.write_graphml(graph, path.with_name(f"{path.stem}_gephi.graphml"))


# %%
import matplotlib.pyplot as plt
import networkx as nx

# select_core()에서 이미 선정한 그래프와 커뮤니티를 그대로 사용
path = candidate_networks.iloc[0]["path"]
graph = nx.read_graphml(path)
core = core_scores.iloc[0]["core"]

import math
from collections import defaultdict

# 같은 커뮤니티의 뉴런을 모음
groups = defaultdict(list)
for node in graph:
    groups[selected_partition[node]].append(node)

# core가 있는 커뮤니티를 왼쪽 위에 배치하고, 나머지는 큰 그룹부터 배치
ordered_groups = sorted(
    groups.values(),
    key=lambda members: (not any(n in core for n in members), -len(members)),
)

# 한 줄에 최대 3개 커뮤니티를 배치
cols = min(3, len(ordered_groups))
rows = math.ceil(len(ordered_groups) / cols)
pos = {}

for i, members in enumerate(ordered_groups):
    members = sorted(members, key=lambda n: int(n[1:]))
    cx = 3.0 * (i % cols)
    cy = -3.0 * (i // cols)

    if len(members) == 1:
        pos[members[0]] = (cx, cy)
        continue

    # 큰 그룹은 더 큰 원을 사용해 라벨 사이의 간격을 확보
    radius = min(1.15, 0.15 * len(members) + 0.18)
    for j, node in enumerate(members):
        angle = math.pi / 2 - 2 * math.pi * j / len(members)
        pos[node] = (cx + radius * math.cos(angle),
                     cy + radius * math.sin(angle))
nodes = list(graph)

fig, ax = plt.subplots(figsize=(5 * cols, 4.5 * rows))
ax.set_aspect("equal")

nx.draw_networkx_edges(
    graph, pos, ax=ax,
    edge_color="gray", alpha=0.35,
    width=[2 * data["weight"] for _, _, data in graph.edges(data=True)],
)

nx.draw_networkx_nodes(
    graph, pos, ax=ax, nodelist=nodes,
    node_color=[selected_partition[n] for n in nodes],
    cmap=plt.cm.tab20,
    node_size=[900 if n in core else 440 for n in nodes],
    edgecolors=["black" if n in core else "white" for n in nodes],
    linewidths=[2.5 if n in core else 1 for n in nodes],
)

nx.draw_networkx_labels(graph, pos, ax=ax, font_size=9)

core_label = ", ".join(sorted(core, key=lambda n: int(n[1:])))
ax.set_title(f"{path.stem}\nCore: {core_label}")
ax.set_axis_off()
fig.tight_layout()
figures_dir = path.parent.parent / "figures"
figures_dir.mkdir(parents=True, exist_ok=True)

save_path = figures_dir / f"{path.stem}_core.png"
fig.savefig(save_path, dpi=200, bbox_inches="tight")
print("저장된 그림:", save_path.resolve())

plt.show()


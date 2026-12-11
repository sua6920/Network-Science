# %%
from pathlib import Path
from collections import defaultdict

import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator

# ★ 여기서 표시 범위와 빨간 점선 위치를 정하세요.
# 빨간 점선은 눈금 역할만 하고, 긴 막대를 자르지 않습니다.
# [수정: 실험 인자, 2026-12-12 사용자 실험 지시] RUN(run 폴더), PROBE(검증 배치, 기본 update1), END(관측 마지막 step, 기본 1000)
import os
PROBE = os.environ.get("PROBE", "update1")
END = int(os.environ.get("END", 1000))
ANALYSIS = "probe1_analysis" if (PROBE, END) == ("update1", 1000) else f"{PROBE}_L{END:04d}_analysis"
band_edges = list(range(1, END + 2, 100)) if END % 100 == 0 else [1, END + 1]  # END=1000이면 원본과 같음
view_start, view_end = band_edges[0], band_edges[-1] - 1

files = ([Path(os.environ["RUN"]) / ANALYSIS / "stable_spans.csv"] if "RUN" in os.environ
         else sorted(Path("outputs").glob("run_*/probe1_analysis/stable_spans.csv")))
if not files:
    raise FileNotFoundError("outputs에서 stable_spans.csv를 찾지 못했습니다.")

csv_path = files[-1]
df = pd.read_csv(csv_path)

def node_number(node):
    return int(node[1:])

def group_name(nodes):
    return "{" + ",".join(sorted(nodes, key=node_number)) + "}"

# 같은 집합·같은 구간의 중복 제거
spans = set()
for row in df.itertuples(index=False):
    members = frozenset(n.strip() for n in row.core.split(","))
    spans.add((int(row.start_step), int(row.end_step), members))

# 긴 구간부터 처리. 길이와 시작점이 같으면 작은 핵심 집합부터 처리
spans = sorted(
    spans,
    key=lambda s: (-(s[1] - s[0] + 1), s[0], len(s[2]), group_name(s[2])),
)

# 1. 긴 막대에 포함되는 짧은 구간을 노드별로 모음
bars = []

for start, end, members in spans:
    parents = [
        bar for bar in bars
        if bar["start"] <= start and end <= bar["end"]
        and bar["core"] <= members
    ]

    if parents:
        # 여러 긴 막대에 들어갈 수 있으면 공통 핵심이 가장 큰 막대를 선택.
        # 그 기준으로도 동률이면 임의로 합치지 않고 별도 막대로 둠.
        largest_core = max(len(bar["core"]) for bar in parents)
        parents = [bar for bar in parents if len(bar["core"]) == largest_core]

    if len(parents) == 1:
        parent = parents[0]
        for node in members - parent["core"]:
            parent["extra"][node].append((start, end))
    else:
        bars.append({
            "start": start,
            "end": end,
            "core": members,
            "extra": defaultdict(list),
        })

# 2. 같은 노드의 겹치거나 바로 이어지는 구간을 합침.
# 예: 21~30, 26~35 → 21~35. 중간에 가짜 −/+를 넣지 않음.
for bar in bars:
    events = defaultdict(lambda: {"+": [], "−": []})

    for node, intervals in bar["extra"].items():
        merged = []
        for start, end in sorted(intervals):
            if merged and start <= merged[-1][1] + 1:
                old_start, old_end = merged[-1]
                merged[-1] = (old_start, max(old_end, end))
            else:
                merged.append((start, end))

        for start, end in merged:
            events[start]["+"].append(node)

            # 긴 막대가 더 이어질 때만 추가 노드의 관측 종료를 표시
            if end < bar["end"]:
                events[end + 1]["−"].append(node)

    bar["events"] = events

# 3. 한 막대에 핵심 집합 이름은 한 번, 변화 위치에는 점선과 +/-만 표시
visible = sorted(
    (b for b in bars if b["start"] <= view_end and b["end"] >= view_start),
    key=lambda b: (b["start"], -b["end"], group_name(b["core"])),
)

fig, ax = plt.subplots(figsize=(17, 5))
fig.subplots_adjust(left=0.03, right=0.98, bottom=0.10, top=0.93)
ax.set_xlim(view_start - 0.5, view_end + 0.5)
fig.canvas.draw()
renderer = fig._get_renderer()
step_per_pixel = (view_end - view_start + 1) / ax.bbox.width

palette = plt.get_cmap("tab20").colors
colors = {}
lane_ends = []

for bar in visible:
    left = max(bar["start"], view_start) - 0.5
    right = min(bar["end"], view_end) + 0.5
    center = (left + right) / 2

    title = ax.text(center, 0, group_name(bar["core"]),
                    ha="center", va="bottom", fontsize=8)
    half_title = title.get_window_extent(renderer).width * step_per_pixel / 2
    occupied_left = min(left, center - half_title)
    occupied_right = max(right, center + half_title)

    # 이벤트를 막대 아래에 배치. 가까운 라벨은 높이를 번갈아 사용
    event_labels = []
    label_ends = []
    for step, changes in sorted(bar["events"].items()):
        x = step - 0.5
        if not left <= x <= right:
            continue

        label = " ".join(
            sign + node
            for sign in ("−", "+")
            for node in sorted(changes[sign], key=node_number)
        )
        text = ax.text(x, 0, label, ha="center", va="top", fontsize=7)
        half = text.get_window_extent(renderer).width * step_per_pixel / 2
        tier = next((i for i, e in enumerate(label_ends) if e < x - half),
                    len(label_ends))
        if tier == len(label_ends):
            label_ends.append(0)
        label_ends[tier] = x + half + 2 * step_per_pixel

        event_labels.append((x, tier, text))
        occupied_left = min(occupied_left, x - half)
        occupied_right = max(occupied_right, x + half)

    # 막대·라벨이 차지하는 높이까지 감안해 빈 줄에 배치
    height = 1 + 0.45 * len(label_ends)
    y = 0
    for old_left, old_right, old_bottom, old_top in lane_ends:
        if occupied_left <= old_right and old_left <= occupied_right:
            if y - height < old_top and y + 0.6 > old_bottom:
                y = old_top + height

    lane_ends.append((occupied_left, occupied_right, y - height, y + 0.6))
    color = colors.setdefault(bar["core"], palette[len(colors) % len(palette)])
    ax.barh(y, right - left, left=left, height=0.32,
            color=color, edgecolor="#555555", linewidth=0.5)
    title.set_y(y + 0.20)

    for x, tier, text in event_labels:
        label_y = y - 0.29 - 0.45 * tier
        ax.vlines(x, label_y + 0.03, y + 0.17,
                  color="#303030", linestyle=":", linewidth=1)
        text.set_y(label_y)

for boundary in band_edges[1:-1]:
    ax.axvline(boundary - 0.5, color="firebrick", linestyle="--",
               linewidth=0.8, alpha=0.65, zorder=0)

bottom = min((item[2] for item in lane_ends), default=-1)
top = max((item[3] for item in lane_ends), default=1)
ax.set_ylim(bottom - 0.2, top + 0.4)
fig.set_figheight(max(4, 2 + 0.40 * (top - bottom)))
ax.set_yticks([])
ax.xaxis.set_major_locator(MaxNLocator(nbins=12, integer=True))
ax.set_xlabel("Training step")
ax.set_title("Stable core groups and member changes | validation batch 1")

path = csv_path.parent / f"core_events_{view_start}-{view_end}.svg"
fig.savefig(path, bbox_inches="tight")
plt.close(fig)  # [수정: 비대화형 실행]
print(path.resolve())
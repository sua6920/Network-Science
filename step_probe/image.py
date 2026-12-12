# %%
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
from pathlib import Path

files = sorted(Path("outputs").glob("run_*/probe1_analysis/stable_spans.csv"))
if not files:
    raise FileNotFoundError(f"stable_spans.csv를 찾지 못했습니다. 검색 위치: {Path('outputs').resolve()}")
out = files[-1].parent
print("사용할 파일:", out / "stable_spans.csv")
spans = pd.read_csv(out / "stable_spans.csv")

# 전체 학습은 1~1000, 첫 epoch만 확대하려면 1~200
start_step, end_step = 1, 1000

# 같은 집합·같은 구간이 여러 기준 뉴런에서 검출된 경우 한 번만 표시
bars = (
    spans[["core", "start_step", "end_step"]]
    .drop_duplicates()
    .sort_values(["start_step", "end_step", "core"])
)
bars = bars[
    (bars["end_step"] >= start_step) & (bars["start_step"] <= end_step)
]

fig, ax = plt.subplots(figsize=(16, 5))
fig.subplots_adjust(left=0.04, right=0.98, bottom=0.15, top=0.90)
ax.set_xlim(start_step - 0.5, end_step + 0.5)

# 막대뿐 아니라 그 위의 집합 이름까지 겹치지 않도록 행을 배정
fig.canvas.draw()
renderer = fig._get_renderer()
step_per_pixel = (end_step - start_step + 1) / ax.bbox.width
lane_ends = []
colors = {}

for row in bars.itertuples(index=False):
    left = max(row.start_step, start_step) - 0.5
    right = min(row.end_step, end_step) + 0.5
    center = (left + right) / 2
    label = "{" + row.core + "}"

    text = ax.text(center, 0, label, ha="center", va="bottom", fontsize=8)
    half_width = text.get_window_extent(renderer).width * step_per_pixel / 2
    occupied_left = min(left, center - half_width)
    occupied_right = max(right, center + half_width) + 5 * step_per_pixel

    lane = next(
        (i for i, last in enumerate(lane_ends) if last < occupied_left),
        len(lane_ends),
    )
    if lane == len(lane_ends):
        lane_ends.append(occupied_right)
    else:
        lane_ends[lane] = occupied_right

    color = colors.setdefault(row.core, plt.cm.tab20(len(colors) % 20))
    ax.barh(lane, right - left, left=left, height=0.25, color=color)
    text.set_y(lane + 0.18)

fig.set_figheight(max(3, 1.5 + 0.42 * len(lane_ends)))
ax.set_ylim(-0.5, max(1, len(lane_ends)))
ax.set_yticks([])
ax.xaxis.set_major_locator(MaxNLocator(nbins=12, integer=True))
ax.set_xlabel("Training step")
ax.set_title("Stable neuron groups · validation batch 1")
ax.grid(axis="x", alpha=0.2)
ax.set_axisbelow(True)

fig.savefig(out / f"group_spans_{start_step}-{end_step}.svg", bbox_inches="tight")
plt.show()



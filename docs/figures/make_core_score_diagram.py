"""개념도: 기존 core 점수(v1 select_core.py) 계산 로직. 값은 설명용 예시이며 실험 값이 아님.
Usage: python docs/figures/make_core_score_diagram.py <out.png>"""
import sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle
plt.rcParams["font.family"] = "WenQuanYi Zen Hei"
NAVY, TEAL, ORG, GRAY, RED = "#16324F", "#0E7C86", "#E39B2D", "#8C96A3", "#C2533F"

h = [1,0,1,1,1,0,0,1,0,1,1,1,1,0,1,1,0,0,1,1,1,1,1,0]
spans = [(2, 4, "G", True), (9, 12, "G+n29", False), (18, 22, "G", True)]
fig = plt.figure(figsize=(14, 9.2), dpi=150)
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 14); ax.set_ylim(0, 9.2); ax.axis("off")

def T(x, y, s, **k):
    k.setdefault("fontsize", 12); k.setdefault("color", NAVY); ax.text(x, y, s, **k)

T(0.4, 8.75, "기존 core 점수 계산 개념도", fontsize=19, weight="bold")
T(0.4, 8.4, "예시 값으로 그린 그림이며 실험 값이 아님. 후보 G = {n7, n12, n17} 하나를 예로 듦.", fontsize=11, color=GRAY)

# step 1
T(0.4, 7.85, "1  스냅샷마다 G가 한 커뮤니티에 모두 있는지 표시함", fontsize=14, weight="bold")
x0, w = 1.6, 0.42
T(0.4, 7.13, "함께 있음", fontsize=11)
for i, v in enumerate(h):
    ax.add_patch(Rectangle((x0 + i*w, 7.0), w*0.9, 0.4, color=TEAL if v else "#E4E8EC"))
T(x0, 6.68, "스냅샷 1장 = 5 step  (실제는 200장)", fontsize=10, color=GRAY)
# runs
i = 0; runs = []
while i < len(h):
    if h[i]:
        j = i
        while j < len(h) and h[j]: j += 1
        runs.append((i, j-1)); i = j
    else: i += 1
for a, b in runs:
    L = b - a + 1
    ax.plot([x0 + a*w, x0 + (b+1)*w - w*0.1], [7.55, 7.55], color=ORG if L >= 3 else GRAY, lw=3)
    T(x0 + (a+b+1)/2*w - 0.05, 7.62, str(L), fontsize=10, color=ORG if L >= 3 else GRAY, ha="center")
T(x0 + 24*w + 0.15, 7.55, "run 길이\n주황은 3장 이상", fontsize=10, color=GRAY, va="center")
# stable spans
T(0.4, 6.18, "안정 구간", fontsize=11)
for a, b, lab, own in spans:
    ax.add_patch(FancyBboxPatch((x0 + a*w, 6.05), (b-a+1)*w - w*0.1, 0.4, boxstyle="round,pad=0.01",
                 fc=NAVY if own else "white", ec=NAVY, lw=1.5))
    T(x0 + (a+b+1)/2*w - 0.05, 6.25, lab, fontsize=10, ha="center", va="center", color="white" if own else NAVY)
T(x0 + 24*w + 0.15, 6.25, "J < 0.79가 이어진 구간\n라벨은 구간 내내\n함께 있던 뉴런", fontsize=10, color=GRAY, va="center")

# step 2 metrics
T(0.4, 5.35, "2  후보마다 지표 네 개를 셈", fontsize=14, weight="bold")
boxes = [("빈도  bars", "G 라벨이 붙은 안정 구간 수", "2", "가운데 구간은 라벨이 G+n29라서 세지 않음"),
         ("크기  size", "G의 뉴런 수", "3", ""),
         ("재결합  returns", "run 개수 K 빼기 1", "6 - 1 = 5", "1장짜리 run도 셈"),
         ("유지  longest", "가장 긴 run 길이 곱하기 5 step", "5장 x 5 = 25", "")]
for k, (head, desc, val, note) in enumerate(boxes):
    bx = 0.4 + k*3.35
    ax.add_patch(FancyBboxPatch((bx, 3.55), 3.1, 1.5, boxstyle="round,pad=0.03", fc="#EEF2F5", ec="none"))
    T(bx + 0.12, 4.78, head, fontsize=13, weight="bold", color=RED if k == 2 else NAVY)
    T(bx + 0.12, 4.45, desc, fontsize=10.5)
    T(bx + 0.12, 3.95, val, fontsize=17, weight="bold", color=TEAL)
    if note: T(bx + 0.12, 3.65, note, fontsize=9.5, color=GRAY)
T(0.4, 3.18, "2026-12-12 변경: 재결합을 returns에서 N3 (3장 이상 run 수)로 바꿈. 이 예시에서 N3 = 3 (길이 3, 4, 5).", fontsize=11, color=RED)

# step 3 ranking
T(0.4, 2.6, "3  지표마다 후보 간 백분위 순위를 매기고 네 개를 평균함. 1위가 core임", fontsize=14, weight="bold")
cols = ["후보", "bars", "size", "returns", "longest", "백분위 평균"]
rows = [["G", "2  (0.67)", "3  (0.67)", "5  (0.67)", "25  (1.00)", "0.75  1위"],
        ["H", "1  (0.33)", "2  (0.33)", "8  (1.00)", "15  (0.67)", "0.58"],
        ["I", "3  (1.00)", "4  (1.00)", "2  (0.33)", "10  (0.33)", "0.67"]]
cw = [1.2, 1.9, 1.9, 1.9, 1.9, 2.3]; xs = [0.5]
for c in cw[:-1]: xs.append(xs[-1] + c)
for j, c in enumerate(cols): T(xs[j], 2.15, c, fontsize=11.5, weight="bold", color=GRAY)
for r, row in enumerate(rows):
    y = 1.75 - r*0.42
    if r == 0: ax.add_patch(Rectangle((0.4, y - 0.12), sum(cw), 0.4, color="#FBEFD9"))
    for j, c in enumerate(row):
        T(xs[j], y, c, fontsize=11.5, weight="bold" if (r == 0 and j in (0, 5)) else "normal")
T(11.6, 1.45, "괄호 안은 백분위 순위\n동점이면 longest, returns,\nsize, bars 순으로 가름", fontsize=10, color=GRAY)
fig.savefig(sys.argv[1], dpi=150, facecolor="white")
print("saved", sys.argv[1])

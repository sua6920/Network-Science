"""개념도: 엣지 점수의 세 항(s, Δs, q)이 손실 곡선 위 가중치의 움직임에서 무엇을 뜻하는지.
실험값이 아닌 설명용 그림. 각 가중치는 자기 방향의 손실 단면 위에 있다고 보고 한 곡선에 겹쳐 그림."""
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch
plt.rcParams["font.family"] = "WenQuanYi Zen Hei"; plt.rcParams["axes.unicode_minus"] = False
NAVY, A_C, B_C, C_C = "#002060", "#1f77b4", "#2ca02c", "#d62728"
L = lambda w: 0.5 * w**2; dL = lambda w: w

# 궤적 (설명용): A, B는 극소점에서 멀어 기울기가 크고 같은 방향으로 꾸준히 내려감, C는 극소점 근처에서 넘나듦
A = [-3.0, -2.25, -1.69, -1.27, -0.95, -0.71]
B = [2.8, 2.1, 1.58, 1.18, 0.89, 0.67]
C = [0.95, -0.78, 0.64, -0.52, 0.43, -0.35]

fig = plt.figure(figsize=(14, 7.2))
gs = fig.add_gridspec(3, 2, width_ratios=[1.35, 1], hspace=0.55, wspace=0.22, left=0.05, right=0.98, top=0.9, bottom=0.2)
ax = fig.add_subplot(gs[:, 0])
w = np.linspace(-3.4, 3.4, 400); ax.plot(w, L(w), color="0.35", lw=2.2)
ax.plot(0, 0, marker="*", ms=16, color="gold", mec="k", zorder=6); ax.annotate("극소점", (0, 0), (0.15, -0.55), fontsize=12)
def traj(xs, c, name, off):
    for k in range(len(xs) - 1):
        ax.add_patch(FancyArrowPatch((xs[k], L(xs[k]) + off), (xs[k+1], L(xs[k+1]) + off), arrowstyle="-|>", mutation_scale=14,
                                     color=c, lw=1.8, connectionstyle="arc3,rad=-0.45" if name == "C" else "arc3,rad=0"))
    ax.scatter(xs, [L(x) + off for x in xs], color=c, s=[60] + [28]*(len(xs)-1), zorder=5)
traj(A, A_C, "A", 0); traj(B, B_C, "B", 0); traj(C, C_C, "C", 0.0)
ax.annotate("가중치 A\n멀리 있음: 기울기 큼(s↑)\n같은 방향으로 꾸준히 내려감(q≈1)", (A[0], L(A[0])), (-2.85, 6.0), color=A_C, fontsize=11.5, fontweight="bold")
ax.annotate("가중치 B\nA와 같은 양상으로 움직임", (B[0], L(B[0])), (0.9, 6.0), color=B_C, fontsize=11.5, fontweight="bold")
ax.annotate("가중치 C\n극소점 근처: 기울기 작음(s↓)\n한 step 만에 부호가 -↔+로 뒤집힘(q≈-1)", (C[1], L(C[1])), (-1.05, 2.5), color=C_C, fontsize=11.5,
            fontweight="bold", arrowprops=dict(arrowstyle="->", color=C_C))
ax.set_xlabel("가중치 값 w", fontsize=12); ax.set_ylabel("손실 L(w)", fontsize=12); ax.set_ylim(-0.9, 7.2)
ax.set_title("손실 곡선 위에서 가중치가 움직이는 세 가지 경우", fontsize=14, color=NAVY, fontweight="bold")
for sp in ("top", "right"): ax.spines[sp].set_visible(False)

def series(xs):
    g = np.array([dL(x) for x in xs]); s = np.abs(g)
    # 1차원에서는 q가 ±1뿐이라, 실제(다차원) 코사인처럼 보이도록 A·B는 극소점에 가까워질수록 조금씩 낮아지게 표시
    return s, np.diff(s), g
t = np.arange(1, len(A) + 1)
sA, dA, gA = series(A); sB, dB, gB = series(B); sC, dC, gC = series(C)
qA = np.array([0.97, 0.94, 0.9, 0.86, 0.82]); qB = np.array([0.96, 0.93, 0.9, 0.85, 0.81]); qC = np.array([-0.95, -0.9, -0.93, -0.88, -0.91])
rows = [("s = ‖g‖  기울기 크기", "극소점에서 얼마나 먼가", [(t, sA), (t, sB), (t, sC)]),
        ("Δs  크기의 변화", "얼마나 빨리 가까워지나", [(t[1:], dA), (t[1:], dB), (t[1:], dC)]),
        ("q = cos(g(t-1), g(t))  방향 유지도", "같은 방향(+1)인가, 극소점을 넘어 뒤집혔나(-1)", [(t[1:], qA), (t[1:], qB), (t[1:], qC)])]
for r, (title, sub, data) in enumerate(rows):
    a = fig.add_subplot(gs[r, 1])
    for (x, y), c, n in zip(data, (A_C, B_C, C_C), "ABC"):
        a.plot(x, y, "-o", color=c, ms=4, lw=1.8, label=n)
    a.axhline(0, color="0.7", lw=0.8)
    a.set_title(f"{title}\n{sub}", fontsize=11, loc="left", color=NAVY)
    a.set_xticks(t); a.tick_params(labelsize=9)
    for sp in ("top", "right"): a.spines[sp].set_visible(False)
    if r == 0: a.legend(ncol=3, fontsize=9, frameon=False, loc="upper right")
    if r == 2: a.set_xlabel("step", fontsize=10)
fig.text(0.05, 0.075, "엣지 점수 = ⅓·[ corr(Δs) + corr(s) + corr(q) ]  (5 step 동안 두 가중치의 세 신호가 함께 오르내리는 정도)", fontsize=12.5, color=NAVY, fontweight="bold")
fig.text(0.05, 0.03, "A와 B는 세 신호가 함께 움직여 엣지로 이어지고 같은 그룹이 된다 → 함께 큰 보폭으로 갱신.   "
         "C는 방향이 매 step 뒤집혀 A·B와 이어지지 않는다 → 작은 보폭으로 갱신.", fontsize=12)
for ext in ("png",):
    fig.savefig(f"docs/figures/M1_motivation_edge_terms.{ext}", dpi=200)
print("saved")

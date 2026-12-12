"""Diagram of the network-building logic: (1) 5-step windows, (2) one graph per probe and window,
(5) weighted Louvain communities. Uses the saved v2 seed 42 graph steps0721-0725_update1 as the example."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, FancyArrowPatch
import networkx as nx

R = Path(__file__).resolve().parents[2]
G = nx.read_graphml(R / "outputs/run_v2_seed42_20261211_155144_914058/networks/steps0721-0725_update1.graphml")
plt.rcParams["font.family"] = "WenQuanYi Zen Hei"
NAVY, TEAL, ORANGE, GREY, LIGHT = "#16324F", "#0E7C86", "#E39B2D", "#8C96A3", "#EEF2F5"
COMM = ["#0E7C86", "#E39B2D", "#6B5B95", "#C2533F", "#4C8C5A"]

fig = plt.figure(figsize=(16, 7.2), dpi=150)
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 16); ax.set_ylim(0, 7.2); ax.axis("off")

def panel(x, title, num):
    ax.add_patch(FancyBboxPatch((x, 0.55), 4.9, 6.2, boxstyle="round,pad=0.02,rounding_size=0.15", fc=LIGHT, ec="none"))
    ax.add_patch(plt.Circle((x + 0.42, 6.38), 0.27, color=NAVY))
    ax.text(x + 0.42, 6.38, num, color="white", ha="center", va="center", fontsize=15, weight="bold")
    ax.text(x + 0.82, 6.38, title, color=NAVY, va="center", fontsize=16, weight="bold")

def lines(x, y, items, size=11.5, color="#1A1F2B", gap=0.36):
    for i, t in enumerate(items):
        ax.text(x, y - i * gap, t, fontsize=size, color=color, va="top")

def arrow(x0, x1, y=3.7):
    ax.add_patch(FancyArrowPatch((x0, y), (x1, y), arrowstyle="-|>", mutation_scale=28, color=NAVY, lw=2.5))

# ---------- (1) windows x probes ----------
panel(0.2, "창 나누기", "1")
lines(0.45, 5.85, ["학습 1000 step을 겹치지 않는", "5 step 창으로 자름. 창은 200개임."])
# timeline
x0, y0, w = 0.55, 4.55, 4.2
for k in range(10):
    ax.add_patch(Rectangle((x0 + k * w / 10, y0), w / 10, 0.35, fc=TEAL if k != 7 else ORANGE, ec="white", lw=1.5))
ax.text(x0, y0 - 0.12, "step 1", fontsize=9.5, color=GREY, va="top")
ax.text(x0 + w, y0 - 0.12, "step 1000", fontsize=9.5, color=GREY, va="top", ha="right")
ax.text(x0 + w / 2, y0 - 0.12, "칸 수는 줄여서 그림", fontsize=9.5, color=GREY, va="top", ha="center")
ax.text(x0 + 0.21, y0 + 0.175, "창1", fontsize=8.5, color="white", ha="center", va="center")
# grid: probes x windows
gx, gy, cw, ch = 0.95, 1.35, 0.37, 0.27
for r in range(8):
    for c in range(10):
        hit = (r == 0 and c == 7)
        ax.add_patch(Rectangle((gx + c * cw, gy + (7 - r) * ch), cw, ch, fc=ORANGE if hit else "white", ec=GREY, lw=0.6))
ax.text(gx + 5 * cw, gy + 8 * ch + 0.08, "창 200개", fontsize=10, color=NAVY, ha="center", va="bottom")
ax.text(gx - 0.12, gy + 4 * ch, "probe\n100개", fontsize=10, color=NAVY, ha="right", va="center")
lines(0.45, 1.2, ["probe마다 따로 계산함. 칸 하나가", "그래프 한 장임."], size=11)

arrow(5.15, 5.55)

# ---------- (2) one graph ----------
panel(5.55, "칸 하나의 그래프", "2")
lines(5.8, 5.85, ["노드는 뉴런 40개임. 두 뉴런의 신호", "상관 평균이 0.5를 넘으면 엣지를 둠."])
H = G.subgraph([n for n in G if G.degree(n) > 0])
pos = nx.forceatlas2_layout(H, weight="weight", scaling_ratio=30, gravity=1, strong_gravity=True, node_size={n: 0.03 for n in H}, max_iter=3000, seed=42)
iso = [n for n in G if G.degree(n) == 0]
_x = [p[0] for p in pos.values()]; _y = [p[1] for p in pos.values()]
for k, n in enumerate(iso):
    pos[n] = (min(_x) + k * 0.08 * (max(_x) - min(_x)), min(_y) - 0.12 * (max(_y) - min(_y)))
xs = [p[0] for p in pos.values()]; ys = [p[1] for p in pos.values()]
def tr(p, ox, oy, sx=1.85, sy=1.45):
    return (ox + (p[0] - min(xs)) / (max(xs) - min(xs)) * 2 * sx - sx + 2.45, oy + (p[1] - min(ys)) / (max(ys) - min(ys)) * 2 * sy - sy)
P2 = {n: tr(p, 5.55, 3.25) for n, p in pos.items()}
for u, v, d in G.edges(data=True):
    ax.plot([P2[u][0], P2[v][0]], [P2[u][1], P2[v][1]], color=GREY, lw=0.4 + 2.2 * (float(d["weight"]) - 0.5), alpha=0.55, zorder=1)
for n, (x, y) in P2.items():
    ax.add_patch(plt.Circle((x, y), 0.075, color=NAVY, zorder=2))
lines(5.8, 1.2, ["선이 굵을수록 점수가 높음. 점수를", "엣지 가중치로 씀."], size=11)

arrow(10.5, 10.9)

# ---------- (5) Louvain ----------
panel(10.9, "커뮤니티 나누기", "5")
lines(11.15, 5.85, ["가중치로 모듈러리티가 가장 큰 분할을", "Louvain으로 찾음. seed 42로 고정함."])
comms = nx.community.louvain_communities(G, weight="weight", seed=42)
comms = sorted(comms, key=len, reverse=True)
cmap = {}
for i, c in enumerate(comms):
    for n in c:
        cmap[n] = COMM[i] if len(c) > 1 else "#C9CED6"
P5 = {n: (x + 5.35, y) for n, (x, y) in P2.items()}
for u, v, d in G.edges(data=True):
    same = cmap[u] == cmap[v] and cmap[u] != "#C9CED6"
    ax.plot([P5[u][0], P5[v][0]], [P5[u][1], P5[v][1]], color=cmap[u] if same else "#D3D8DE",
            lw=0.4 + 2.2 * (float(d["weight"]) - 0.5), alpha=0.7 if same else 0.5, zorder=1)
for n, (x, y) in P5.items():
    ax.add_patch(plt.Circle((x, y), 0.085, color=cmap[n], zorder=2))
lines(11.15, 1.2, ["색이 커뮤니티임. 엣지가 없는 뉴런은", "혼자 하나의 커뮤니티가 됨."], size=11)

ax.text(8.0, 0.22, "예시는 v2 seed 42 probe 1의 step 721부터 725까지 창임. probe마다 이렇게 얻은 커뮤니티 200장이 core 선정의 입력이 됨.",
        fontsize=11, color=GREY, ha="center", va="center")
out = R / "docs/figures/D1_network_pipeline.png"
fig.savefig(out, dpi=150); print(out, len(comms), [len(c) for c in comms])

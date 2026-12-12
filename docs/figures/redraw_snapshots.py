"""Redraw a few consecutive 5-step snapshots from saved graphml in exp.py's own drawing style
(circular layout in neuron order, Louvain(seed 42) community colours, grey edges).
The original snapshot PNGs were not kept (FIGURES=0), so this reproduces them from the saved graphs."""
import sys
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx
R = Path(__file__).resolve().parents[2]
run = R / "outputs/run_v2_seed42_20261211_155144_914058"
probe = sys.argv[1] if len(sys.argv) > 1 else "update1"
firsts = [int(a) for a in sys.argv[2:]] or [711, 716, 721, 726, 731, 736]
out = Path("/tmp/snap"); out.mkdir(exist_ok=True)
nodes = [f"n{i}" for i in range(1, 41)]
pos = nx.circular_layout(nodes)
fig, axes = plt.subplots(2, 3, figsize=(18, 12.4))
for ax, f in zip(axes.flat, firsts):
    name = f"steps{f:04d}-{f + 4:04d}_{probe}"
    g = nx.read_graphml(run / "networks" / f"{name}.graphml")
    comms = [{n} for n in g] if g.number_of_edges() == 0 else nx.community.louvain_communities(g, weight="weight", seed=42)
    col = [next(k for k, c in enumerate(comms) if n in c) for n in g]
    nx.draw_networkx(g, pos=pos, ax=ax, node_color=col, cmap=plt.cm.tab20, node_size=350, font_size=7, edge_color="gray")
    ax.set_title(f"{name}  (엣지 {g.number_of_edges()}, 커뮤니티 {len(comms)})", fontsize=13, family="WenQuanYi Zen Hei")
    ax.set_axis_off()
    one, a1 = plt.subplots(figsize=(8, 8))
    nx.draw_networkx(g, pos=pos, ax=a1, node_color=col, cmap=plt.cm.tab20, node_size=350, font_size=7, edge_color="gray")
    a1.set_title(name); a1.set_axis_off(); one.savefig(out / f"{name}.png", bbox_inches="tight", dpi=110); plt.close(one)
fig.tight_layout(); fig.savefig(out / f"snapshots_{probe}_{firsts[0]:04d}-{firsts[-1] + 4:04d}.png", dpi=110)
print("ok")

"""R9: batch 묶음 간 동료 유지 (analysis/v3_peer_overlap.py 결과 CSV만 사용)."""
import pandas as pd, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
R = pd.read_csv("analysis/v3_peer_overlap_pairs.csv"); N = pd.read_csv("analysis/v3_peer_overlap_nodes.csv")
fig, ax = plt.subplots(1, 2, figsize=(12, 3.8), gridspec_kw=dict(width_ratios=[1, 1.7]))
x = np.arange(2); w = 0.35
for k, (kind, lab_) in enumerate([("single", "single batch (probe 1 vs 2)"), ("avg", "averaged sets (A vs B)")]):
    G = R[R.kind == kind]
    v = [G.keep_same.mean(), G.keep_cross.mean()]; nl = [G.null_same.mean(), G.null_cross.mean()]
    b = ax[0].bar(x + (k - .5) * w, v, w, color=["#9aa5b1", "#2f6db3"][k], label=lab_)
    ax[0].scatter(x + (k - .5) * w, nl, marker="_", s=400, color="k", zorder=3)
    for xi, vi in zip(x + (k - .5) * w, v): ax[0].text(xi, vi + .01, f"{vi:.2f}", ha="center", fontsize=9)
ax[0].scatter([], [], marker="_", s=200, color="k", label="random (labels shuffled)")
ax[0].set_xticks(x, ["same-layer pairs", "cross-layer pairs"]); ax[0].set_ylim(0, .65)
ax[0].set_ylabel("P(together in B | together in A)"); ax[0].legend(fontsize=8, loc="upper left", frameon=False)
ax[0].set_title("R9a. kept peers: same vs cross layer", fontsize=10)
A = N[N.kind == "avg"].assign(lift=lambda d: d.jac - d.null_jac)
P = A.groupby(["node", "seed"]).lift.mean().unstack(); order = [f"n{i}" for i in range(1, 41)]; P = P.loc[order]
cols = {1: "#e07b39", 2: "#2f6db3", 3: "#5aa469"}; lay = [1] * 10 + [2] * 20 + [3] * 10
ax[1].bar(range(40), P.mean(1), color=[cols[l] for l in lay])
for s in P.columns: ax[1].scatter(range(40), P[s], s=6, color="k", alpha=.35)
ax[1].set_xticks(range(40), [o[1:] for o in order], fontsize=7); ax[1].set_xlabel("neuron (orange = hidden1, blue = hidden2, green = output)")
ax[1].set_ylabel("peer Jaccard − random"); ax[1].set_title("R9b. per-neuron peer stability (bars = mean of 5 seeds, dots = each seed)", fontsize=10)
plt.tight_layout(); plt.savefig("docs/figures/R9_peer_overlap.png", dpi=200)

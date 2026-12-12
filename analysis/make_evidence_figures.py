"""Evidence figures for the 2026-12-12 decisions (core score A-1, keep current edge score).
Inputs: analysis/results/run_metric_check_v2seed42.json, analysis/hypergrad_edge_compare*_v2seed42.log,
/tmp-free: core score tables in analysis/results/core_scores_*.csv. Output: analysis/figures/*.png"""
import json, re
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

out = Path("analysis/figures"); out.mkdir(parents=True, exist_ok=True)
R = json.loads(Path("analysis/results/run_metric_check_v2seed42.json").read_text())

# Fig 1: run / gap length distributions, observed vs shuffled null
fig, axes = plt.subplots(1, 2, figsize=(11, 3.8))
for ax, key, title in [(axes[0], "run_len", "Co-membership run length"), (axes[1], "gap_len", "Gap length between runs")]:
    o = np.array(R[key]["obs"], float); n = np.array(R[key]["null"], float)
    o /= o.sum(); n /= n.sum(); x = np.arange(1, len(o) + 1)
    ax.bar(x - 0.2, o, 0.4, label="observed (v2 seed42, update1)"); ax.bar(x + 0.2, n, 0.4, label="null (labels shuffled per snapshot)")
    ax.set_xticks(x, [str(i) if i < 10 else "10+" for i in x]); ax.set_xlabel("snapshots (x5 steps)"); ax.set_ylabel("fraction"); ax.set_title(title)
    ax.set_yscale("log")
axes[0].legend(fontsize=8)
fig.tight_layout(); fig.savefig(out / "fig1_run_gap_distribution.png", dpi=150); plt.close(fig)

# Fig 2: number of pairs whose N_l exceeds null 95th pct, by gap tolerance g and min length l
S = pd.DataFrame(R["sig"])
fig, ax = plt.subplots(figsize=(6.5, 3.8))
for g, d in S.groupby("g"):
    ax.plot(d.l, d.n_sig, marker="o", label=f"gap tolerance g={g}")
ax.axhline(780 * 0.05, ls="--", c="gray", label="expected by chance (780 x 5%)")
ax.set_xlabel("min run length l (snapshots)"); ax.set_ylabel("pairs significant vs null"); ax.set_xticks([1, 2, 3, 4])
ax.set_title("N_l: runs of length >= l  (l=1 is the original 'returns')"); ax.legend(fontsize=8)
fig.tight_layout(); fig.savefig(out / "fig2_Nl_significance.png", dpi=150); plt.close(fig)

# Fig 3: predictive validity (first 100 snapshots -> co-membership rate in last 100)
keys = ["returns(원본)", "N_l g=0 l=2", "N_l g=0 l=3", "N_l g=0 l=4", "longest g=0", "longest g=1", "longest g=2"]
labels = ["returns\n(orig)", "N2", "N3", "N4", "longest\ng=0", "longest\ng=1", "longest\ng=2"]
fig, axes = plt.subplots(1, 2, figsize=(11, 3.8))
axes[0].bar(labels, [R["rho"][k] for k in keys]); axes[0].axhline(R["rho"]["coverage(앞)"], ls="--", c="gray", label="coverage alone")
axes[0].set_ylabel("Spearman rho"); axes[0].set_title("Predict future co-membership"); axes[0].legend(fontsize=8)
axes[1].bar(labels, [R["partial"][k] for k in keys]); axes[1].axhline(0, c="k", lw=0.8)
axes[1].set_ylabel("partial rho | coverage"); axes[1].set_title("Information beyond coverage")
fig.tight_layout(); fig.savefig(out / "fig3_predictive_validity.png", dpi=150); plt.close(fig)

# Fig 4: current edge score vs hypergradient-signal correlation (from logs)
def parse(path):
    t = Path(path).read_text(); res = {}
    for name in ["현재", "h", "무작위(현재 크기)", "무작위(h 크기)"]:
        m = re.search(rf"^\s+{re.escape(name)}\s+부호 일치 ([\d.]+)\s+h 상관 ([\d.]+)", t, re.M)
        res[name] = (float(m[1]), float(m[2]))
    return res
fig, axes = plt.subplots(1, 2, figsize=(11, 3.8))
names = ["현재", "h", "무작위(현재 크기)", "무작위(h 크기)"]; lab = ["current\nedge score", "hypergrad\ncorr", "random\n(current sizes)", "random\n(h sizes)"]
for j, (path, tag) in enumerate([("analysis/hypergrad_edge_compare_v2seed42.log", "h = -g_W.u_W"), ("analysis/hypergrad_edge_compare_bias_v2seed42.log", "h = -(g_W.u_W + g_b.u_b)")]):
    r = parse(path); x = np.arange(4)
    axes[j].bar(x - 0.2, [r[n][0] for n in names], 0.4, label="sign agreement")
    axes[j].bar(x + 0.2, [r[n][1] for n in names], 0.4, label="mean within-group h corr")
    axes[j].set_xticks(x, lab); axes[j].set_title(f"Next-window coherence, {tag}"); axes[j].legend(fontsize=8)
fig.tight_layout(); fig.savefig(out / "fig4_edge_score_vs_hypergrad.png", dpi=150); plt.close(fig)

# Fig 5: core score ranking, original vs A-1
fig, axes = plt.subplots(1, 2, figsize=(11, 3.8))
for ax, f, title in [(axes[0], "analysis/results/core_scores_orig.csv", "original (returns)"), (axes[1], "analysis/results/core_scores_A1.csv", "A-1 (runs >= 3 snapshots)")]:
    t = pd.read_csv(f).head(8)[::-1]; ax.barh(t.core, t.score); ax.set_xlim(t.score.min() - 0.05, t.score.max() + 0.01)
    ax.set_title(f"Top core candidates: {title}"); ax.set_xlabel("percentile-mean score"); ax.tick_params(axis="y", labelsize=7)
fig.tight_layout(); fig.savefig(out / "fig5_core_ranking_orig_vs_A1.png", dpi=150); plt.close(fig)
print(sorted(p.name for p in out.glob("*.png")))

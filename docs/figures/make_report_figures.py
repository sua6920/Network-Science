"""보고서(docs/research_report.md)용 그림 R1–R7.
새 실험·학습 없이, 저장소에 이미 커밋된 결과 CSV·로그만 읽어 그린다.
실행: 저장소 루트에서 `python docs/figures/make_report_figures.py`
"""
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
plt.rcParams.update({"figure.dpi": 150, "font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
C_NET, C_RAND, C_LAYER, C_SINGLE, C_ADAM, C_GREY = "#2a6fbb", "#bbbbbb", "#e07b22", "#5a9e4b", "#8e5ba8", "#666666"


def save(fig, name):
    fig.tight_layout()
    fig.savefig(OUT / name, bbox_inches="tight")
    plt.close(fig)
    print("saved", OUT / name)


# ---------------- R1 천장 효과: v2 seed42 step별 정확도 ----------------
acc = pd.read_csv(ROOT / "analysis/results/v2seed42_accuracy_by_step.csv")
fig, ax = plt.subplots(figsize=(5.2, 3.0))
for col, lab, c in [("train_acc", "train", C_GREY), ("val_acc", "val", C_NET), ("test_acc", "test", C_LAYER)]:
    ax.plot(acc.step, acc[col], "o-", label=lab, color=c)
ax.axhline(0.9, ls="--", lw=0.8, color="k")
ax.set_xlabel("training step (Adam 0.001)"); ax.set_ylabel("accuracy")
ax.set_title("R1. v2 seed42: accuracy by step (ceiling at step 1000)")
ax.legend(frameon=False)
save(fig, "R1_accuracy_by_step.png")

# ---------------- R2 v2 비교 실험: core(R2) vs 무작위 분할 ----------------
s = pd.read_csv(ROOT / "experiments/results/summary.csv")
fig, axes = plt.subplots(1, 2, figsize=(10, 3.4), gridspec_kw=dict(width_ratios=[1.2, 1]))
ax = axes[0]
main = s[(s.L == 1000) & (s.probe == "update1")].sort_values("seed")
x = np.arange(len(main))
ax.vlines(x, main.random_auc_min, main.random_auc_max, color=C_RAND, lw=6, label="random partitions x20 (min-max)")
ax.plot(x, main.random_auc_med, "_", color=C_GREY, ms=14, mew=2, label="random median")
ax.plot(x, main.core_auc, "o", color=C_NET, label="core partition + R2")
ax.plot(x, main.adam_hd_auc, "s", color=C_ADAM, ms=4, label="Adam-HD")
ax.axhline(1, color="k", lw=0.8)
ax.set_xticks(x, [f"seed {v}" for v in main.seed])
ax.set_ylabel("loss-area ratio vs Adam (<1 better)")
ax.set_title("R2a. L=1000, batch 1: core vs random (per seed)")
ax.legend(frameon=False, fontsize=7, loc="upper left")
ax = axes[1]
ax.hist(s.core_pct_better_than_random, bins=np.linspace(0, 1, 11), color=C_NET, edgecolor="white")
ax.axvline(0.5, ls="--", color="k", lw=0.8)
ax.axvline(s.core_pct_better_than_random.mean(), color=C_LAYER, lw=1.5,
           label=f"mean {s.core_pct_better_than_random.mean():.2f} (chance 0.5)")
ax.set_xlabel("core percentile vs 20 random partitions")
ax.set_ylabel("# selections (36)")
ax.set_title("R2b. all 36 selections (5 seeds x L, 16 batch runs)")
ax.legend(frameon=False, fontsize=7)
save(fig, "R2_v2_comparison_core_vs_random.png")

# ---------------- R3 커뮤니티 특징 재현성 (q-bar + 5개 후보) ----------------
qlog = (ROOT / "analysis/q_reliability_v2.log").read_text()
qp = {m.group(1): float(m.group(2)) for m in re.finditer(r"seed (seed\d+|\d+).*?순열 p=([\d.]+)", qlog)}
flog = (ROOT / "analysis/community_feature_reliability_K25.log").read_text()
rows, seeds = {}, []
for blk in re.split(r"\nseed ", "\n" + flog)[1:]:
    sd = blk.split()[0]
    if not sd.isdigit():
        continue
    seeds.append(sd)
    for f, p in re.findall(r"^\s+(\w+)\s+값 .*?순열 p=([\d.]+)", blk, flags=re.M):
        rows.setdefault(f, {})[sd] = float(p)
feats = ["trend", "osc", "vol", "turn", "bb"]
cols = ["42", "0", "1", "2", "3"]
M = np.full((6, 5), np.nan)
for j, sd in enumerate(cols):
    M[0, j] = qp.get(f"seed{sd}", np.nan)
    for i, f in enumerate(feats):
        M[i + 1, j] = rows.get(f, {}).get(sd, np.nan)
fig, ax = plt.subplots(figsize=(5.6, 3.2))
im = ax.imshow(M, cmap="RdYlGn_r", vmin=0, vmax=1, aspect="auto")
for i in range(M.shape[0]):
    for j in range(M.shape[1]):
        if not np.isnan(M[i, j]):
            ax.text(j, i, f"{M[i, j]:.2f}", ha="center", va="center", fontsize=8,
                    fontweight="bold" if M[i, j] < 0.05 else "normal")
ax.set_xticks(range(5), [f"seed {c}" for c in cols])
ax.set_yticks(range(6), ["q-bar (R2 input)", "trend s(t)", "osc (dS lag-1)", "vol", "turn log(1-q)", "bb curvature"])
ax.set_title("R3. community-vs-random permutation p (K=25)\nq-bar: seed42 not tested (n/a)", fontsize=9)
fig.colorbar(im, ax=ax, fraction=0.04, label="p (low = communities differ)")
save(fig, "R3_community_feature_reliability.png")

# ---------------- R4 수렴속도 재분석 ----------------
clog = (ROOT / "analysis/logs_convergence_speed.txt").read_text()
pat = r"L=(\d+) 목표 ([\d.]+): n=(\d+).*?core speedup 평균 ([\d.]+|inf), core>Adam (\d+)/(\d+), core 무작위대비 ([\d.]+)"
recs = [dict(L=int(a), tgt=float(b), sp=float(d), pct=float(g)) for a, b, n, d, e, f, g in re.findall(pat, clog)]
cdf = pd.DataFrame(recs)
fig, ax = plt.subplots(figsize=(5.6, 3.0))
for tgt, mk in zip(sorted(cdf.tgt.unique()), "os^"):
    d = cdf[cdf.tgt == tgt]
    ax.plot(d.L.astype(str), d.pct, mk + "-", label=f"target acc {tgt:.2f}")
ax.axhline(0.5, ls="--", color="k", lw=0.8)
ax.set_ylim(0, 1)
ax.set_xlabel("observation length L (branch at L+1)")
ax.set_ylabel("core faster than random (fraction)")
ax.set_title("R4. steps-to-target-accuracy: core vs random (0.5 = chance)")
ax.legend(frameon=False, fontsize=7)
save(fig, "R4_convergence_speed.png")

# ---------------- R5 batch 의존성 + v3 일치도 ----------------
blog = (ROOT / "analysis/batch_robustness.log").read_text()
cos = re.findall(r"step\s+(\d+)-\s*(\d+): 평균 ([\-\d.]+)", blog)
ari_b = re.findall(r"모든 쌍 평균: ([\-\d.]+)", blog)
alog = (ROOT / "analysis/v3_set_agreement.log").read_text()
v3 = {}
for blk in re.split(r"\n(?=seed\d+:)", alog):
    m = re.match(r"seed(\d+):", blk)
    if not m:
        continue
    v3[m.group(1)] = [(float(a), float(b)) for a, b in re.findall(r"step\s+\d+-\s*\d+: ([\-\d.]+) \| ([\-\d.]+)", blk)]
ref = {sd: [float(v) for v in re.findall(r"L=\d+: ARI ([\-\d.]+)", blk)]
       for sd, blk in [(re.match(r"seed(\d+)", b).group(1), b) for b in re.split(r"\n(?=seed\d+:)", alog) if re.match(r"seed\d+", b)]}
fig, axes = plt.subplots(1, 3, figsize=(12, 3.3))
ax = axes[0]
ax.plot([f"{a}-{b}" for a, b, _ in cos], [float(v) for *_, v in cos], "o-", color=C_NET)
ax.set_ylim(0, 0.35); ax.set_ylabel("mean cosine between batches")
ax.set_xlabel("step range (seed 0, same neuron & step)")
ax.tick_params(axis="x", rotation=35)
ax.set_title("R5a. single 30-image probe gradients\nagree less and less over training")
ax = axes[1]
wins = ["1-50", "51-100", "101-150", "151-200"]
for k, (sd, vals) in enumerate(sorted(v3.items())):
    ax.plot(wins, [a for a, _ in vals], "o-", color=C_NET, alpha=0.4 + 0.12 * k, label="avg 750 img (set A vs B)" if k == 0 else None)
    ax.plot(wins, [b for _, b in vals], "s--", color=C_GREY, alpha=0.4 + 0.12 * k, label="single batch (1 vs 2)" if k == 0 else None)
ax.set_ylabel("same-window partition ARI"); ax.set_xlabel("step window (5 seeds)")
ax.set_title("R5b. v3: averaging raises same-window agreement")
ax.legend(frameon=False, fontsize=7)
ax = axes[2]
labels = ["v2 single-batch\nreference (L=1000)\nbatch 1-5 pairs", "v3 averaged\nreference\nset A vs B"]
data = [[float(v) for v in ari_b], [v for vs in ref.values() for v in vs]]
ax.boxplot(data, widths=0.5)
for i, d in enumerate(data):
    ax.plot(np.full(len(d), i + 1) + np.random.default_rng(0).uniform(-0.08, 0.08, len(d)), d, "o", color=C_NET, ms=4)
ax.set_xticks([1, 2], labels, fontsize=7)
ax.set_ylabel("ARI of the selected reference partitions")
ax.set_title("R5c. but picking ONE reference snapshot\nstays unstable")
save(fig, "R5_batch_dependence_v3_agreement.png")

# ---------------- R6 v3 튜닝 결과 ----------------
ts = pd.read_csv(ROOT / "experiments/results/v3_tune_summary.csv")
arm = pd.read_csv(ROOT / "experiments/results/v3_tune_by_arm.csv")
fig, axes = plt.subplots(1, 3, figsize=(12.5, 3.4))
ax = axes[0]
bins = np.linspace(0, 1, 11)
cent = (bins[:-1] + bins[1:]) / 2
for k, (opt, c) in enumerate([("adam", C_ADAM), ("sgd", C_NET)]):
    v = ts[ts.opt == opt].net_pct.clip(0, 0.999)
    h, _ = np.histogram(v, bins)
    ax.bar(cent + (k - 0.5) * 0.04, h, width=0.04, color=c, label=f"{opt} (mean {ts[ts.opt == opt].net_pct.mean():.2f}, n={len(v)})")
ax.axvline(0.5, ls="--", color="k", lw=0.8)
ax.set_xlabel("network percentile vs 10 random partitions (eval set)")
ax.set_ylabel("# (seed x L x set)")
ax.set_title("R6a. tuned network LR groups vs random")
ax.legend(frameon=False, fontsize=7, loc="upper center", bbox_to_anchor=(0.5, -0.22), ncol=2)
ax = axes[1]
rat = {opt: {"network": ts[ts.opt == opt].network_ratio, "layer": ts[ts.opt == opt].layer_ratio,
             "random": ts[ts.opt == opt].random_ratio_med} for opt in ("adam", "sgd")}
pos, labs, cols = [], [], []
for i, opt in enumerate(("adam", "sgd")):
    for j, (k, c) in enumerate(zip(rat[opt], [C_NET, C_LAYER, C_RAND])):
        pos.append(i * 4 + j); labs.append(f"{opt}\n{k}"); cols.append(c)
bp = ax.boxplot([rat[o][k] for o in ("adam", "sgd") for k in rat[o]], positions=pos, widths=0.7, patch_artist=True)
for b, c in zip(bp["boxes"], cols):
    b.set_facecolor(c)
ax.axhline(1, color="k", lw=0.8)
ax.set_xticks(pos, labs, fontsize=6.5)
ax.set_ylabel("loss-area ratio vs tuned single LR (<1 better)")
ax.set_title("R6b. only layer groups help (SGD ~1.5%)")
ax = axes[2]
d = arm.copy()
dflt = d[d.grouping == "default"].set_index(["seed", "L", "net", "opt"]).auc
d = d[d.grouping != "default"]
d["vs_default"] = d.apply(lambda r: r.auc / dflt.get((r.seed, r.L, r.net, "adam"), np.nan), axis=1)
order = [("adam", "single"), ("adam", "network"), ("sgd", "single"), ("sgd", "layer"), ("sgd", "network"), ("sgd", "random")]
vals = [d[(d.opt == o) & (d.kind == k)].vs_default.dropna() for o, k in order]
bp = ax.boxplot(vals, widths=0.6, patch_artist=True)
for b, (o, k) in zip(bp["boxes"], order):
    b.set_facecolor({"single": C_SINGLE, "network": C_NET, "layer": C_LAYER, "random": C_RAND}[k])
ax.axhline(1, color="k", lw=0.8)
ax.set_xticks(range(1, len(order) + 1), [f"{o}\n{k}" for o, k in order], fontsize=7)
ax.set_ylabel("loss area / untuned Adam 0.001")
ax.set_title("R6c. vs untuned Adam 0.001: tuned Adam is best\n(0.001 was not optimal; not a network/SGD gain)")
save(fig, "R6_v3_tuning.png")


# ---------------- R7 기준 분할의 가중 모듈러리티 Q (analysis/modularity_check.csv) ----------------
mq = pd.read_csv(ROOT / "analysis/modularity_check.csv")
mq["grp"] = np.select(
    [(mq.version == "v2") & (mq.analysis == "probe1_analysis"),
     (mq.version == "v2") & (mq.L == 1000),
     (mq.version == "v2"),
     (mq.version == "v3")],
    ["v2 probe1\nL=1000\n(5 seeds)", "v2 probe2-5\nL=1000\n(4 seeds x 4)", "v2 probe1\nL=100/200/500\n(5 seeds x 3)",
     "v3 avg A/B\nL=100/150/200\n(5 seeds x 2 sets x 3)"], "other")
groups = ["v2 probe1\nL=1000\n(5 seeds)", "v2 probe2-5\nL=1000\n(4 seeds x 4)",
          "v2 probe1\nL=100/200/500\n(5 seeds x 3)", "v3 avg A/B\nL=100/150/200\n(5 seeds x 2 sets x 3)"]
fig, ax = plt.subplots(figsize=(7.2, 4.4))
rng = np.random.default_rng(1)
for i, gname in enumerate(groups):
    sub = mq[mq.grp == gname]
    x = i + rng.uniform(-0.12, 0.12, len(sub))
    ax.scatter(x, sub.Q, color=C_NET if i else C_LAYER, s=22, zorder=3, label="reference partition Q" if i == 1 else None)
    ax.scatter(x, sub.Q_rewired_max, color=C_GREY, marker="_", s=70, zorder=2,
               label="null: max Louvain Q on 50 degree-preserving rewired graphs" if i == 1 else None)
    ax.scatter(x, sub.Q_random_max, color=C_RAND, marker="_", s=50, zorder=2,
               label="null: max Q of 200 size-matched random label shuffles" if i == 1 else None)
    ax.hlines(np.median(sub.Q), i - 0.25, i + 0.25, color="k", lw=1)
    if i == 0:
        ys = []
        for _, r in sub.sort_values("Q").iterrows():
            y = max(r.Q, ys[-1] + 0.03) if ys else r.Q
            ys.append(y)
            ax.annotate(f"seed{r.seed} {r.Q:.3f}", (i + 0.17, y), fontsize=6.5, va="center")
ax.axhline(0, color=C_GREY, lw=0.6)
ax.set_xticks(range(len(groups)), groups, fontsize=7.5)
ax.set_ylabel("weighted modularity Q")
ax.set_title("R7. modularity of selected reference partitions (orange = source of 'Q 0.43-0.56')")
ax.legend(frameon=False, fontsize=7, loc="upper center", bbox_to_anchor=(0.5, -0.28), ncol=1)
save(fig, "R7_modularity.png")

# ---------------- R8 층 + 네트워크 세분 (P1, SGD) ----------------
ln = pd.read_csv(ROOT / "experiments/results/v3_layernet_summary.csv")
fig, axes = plt.subplots(1, 2, figsize=(10, 3.4), gridspec_kw=dict(width_ratios=[1, 1.25]))
ax = axes[0]
ax.hist(ln.ln_pct, bins=np.arange(-0.05, 1.1, 0.1), color=C_NET, edgecolor="white")
ax.axvline(0.5, ls="--", color="k", lw=0.8)
ax.axvline(ln.ln_pct.mean(), color=C_LAYER, lw=1.5, label=f"mean {ln.ln_pct.mean():.2f} (chance 0.5, n={len(ln)})")
ax.set_xlabel("layer x network percentile vs 10 layer x random subdivisions")
ax.set_ylabel("# (seed x L x set)")
ax.set_title("R8a. network subdivision inside layers = random")
ax.legend(frameon=False, fontsize=7.5, loc="upper left")
ax = axes[1]
cols = [("layer_ratio", "layer\n(3 groups)", C_LAYER), ("layernet_ratio", "layer x network", C_NET), ("layerrand_med", "layer x random\n(median of 10)", C_RAND)]
bp = ax.boxplot([ln[c] for c, _, _ in cols], widths=0.55, patch_artist=True)
for b, (_, _, c) in zip(bp["boxes"], cols):
    b.set_facecolor(c)
for i in range(len(ln)):
    ax.plot([1, 2, 3], [ln[c].iloc[i] for c, _, _ in cols], color="#999999", lw=0.4, alpha=0.5, zorder=0)
for k, (c, _, _) in enumerate(cols):
    ax.text(k + 1, ax.get_ylim()[1] if False else 1.115, f"mean {ln[c].mean():.3f}", ha="center", fontsize=7.5)
ax.axhline(1, color="k", lw=0.8)
ax.set_xticks([1, 2, 3], [l for _, l, _ in cols], fontsize=8)
ax.set_ylabel("loss-area ratio vs tuned single LR (<1 better)")
ax.set_ylim(0.89, 1.13)
ax.set_title("R8b. SGD: subdividing layers adds nothing (lines = same combo)")
save(fig, "R8_layer_network_subdivision.png")

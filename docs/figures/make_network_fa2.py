"""기준 네트워크를 ForceAtlas2 배치로 다시 그린다 (보고서 §4.a-1, §4.d, 발표 11·23쪽).

당시 로직을 그대로 재현한다 (step_probe/exp.py make_network):
  - 5 step 창의 뉴런별 그래디언트 g_i(t) → s = ||g||, Δs = diff(s), q = cos(g(t), g(t+1))
  - 엣지 점수 = (corr(Δs) + corr(s) + corr(q)) / 3, 점수 > 0.5 이면 엣지(가중치 = 점수)
  - 커뮤니티 = 저장된 selection.json의 분할 (당시 Louvain, seed 42)
  - v3는 probe 묶음(1–25 또는 26–50)의 그래디언트를 step마다 평균한 뒤 같은 계산
다시 계산한 엣지와 점수가 저장된 graphml과 일치하는지 먼저 확인하고, 다르면 멈춘다.

노드 피처 (그 창의 실제 값):
  - 크기 = 창 평균 s (그래디언트 크기, 로그 스케일)
  - 모양 = 층 (n1–10 은닉1 ●, n11–30 은닉2 ■, n31–40 출력 ▲)
  - 색 = 커뮤니티 (단독 커뮤니티는 회색), core = 검은 굵은 테두리
  - 테두리 밖 숫자 없음; 노드 라벨 = 뉴런 번호
엣지: 두께·불투명도 = 점수(0.5–1), 커뮤니티 안 = 그 색, 사이 = 회색.
배치: networkx.forceatlas2_layout (가중치 = 엣지 점수, seed 42, scaling 30, gravity 1, strong gravity,
노드 겹침 방지, 3000회). 엣지가 없는 뉴런은 힘이 작용하지 않으므로 왼쪽 아래에 따로 둔다.
배치는 시각화용이며 거리 자체에는 정량적 의미가 없다.

입력 그래디언트는 Git LFS 아카이브에서 필요한 step만 푼다:
  tar -xzf data_archive/v2_seed42/v2_seed42_gradients.tar.gz -C /tmp/grads \
      run_v2_seed42_20261211_155144_914058/gradients/step_0721.pt ...
실행: python docs/figures/make_network_fa2.py --grad-dir /tmp/grads/run_v2_seed42_20261211_155144_914058/gradients
"""
import argparse, itertools, json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import networkx as nx
import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
p = argparse.ArgumentParser()
p.add_argument("--grad-dir", type=Path, required=True)
p.add_argument("--core-community-only", action="store_true",
               help="v2 기준 네트워크에서 core가 속한 커뮤니티만 따로 그림 (N1c)")
a = p.parse_args()

RUN = ROOT / "outputs/run_v2_seed42_20261211_155144_914058"
V3 = ROOT / "outputs/v3_avgnet/seed42"
JOBS = [  # (파일명, 제목, 첫 step, probe 묶음, selection.json)
    ("N1_v2_seed42_steps0721-0725_fa2.png", "v2 seed 42 · probe 1 (30 images) · steps 721–725 · reference network (L=1000)",
     721, (1, 1), RUN / "probe1_analysis/selection.json"),
    ("N2_v3_setA_steps0171-0175_fa2.png", "v3 seed 42 · set A = probe 1–25 averaged (750 images) · steps 171–175 · reference (L=200)",
     171, (1, 25), V3 / "avg01-25_L0200_analysis/selection.json"),
    ("N3_v3_setB_steps0056-0060_fa2.png", "v3 seed 42 · set B = probe 26–50 averaged (750 images) · steps 56–60 · reference (L=200)",
     56, (26, 50), V3 / "avg26-50_L0200_analysis/selection.json"),
]
PALETTE = ["#2a6fbb", "#e07b22", "#4c8c5a", "#c2533f", "#7b5ea7", "#0e9aa7", "#b8860b", "#d4679e", "#5d6d7e"]
LAYER = lambda n: 0 if int(n[1:]) <= 10 else (1 if int(n[1:]) <= 30 else 2)
SHAPE = ["o", "s", "^"]
LAYER_NAME = ["hidden 1 (n1–10)", "hidden 2 (n11–30)", "output (n31–40)"]


def correlation(x, y):  # exp.py 그대로
    ok = np.isfinite(x) & np.isfinite(y)
    x, y = x[ok], y[ok]
    if len(x) < 3 or np.ptp(x) == 0 or np.ptp(y) == 0:
        return float("nan")
    return float(np.corrcoef(x, y)[0, 1])


def window_history(first, lo, hi):
    hist = []
    for t in range(first, first + 5):
        u = torch.load(a.grad_dir / f"step_{t:04d}.pt", weights_only=False)
        probes = [f"update{i}" for i in range(lo, hi + 1)]
        if lo == hi:
            hist.append({n: u[probes[0]][n] for n in u[probes[0]]})
        else:  # v3_avg_network.py 와 같은 평균
            hist.append({n: torch.stack([u[pr][n] for pr in probes]).double().mean(0) for n in u[probes[0]]})
    return hist


summary = []
if a.core_community_only:
    JOBS = JOBS[:1]
for fname, title, first, (lo, hi), selp in JOBS:
    sel = json.loads(selp.read_text())
    saved = nx.read_graphml(ROOT / sel["reference"])
    hist = window_history(first, lo, hi)
    nodes = list(hist[0].keys())
    sig, feat = {}, {}
    for n in nodes:
        g = np.stack([h[n].numpy() for h in hist]).astype(float)
        s = np.linalg.norm(g, axis=1)
        den = s[:-1] * s[1:]
        q = np.divide((g[:-1] * g[1:]).sum(1), den, out=np.full_like(den, np.nan), where=den > 0)
        sig[n] = (np.diff(s), s, q)
        feat[n] = dict(s=float(s.mean()), q=float(np.nanmean(q)) if np.isfinite(q).any() else float("nan"))
    G = nx.Graph(); G.add_nodes_from(nodes)
    for i, j in itertools.combinations(nodes, 2):
        sc = sum(correlation(x, y) for x, y in zip(sig[i], sig[j])) / 3
        if sc > 0.5:
            G.add_edge(i, j, weight=sc)
    # ---- 저장된 graphml과 일치 확인
    e1 = {frozenset(e) for e in G.edges()}; e2 = {frozenset(e) for e in saved.edges()}
    assert e1 == e2, f"{fname}: edge set differs ({len(e1 ^ e2)})"
    dmax = max(abs(G[u][v]["weight"] - saved[u][v]["weight"]) for u, v in G.edges())
    assert dmax < 1e-9, f"{fname}: weight diff {dmax}"
    lab = {n: int(c) for n, c in sel["partition"].items()}
    comms = {}
    for n in nodes:
        comms.setdefault(lab[n], []).append(n)
    big = sorted([c for c in comms if len(comms[c]) >= 2], key=lambda c: -len(comms[c]))
    col = {c: PALETTE[k % len(PALETTE)] for k, c in enumerate(big)}
    ncol = {n: col.get(lab[n], "#bbbbbb") for n in nodes}
    Q = nx.community.modularity(G, list(map(set, comms.values())), weight="weight")

    if a.core_community_only:  # core가 속한 커뮤니티의 유도 부분그래프만 남김
        cc = lab[sel["core"][0]]
        members = [n for n in nodes if lab[n] == cc]
        Gfull = G
        G = G.subgraph(members).copy()
        nodes = members
        Qfull = Q
        out_deg = {n: sum(1 for v in Gfull[n] if lab[v] != cc) for n in members}
        fname = fname.replace("_fa2.png", "_core_community_fa2.png")
        title = title + f" · core community only ({len(members)} of 40 neurons)"
    # ---- ForceAtlas2 배치
    H = G.subgraph([n for n in nodes if G.degree(n) > 0])
    pos = nx.forceatlas2_layout(H, weight="weight", seed=42, max_iter=3000, gravity=1.0, scaling_ratio=30.0,
                                strong_gravity=True, linlog=False, node_size={n: 0.03 for n in H})
    iso = sorted([n for n in nodes if G.degree(n) == 0], key=lambda n: int(n[1:]))
    if iso:  # 엣지가 없는 뉴런은 배치 힘이 없으므로 왼쪽 아래 구석에 따로 둔다
        xy = np.array(list(pos.values())); x0, y0 = xy.min(0); span = np.ptp(xy, 0).max()
        for k, n in enumerate(iso):
            pos[n] = np.array([x0 + 0.06 * span * k, y0 - 0.10 * span])

    fig, ax = plt.subplots(figsize=(9.0, 7.2))
    for u, v, d in sorted(G.edges(data=True), key=lambda e: e[2]["weight"]):
        w = (d["weight"] - 0.5) / 0.5  # 0..1
        same = lab[u] == lab[v] and lab[u] in col
        ax.plot(*zip(pos[u], pos[v]), color=col[lab[u]] if same else "#9aa3ad",
                lw=0.4 + 2.6 * w, alpha=0.15 + 0.6 * w if same else 0.08 + 0.35 * w, zorder=1, solid_capstyle="round")
    svals = np.array([feat[n]["s"] for n in nodes])
    floor = svals[svals > 0].min()  # s = 0(죽은 뉴런)은 가장 작은 크기
    ls = np.log10(np.maximum(svals, floor)); lo_, hi_ = ls.min(), ls.max()
    size = {n: 70 + 480 * (np.log10(max(feat[n]["s"], floor)) - lo_) / (hi_ - lo_ + 1e-12) for n in nodes}
    core = set(sel["core"])
    for L in range(3):
        ns = [n for n in nodes if LAYER(n) == L]
        ax.scatter([pos[n][0] for n in ns], [pos[n][1] for n in ns], s=[size[n] for n in ns], c=[ncol[n] for n in ns],
                   marker=SHAPE[L], edgecolors=["#111111" if n in core else "white" for n in ns],
                   linewidths=[2.6 if n in core else 0.8 for n in ns], zorder=3)
    import matplotlib.patheffects as pe
    for n in nodes:  # 라벨은 노드 옆에 (작은 삼각형 안에서도 읽히도록)
        r = np.sqrt(size[n]) / 2 + 2
        ax.annotate(n, pos[n], xytext=(r * 0.75, r * 0.75), textcoords="offset points", ha="left", va="bottom",
                    fontsize=7.5 if n in core else 6.8, color="#111111" if n in core else "#333333",
                    fontweight="bold" if n in core else "normal", zorder=4,
                    path_effects=[pe.withStroke(linewidth=2.2, foreground="white")])
    ax.set_aspect("equal"); ax.axis("off")
    sizes = ", ".join(str(len(comms[c])) for c in big)
    single = sorted([comms[c][0] for c in comms if len(comms[c]) == 1], key=lambda n: int(n[1:]))
    if a.core_community_only:
        dens = nx.density(G); stren = {n: G.degree(n, weight="weight") for n in nodes}
        top = sorted(nodes, key=lambda n: -stren[n])[:3]
        ax.set_title(f"{title}\nForceAtlas2 (weight = edge score) · {G.number_of_edges()} internal edges · density {dens:.2f} · "
                     f"edges leaving the community {sum(out_deg.values())} · full-graph Q = {Qfull:.3f}\n"
                     f"core {{{', '.join(sorted(core, key=lambda n: int(n[1:])))}}} · highest internal strength: "
                     + ", ".join(f"{n} {stren[n]:.1f}" for n in top), fontsize=8.5)
    else:
        ax.set_title(f"{title}\nForceAtlas2 (weight = edge score) · {G.number_of_edges()} edges (score > 0.5) · "
                 f"communities {sizes}" + (f" + singletons {', '.join(single)}" if single else "") +
                 f" · Q = {Q:.3f} · core {{{', '.join(sorted(core, key=lambda n: int(n[1:])))}}}", fontsize=8.5)
    h = [Line2D([], [], marker=SHAPE[L], ls="", color="#666666", markersize=8, label=LAYER_NAME[L]) for L in range(3)]
    h += [Line2D([], [], marker="o", ls="", markerfacecolor="white", markeredgecolor="#111111", markeredgewidth=2.4,
                 markersize=9, label="core (thick black edge)")]
    h += [Line2D([], [], color="#9aa3ad", lw=0.6, label="edge score 0.5→"), Line2D([], [], color="#9aa3ad", lw=3, label="edge score →1.0")]
    h += [Line2D([], [], ls="", label=f"node size = mean ||g|| in window (log, {floor:.1e}–{svals.max():.1e})")]
    if iso:
        h += [Line2D([], [], ls="", label=f"bottom-left: no edge ({', '.join(iso)}; ||g|| = "
                     + ", ".join(f"{feat[n]['s']:.1e}" for n in iso) + ")")]
    ax.legend(handles=h, loc="upper center", bbox_to_anchor=(0.5, -0.01), ncol=2, frameon=False, fontsize=7.5)
    fig.tight_layout(); fig.savefig(OUT / fname, dpi=170, bbox_inches="tight"); plt.close(fig)
    summary.append((fname, G.number_of_edges(), round(Q, 4), dmax))
    print("saved", fname, "edges", G.number_of_edges(), "Q", round(Q, 4), "max |score diff| vs graphml", dmax)

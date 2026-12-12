"""Weighted modularity Q of every saved reference partition (selection.json).

Reads only files already in git: each selection.json gives the reference
graphml (edge weight = edge score) and the chosen partition. Q is computed with
networkx.community.modularity(weight="weight", resolution=1) on that graph.
Two references per graph:
  1) Q of 200 random partitions with the same community sizes (shuffled labels,
     rng seed 0). Weak null: any Louvain partition beats it.
  2) Louvain(seed 42) Q on 50 degree-preserving rewired copies of the same graph
     (double_edge_swap, edge weights shuffled over the new edges, rng seed 0).
     This asks whether the graph itself has more community structure than a
     random graph with the same degrees and weights.

Usage: python analysis/modularity_check.py > analysis/modularity_check.log
Writes analysis/modularity_check.csv.
"""
import csv, glob, json, re, sys
from pathlib import Path
import networkx as nx
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
rows = []
for f in sorted(glob.glob(str(ROOT / "outputs/**/selection.json"), recursive=True)):
    f = Path(f)
    sel = json.loads(f.read_text())
    ref = ROOT / sel["reference"] if not Path(sel["reference"]).is_absolute() else Path(sel["reference"])
    if not ref.exists():
        print(f"skip (no graph): {f.relative_to(ROOT)} -> {sel['reference']}", file=sys.stderr)
        continue
    g = nx.read_graphml(ref)
    lab = {n: int(c) for n, c in sel["partition"].items()}
    comms = {}
    for n in g.nodes:
        comms.setdefault(lab[n], set()).add(n)
    comms = list(comms.values())
    q = nx.community.modularity(g, comms, weight="weight") if g.number_of_edges() else float("nan")
    rng = np.random.default_rng(0)
    nodes = list(g.nodes); labels = [lab[n] for n in nodes]; rq = []
    for _ in range(200):
        perm = rng.permutation(labels); cc = {}
        for n, c in zip(nodes, perm):
            cc.setdefault(c, set()).add(n)
        rq.append(nx.community.modularity(g, list(cc.values()), weight="weight"))
    rw = []
    if g.number_of_edges() >= 4:
        r2 = np.random.default_rng(0); ws = [d["weight"] for *_, d in g.edges(data=True)]
        for k in range(50):
            h = nx.Graph(); h.add_nodes_from(g.nodes); h.add_edges_from(g.edges())
            nx.double_edge_swap(h, nswap=4 * h.number_of_edges(), max_tries=10 ** 5, seed=int(r2.integers(1 << 30)))
            for (u, v), w in zip(h.edges(), r2.permutation(ws)):
                h[u][v]["weight"] = float(w)
            cs = nx.community.louvain_communities(h, weight="weight", seed=42)
            rw.append(nx.community.modularity(h, cs, weight="weight"))
    rel = str(f.parent.relative_to(ROOT))
    version = "v3" if "v3_avgnet" in rel else ("v2" if "run_v2" in rel else "other")
    seed = re.search(r"seed(\d+)", rel).group(1)
    m = re.search(r"_L(\d+)_", rel); L = int(m.group(1)) if m else 1000
    rows.append(dict(version=version, seed=seed, analysis=Path(rel).name, L=L,
                     reference=ref.name, n_comm=len(comms),
                     n_comm_ge2=sum(len(c) >= 2 for c in comms), edges=g.number_of_edges(),
                     Q=round(q, 4), Q_random_mean=round(float(np.mean(rq)), 4),
                     Q_random_max=round(float(np.max(rq)), 4),
                     Q_rewired_mean=round(float(np.mean(rw)), 4), Q_rewired_max=round(float(np.max(rw)), 4),
                     Q_minus_rewired=round(q - float(np.mean(rw)), 4)))

out = ROOT / "analysis/modularity_check.csv"
with open(out, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
for r in rows:
    print("{version} seed{seed:>2} {analysis:<24} L={L:<4} {reference:<32} comm={n_comm:>2} (>=2: {n_comm_ge2}) "
          "edges={edges:>3} Q={Q:.4f} randQ={Q_random_mean:+.4f} (max {Q_random_max:+.4f}) "
          "rewiredQ={Q_rewired_mean:.4f} (max {Q_rewired_max:.4f})".format(**r))
for v in ["v2", "v3"]:
    for Lsel in sorted({r["L"] for r in rows if r["version"] == v}):
        qs = [r["Q"] for r in rows if r["version"] == v and r["L"] == Lsel]
        sub = [r for r in rows if r["version"] == v and r["L"] == Lsel]
        dq = [r["Q_minus_rewired"] for r in sub]
        above = sum(r["Q"] > r["Q_rewired_max"] for r in sub)
        print(f"summary {v} L={Lsel}: n={len(qs)} Q min {min(qs):.3f} median {np.median(qs):.3f} max {max(qs):.3f} | "
              f"Q - rewired mean: median {np.median(dq):+.3f} | Q > all 50 rewired: {above}/{len(sub)}")
src = [r for r in rows if r["version"] == "v2" and r["analysis"] == "probe1_analysis"]
print("source of 'Q 0.43-0.56' = v2 probe1 (update1) L=1000 reference partitions:",
      ", ".join(f"seed{r['seed']} {r['Q']:.3f}" for r in src))

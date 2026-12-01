"""MNIST baseline and fixed-probe gradient networks (CPU)."""
import argparse
import csv
import itertools
import json
import math
from pathlib import Path
from time import perf_counter

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx
import numpy as np
import torch
from sklearn.metrics import adjusted_rand_score
from torch import nn
from torch.utils.data import DataLoader, Subset
from torchvision.datasets import MNIST
from torchvision.transforms import ToTensor


def save_csv(path, rows):
    if rows:
        with path.open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=rows[0])
            writer.writeheader()
            writer.writerows(rows)


def correlations(values):
    centered = values - values.mean(axis=0)
    lengths = np.linalg.norm(centered, axis=0)
    denom = np.outer(lengths, lengths)
    return np.divide(centered.T @ centered, denom,
                     out=np.full_like(denom, np.nan), where=denom > 0)


def network(values, threshold, folder, probe):
    levels = correlations(values)
    changes = correlations(np.diff(values, axis=0))
    graph = nx.Graph()
    nodes = [f"n{i+1}" for i in range(values.shape[1])]
    graph.add_nodes_from(nodes)
    for i, j in itertools.combinations(range(len(nodes)), 2):
        score = min(levels[i, j], changes[i, j])
        if np.isfinite(changes[i, j]) and score >= threshold:
            graph.add_edge(nodes[i], nodes[j], weight=float(score),
                           level=float(levels[i, j]), change=float(changes[i, j]))
    groups = sorted(nx.connected_components(graph), key=len, reverse=True)
    membership = {node: k for k, group in enumerate(groups) for node in group}
    nx.set_node_attributes(graph, membership, "component")
    nx.write_graphml(graph, folder / f"probe{probe}.graphml")
    labels = [membership[n] for n in nodes]
    fig, ax = plt.subplots(figsize=(9, 9))
    nx.draw_networkx(graph, nx.circular_layout(graph), ax=ax, node_size=340,
                     font_size=8, node_color=labels, cmap=plt.cm.tab20, width=0.6)
    ax.set_title(f"{folder.name} / probe {probe}")
    fig.savefig(folder / f"probe{probe}.png")
    plt.close(fig)
    return labels, dict(edges=graph.size(), density=nx.density(graph),
                        components=len(groups), isolates=nx.number_of_isolates(graph),
                        largest=len(groups[0]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--data", default="./data")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--epochs", type=int, default=5)
    parser.add_argument("--checkpoints", type=int, default=24)
    parser.add_argument("--threshold", type=float, default=.7)
    parser.add_argument("--target", type=float, default=.90)
    parser.add_argument("--baseline-only", action="store_true")
    args = parser.parse_args()
    if not (args.epochs >= 1 and 0 < args.threshold <= 1 and 0 < args.target <= 1):
        parser.error("Check epochs, threshold and target.")
    torch.manual_seed(args.seed)
    torch.set_num_threads(1)
    data = MNIST(args.data, train=True, download=True, transform=ToTensor())
    ids = torch.randperm(len(data), generator=torch.Generator().manual_seed(42)).tolist()
    probes = [ids[i:i+30] for i in range(0, 90, 30)]
    batches = [(torch.stack([data[i][0] for i in p]), data.targets[p]) for p in probes]
    val = DataLoader(Subset(data, ids[90:6090]), batch_size=256)
    train = DataLoader(Subset(data, ids[6090:]), batch_size=32, shuffle=True,
                       generator=torch.Generator().manual_seed(args.seed))
    if not 4 <= args.checkpoints <= len(train):
        parser.error("checkpoints must be between 4 and the number of training batches.")
    checkpoints = np.linspace(1, len(train), args.checkpoints, dtype=int)
    args.out.mkdir(parents=True, exist_ok=False)
    config = dict(vars(args), out=str(args.out), probe_indices=probes,
                  checkpoint_steps=checkpoints.tolist(), split_seed=42)
    (args.out / "config.json").write_text(json.dumps(config, indent=2))
    model = nn.Sequential(nn.Flatten(), nn.Linear(784, 10), nn.ReLU(),
                          nn.Linear(10, 20), nn.ReLU(), nn.Linear(20, 10))
    weights = [layer.weight for layer in model if isinstance(layer, nn.Linear)]
    opt = torch.optim.Adam(model.parameters(), lr=.001)
    loss_fn = nn.CrossEntropyLoss()
    metrics, graphs, comparisons = [], [], []
    partitions = {}
    hit = None
    train_time = 0.
    start = perf_counter()
    for epoch in range(1, args.epochs + 1):
        folder = args.out / f"epoch{epoch:03}"
        folder.mkdir()
        traces = [[] for _ in probes]
        probe_seconds = 0.
        model.train()
        train_start = perf_counter()
        for step, (x, y) in enumerate(train, 1):
            opt.zero_grad(set_to_none=True)
            loss_fn(model(x), y).backward()
            opt.step()
            if not args.baseline_only and step in checkpoints:
                stamp = perf_counter()
                model.eval()
                for trace, (px, py) in zip(traces, batches):
                    grads = torch.autograd.grad(loss_fn(model(px), py), weights)
                    trace.append(torch.cat([g.norm(dim=1) for g in grads]).numpy())
                model.train()
                probe_seconds += perf_counter() - stamp
        train_time += perf_counter() - train_start - probe_seconds
        model.eval()
        correct, loss = 0, 0.
        with torch.no_grad():
            for x, y in val:
                logits = model(x)
                correct += (logits.argmax(1) == y).sum().item()
                loss += loss_fn(logits, y).item() * len(y)
        accuracy = correct / len(val.dataset)
        elapsed_at_eval = perf_counter() - start
        if hit is None and accuracy >= args.target:
            hit = dict(epoch=epoch, steps=epoch*len(train), train_s=train_time,
                       elapsed_s=elapsed_at_eval)
        stamp = perf_counter()
        if not args.baseline_only:
            np.save(folder / "norms.npy", np.asarray(traces))
            for p, trace in enumerate(traces, 1):
                labels, stats = network(np.array(trace, dtype=float), args.threshold, folder, p)
                for (e, q), previous in partitions.items():
                    if e == epoch or q == p:
                        comparisons.append(dict(epoch_a=e, probe_a=q, epoch_b=epoch,
                                                probe_b=p, ari=adjusted_rand_score(previous, labels)))
                partitions[epoch, p] = labels
                graphs.append(dict(epoch=epoch, probe=p, **stats))
            save_csv(args.out / "graphs.csv", graphs)
            save_csv(args.out / "stability.csv", comparisons)
        metrics.append(dict(epoch=epoch, steps=epoch*len(train), val_accuracy=accuracy,
                            val_ce=loss/len(val.dataset), cumulative_train_s=train_time,
                            probe_backward_calls=0 if args.baseline_only else 3*len(checkpoints),
                            probe_s=probe_seconds, graph_output_s=perf_counter()-stamp,
                            cumulative_elapsed_s=perf_counter()-start))
        save_csv(args.out / "metrics.csv", metrics)
        (args.out / "target.json").write_text(json.dumps(hit, indent=2))
        print(metrics[-1], flush=True)


if __name__ == "__main__":
    main()

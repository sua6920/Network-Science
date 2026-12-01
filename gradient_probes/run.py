"""MNIST baseline and fixed-probe gradient networks (CPU)."""
import argparse
import csv
import itertools
import json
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
from torch.utils.data import DataLoader, random_split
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


def partition(values, previous, threshold):
    levels = correlations(values)
    changes = None if previous is None else correlations(values - previous)
    graph = nx.Graph()
    nodes = [f"n{i}" for i in range(1, 41)]
    graph.add_nodes_from(nodes)
    for i, j in itertools.combinations(range(40), 2):
        level = float(levels[i, j])
        if not level >= threshold:
            continue
        attrs = dict(level=level, weight=level)
        if changes is not None:
            change = float(changes[i, j])
            if not change >= threshold:
                continue
            attrs.update(change=change, weight=min(level, change))
        graph.add_edge(nodes[i], nodes[j], **attrs)
    groups = sorted(nx.connected_components(graph), key=len, reverse=True)
    membership = {n: k for k, group in enumerate(groups) for n in group}
    nx.set_node_attributes(graph, membership, "component")
    return graph, [membership[n] for n in nodes], groups


def analyze(epoch, values, previous, args, partitions, comparisons):
    folder = args.out / f"epoch{epoch:03}"
    folder.mkdir()
    np.save(folder / "norms.npy", values)
    graph, labels, groups = partition(values, previous, args.threshold)
    nx.write_graphml(graph, folder / "network.graphml")
    fig, ax = plt.subplots(figsize=(9, 9))
    nx.draw_networkx(graph, nx.circular_layout(graph), ax=ax, node_size=340,
                     font_size=8, node_color=labels, cmap=plt.cm.tab20, width=.6)
    ax.set_title(f"Epoch {epoch}")
    fig.savefig(folder / "network.png")
    plt.close(fig)
    for e, prior in partitions.items():
        comparisons.append(dict(epoch_a=e, epoch_b=epoch,
                                ari=adjusted_rand_score(prior, labels),
                                same_rule=e > 1))
    partitions[epoch] = labels
    save_csv(args.out / "stability.csv", comparisons)
    halves = []
    for indices in (slice(None, None, 2), slice(1, None, 2)):
        prev = None if previous is None else previous[indices]
        halves.append(partition(values[indices], prev, args.threshold)[1])
    return dict(epoch=epoch, components=len(groups), edges=graph.size(),
                isolates=nx.number_of_isolates(graph), density=nx.density(graph),
                largest=len(groups[0]), split_half_ari=adjusted_rand_score(*halves))


def read_history(path):
    history = torch.load(path, map_location="cpu", weights_only=True)
    for e in range(1, len(history) + 1):
        probes = history[f"epoch{e}"]
        if len(probes) != 100:
            raise ValueError("Expected 100 fixed validation batches.")
        yield np.array([[probes[f"probe{p}"][f"n{i}"].norm().item()
                         for i in range(1, 41)] for p in range(1, 101)])


def train_epochs(args):
    torch.manual_seed(args.seed)
    torch.set_num_threads(1)
    data = MNIST(args.data, train=False, download=True, transform=ToTensor())
    train, val, _ = random_split(data, [6000, 3000, 1000],
                                 generator=torch.Generator().manual_seed(42))
    train_loader = DataLoader(train, batch_size=32, shuffle=True,
                              generator=torch.Generator().manual_seed(args.seed))
    val_loader = DataLoader(val, batch_size=30, shuffle=False)
    model = nn.Sequential(nn.Flatten(), nn.Linear(784, 10), nn.ReLU(),
                          nn.Linear(10, 20), nn.ReLU(), nn.Linear(20, 10))
    weights = [layer.weight for layer in model if isinstance(layer, nn.Linear)]
    opt = torch.optim.Adam(model.parameters(), lr=.001)
    criterion = nn.CrossEntropyLoss()
    metrics = []
    hit = None
    train_s = 0.
    start = perf_counter()
    for epoch in range(1, args.epochs + 1):
        model.train()
        stamp = perf_counter()
        for x, y in train_loader:
            opt.zero_grad(set_to_none=True)
            loss = criterion(model(x), y)
            loss.backward()
            opt.step()
        train_s += perf_counter() - stamp
        model.eval()
        correct, total_loss, probe_s = 0, 0., 0.
        rows = []
        for x, y in val_loader:
            with torch.set_grad_enabled(not args.baseline_only):
                logits = model(x)
                loss = criterion(logits, y)
            total_loss += loss.item() * len(y)
            correct += (logits.argmax(1) == y).sum().item()
            if not args.baseline_only:
                stamp = perf_counter()
                grads = torch.autograd.grad(loss, weights)
                rows.append(torch.cat([g.norm(dim=1) for g in grads]).numpy())
                probe_s += perf_counter() - stamp
        acc = correct / len(val)
        steps = epoch * len(train_loader)
        if hit is None and acc >= args.target:
            hit = dict(epoch=epoch, steps=steps, train_s=train_s, elapsed_s=perf_counter()-start)
        stamp = perf_counter()
        yield np.asarray(rows, dtype=float)
        metrics.append(dict(epoch=epoch, steps=steps, val_accuracy=acc,
                            val_ce=total_loss/len(val), cumulative_train_s=train_s,
                            probe_backward_calls=len(rows), probe_backward_s=probe_s,
                            analysis_output_s=perf_counter()-stamp,
                            cumulative_elapsed_s=perf_counter()-start))
        save_csv(args.out / "metrics.csv", metrics)
        (args.out / "target.json").write_text(json.dumps(hit, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--data", default="./data")
    parser.add_argument("--history", type=Path)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--epochs", type=int, default=5)
    parser.add_argument("--threshold", type=float, default=.7)
    parser.add_argument("--target", type=float, default=.90)
    parser.add_argument("--baseline-only", action="store_true")
    args = parser.parse_args()
    if not (args.epochs >= 1 and 0 < args.threshold <= 1 and 0 < args.target <= 1):
        parser.error("Check epochs, threshold and target.")
    if args.history and args.baseline_only:
        parser.error("--history and --baseline-only are mutually exclusive.")
    args.out.mkdir(parents=True, exist_ok=False)
    (args.out / "config.json").write_text(json.dumps(vars(args), default=str, indent=2))
    source = read_history(args.history) if args.history else train_epochs(args)
    previous, partitions, comparisons, graphs = None, {}, [], []
    for epoch, values in enumerate(source, 1):
        if not args.baseline_only:
            graphs.append(analyze(epoch, values, previous, args, partitions, comparisons))
            save_csv(args.out / "graphs.csv", graphs)
            previous = values
        print(f"Epoch {epoch} complete", flush=True)


if __name__ == "__main__":
    main()

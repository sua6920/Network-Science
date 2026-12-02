import torch
from torch import nn
from torchvision.datasets import MNIST
from torchvision.transforms import ToTensor
from torch.utils.data import DataLoader, random_split

# MLP
class MLP(nn.Module):
    def __init__(self):
        super().__init__()

        self.layer1 = nn.Linear(784, 10)
        self.layer2 = nn.Linear(10, 20)
        self.layer3 = nn.Linear(20, 10)
        self.activation = nn.ReLU()

        # 뉴런 매핑
        self.nodes1, self.nodes2, self.nodes3 = {}, {}, {}

        for i in range(1, 11):
            self.nodes1['n'+str(i)] = (self.layer1, i-1)

        for i in range(11, 31):
            self.nodes2['n'+str(i)] = (self.layer2, i-11)

        for i in range(31, 41):
            self.nodes3['n'+str(i)] = (self.layer3, i-31)

        self.nodes = {**self.nodes1, **self.nodes2, **self.nodes3}

    def forward(self, x):
        x = x.flatten(start_dim=1)

        z = self.layer1(x)
        self.h1 = self.activation(z)

        z = self.layer2(self.h1)
        self.h2 = self.activation(z)

        z = self.layer3(self.h2)
        self.h3 = z  # 출력층 ReLU 제거

        return self.h3


import argparse
import json
import re
import sys
import copy
import csv
import itertools
import random
import time
from pathlib import Path

import networkx as nx
import numpy as np
from sklearn.metrics import adjusted_rand_score


def write_csv(path, rows):
    with path.open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)


def _gradient(model, images, labels, criterion):
    model.eval()
    model.zero_grad()
    val_output = model(images)
    val_loss = criterion(val_output, labels)
    val_loss.backward()
    g = {}
    for neuron, (layer, idx) in model.nodes.items():
        g[neuron] = layer.weight.grad[idx].detach().cpu().clone()
    model.zero_grad()
    return g


def correlation(x, y):
    ok = np.isfinite(x) & np.isfinite(y)
    x, y = x[ok], y[ok]
    if len(x) < 3 or np.ptp(x) == 0 or np.ptp(y) == 0:
        return float('nan')
    return float(np.corrcoef(x, y)[0, 1])


def make_network(history, threshold, path):
    graph = nx.Graph()
    graph.add_nodes_from(history[0])
    signals = {}
    for neuron in graph:
        g = np.stack([obs[neuron].numpy() for obs in history]).astype(float)
        s = np.linalg.norm(g, axis=1)
        denom = s[:-1] * s[1:]
        q = np.divide((g[:-1]*g[1:]).sum(axis=1), denom,
                      out=np.full_like(denom, np.nan), where=denom > 0)
        signals[neuron] = np.diff(s), s, q
    rows = []
    for i, j in itertools.combinations(graph, 2):
        a, b, c = [correlation(x, y) for x, y in zip(signals[i], signals[j])]
        score = (a+b+c)/3
        rows.append(dict(i=i, j=j, a=a, b=b, c=c, score=score))
        if score >= threshold:
            graph.add_edge(i, j, weight=score)
    groups = {node:k for k, group in enumerate(nx.connected_components(graph))
              for node in group}
    nx.set_node_attributes(graph, groups, 'group')
    nx.write_graphml(graph, path.with_suffix('.graphml'))
    write_csv(path.parent.parent / 'edges' / path.with_suffix('.csv').name, rows)
    return [groups[node] for node in graph]


def evaluate(model, loader, criterion):
    model.eval()
    total, correct = 0., 0
    with torch.no_grad():
        for images, labels in loader:
            output = model(images)
            total += criterion(output, labels).item() * len(labels)
            correct += (output.argmax(1) == labels).sum().item()
    return total/len(loader.dataset), correct/len(loader.dataset)


class GroupAdam:
    """Adam moments stay in torch.optim.Adam. Rows in one group share a rate."""
    def __init__(self, model, groups, beta):
        self.nodes = list(model.nodes.values())
        self.groups = groups
        self.beta = beta
        self.rates = np.full(max(groups)+1, .001)
        self.previous_direction = {}

    @torch.no_grad()
    def step(self, optimizer):
        params = list(optimizer.param_groups[0]['params'])
        before = {p:p.clone() for p in params}
        if self.previous_direction:
            totals = np.zeros(len(self.rates))
            counts = np.zeros(len(self.rates))
            for (layer, idx), k in zip(self.nodes, self.groups):
                for p in (layer.weight, layer.bias):
                    totals[k] += (p.grad[idx]*self.previous_direction[p][idx]).sum().item()
                    counts[k] += p[idx].numel()
            self.rates = np.clip(self.rates+self.beta*totals/counts, 1e-6, .01)
        optimizer.step()
        self.previous_direction = {p:(before[p]-p)/.001 for p in params}
        for (layer, idx), k in zip(self.nodes, self.groups):
            for p in (layer.weight, layer.bias):
                p[idx].copy_(before[p][idx]-self.rates[k]*self.previous_direction[p][idx])


def identifier(value):
    if not re.fullmatch(r'[A-Za-z0-9_-]+', value):
        raise argparse.ArgumentTypeError('Use letters, digits, underscores or hyphens.')
    return value


def checkpoint_path(run, method, epoch):
    return run / 'models' / method / f'epoch_{epoch:04d}.pt'


def save_model(model, args, method, epoch):
    path = checkpoint_path(args.out, method, epoch)
    path.parent.mkdir(parents=True, exist_ok=True)
    torch.save(dict(model_name=args.model_name, version=args.version, method=method,
                    epoch=epoch, architecture='MLP-784-10-20-10-ReLU',
                    preprocessing='grayscale-28x28-ToTensor', state_dict=model.state_dict()), path)


def predict():
    from PIL import Image, ImageOps
    p = argparse.ArgumentParser()
    add_location(p)
    p.add_argument('--method', choices=['observation','adam','graph','random'], default='observation')
    p.add_argument('--epoch', type=int, required=True)
    p.add_argument('--image', type=Path, required=True)
    p.add_argument('--invert', action='store_true', help='For dark digits on a light background')
    a = p.parse_args(sys.argv[2:])
    path = checkpoint_path(a.out / a.model_name / a.version, a.method, a.epoch)
    if not path.is_file():
        p.error(f'Checkpoint does not exist: {path}')
    checkpoint = torch.load(path, map_location='cpu', weights_only=True)
    model = MLP()
    model.load_state_dict(checkpoint['state_dict'])
    model.eval()
    with Image.open(a.image) as original:
        image = original.convert('L').resize((28, 28), Image.Resampling.BILINEAR)
        if a.invert:
            image = ImageOps.invert(image)
        with torch.inference_mode():
            scores = model(ToTensor()(image).unsqueeze(0)).softmax(1)[0]
    print(f"{path} -> digit {scores.argmax().item()} (softmax {scores.max().item():.4f})")


def add_location(p):
    p.add_argument('--out', type=Path, default=Path('outputs'))
    p.add_argument('--model-name', type=identifier, default='mnist_mlp')
    p.add_argument('--version', type=identifier, default='v1')


def main(args):
    args.out = args.out / args.model_name / args.version
    args.out.mkdir(parents=True, exist_ok=False)
    for folder in ('models','gradients','networks','edges','metrics','groups','rates','s','config'):
        (args.out / folder).mkdir()
    (args.out / 'config' / 'run.json').write_text(json.dumps(vars(args), default=str, indent=2))
    print(f'Output directory: {args.out.resolve()}', flush=True)
    torch.set_num_threads(1)
    torch.manual_seed(args.seed)
    data = MNIST(root=args.data, download=True, train=False, transform=ToTensor())
    train, val, test = random_split(data, [.6,.3,.1], generator=torch.Generator().manual_seed(42))
    # Reserve the first three validation batches for gradient observation only.
    s = list(itertools.islice(DataLoader(val, batch_size=30), 3))
    val_loader = DataLoader(torch.utils.data.Subset(val, range(90,len(val))), batch_size=30)
    test_loader = DataLoader(test, batch_size=30)
    def train_batches(epoch):
        return DataLoader(train, batch_size=32, shuffle=True,
                          generator=torch.Generator().manual_seed(args.seed+epoch))
    model = MLP()
    criterion = nn.CrossEntropyLoss()
    optimizer = torch.optim.Adam(model.parameters(), lr=.001)
    steps = len(train_batches(0))
    partitions, history, metrics = {}, {}, []
    start = time.perf_counter()
    for epoch in range(1, args.epochs+1):
        model.train()
        for images,labels in train_batches(epoch):
            optimizer.zero_grad()
            output = model(images)
            batch_loss = criterion(output,labels)
            batch_loss.backward()
            optimizer.step()
        model.eval()
        snapshot = {}
        for i,(px,py) in enumerate(s,1):
             = f'{i}'
            snapshot[] = _gradient(model,px,py,criterion)
        save_model(model, args, 'observation', epoch)
        torch.save(snapshot, args.out / 'gradients' / f'epoch_{epoch:04d}.pt')
        history[f'epoch{epoch}'] = snapshot
        if epoch >= args.window:
            first = epoch - args.window + 1
            for  in snapshot:
                trace = [history[f'epoch{e}'][] for e in range(first,epoch+1)]
                key = f'epochs{first}-{epoch}_{}'
                partitions[key] = make_network(trace,args.threshold,args.out/'networks'/key)
        loss, acc = evaluate(model,val_loader,criterion)
        metrics.append(dict(method='observation',epoch=epoch,steps=epoch*steps,
                            loss=loss,accuracy=acc,elapsed=time.perf_counter()-start))
    torch.save(history,args.out/'gradients'/'gradient_history.pt')
    stability = []
    for a,b in itertools.combinations(partitions,2):
        stability.append(dict(left=a,right=b,ARI=adjusted_rand_score(partitions[a],partitions[b])))
    write_csv(args.out/'groups'/'stability.csv',stability)
    # Representative partition with the highest mean agreement among nontrivial candidates.
    candidates = [k for k,v in partitions.items() if 1 < len(set(v)) < len(v)]
    write_csv(args.out/'metrics'/'metrics.csv',metrics)
    if not candidates:
        print('Only trivial partitions. Inspect edges and rerun with another threshold.')
        return
    def agreement(key):
        return np.mean([r['ARI'] for r in stability if key in (r['left'],r['right'])])
    key = max(candidates,key=agreement)
    selected = partitions[key]
    shuffled = selected.copy()
    random.Random(args.seed).shuffle(shuffled)
    write_csv(args.out/'groups'/'groups.csv',[dict(source=key,node=n,graph=k,random=r)
              for n,k,r in zip(model.nodes,selected,shuffled)])
    weights = copy.deepcopy(model.state_dict())
    moments = copy.deepcopy(optimizer.state_dict())
    summary, rate_rows, _rows = [], [], []
    bipartite = nx.Graph()
    for name,groups in [('adam',None),('graph',selected),('random',shuffled)]:
        model.load_state_dict(weights)
        optimizer = torch.optim.Adam(model.parameters(),lr=.001)
        optimizer.load_state_dict(copy.deepcopy(moments))
        controller = GroupAdam(model,groups,args.beta) if groups is not None else None
        start = time.perf_counter()
        hit = 0 if metrics[args.epochs-1]['accuracy'] >= args.target else None
        for epoch in range(args.epochs+1,args.epochs+args.compare_epochs+1):
            model.train()
            for images,labels in train_batches(epoch):
                optimizer.zero_grad()
                output = model(images)
                batch_loss = criterion(output,labels)
                batch_loss.backward()
                if controller is None:
                    optimizer.step()
                else:
                    controller.step(optimizer)
            save_model(model, args, name, epoch)
            loss,acc = evaluate(model,val_loader,criterion)
            if hit is None and acc >= args.target:
                hit = (epoch-args.epochs)*steps
            metrics.append(dict(method=name,epoch=epoch,steps=epoch*steps,loss=loss,
                                accuracy=acc,elapsed=time.perf_counter()-start))
            if controller:
                rate_rows.extend(dict(method=name,epoch=epoch,group=k,lr=r)
                                 for k,r in enumerate(controller.rates))
        summary.append(dict(method=name,validation_accuracy=acc,validation_loss=loss,
                            additional_steps_to_target=hit,comparison_seconds=metrics[-1]['elapsed'],
                            common_observation_seconds=metrics[args.epochs-1]['elapsed'],
                            common__backwards=len(s)*args.epochs,
                            lr_groups=1 if groups is None else len(set(groups))))
        for i, (px, py) in enumerate(s, 1):
            with torch.no_grad():
                logits = model(px)
                _loss = criterion(logits, py).item()
                _acc = (logits.argmax(1)==py).float().mean().item()
             = f'{i}'
            baseline = _loss if name == 'adam' else bipartite['adam'][]['loss']
            bipartite.add_node(name,bipartite=0)
            bipartite.add_node(,bipartite=1)
            bipartite.add_edge(name,,loss=_loss,improvement=baseline-_loss)
            _rows.append(dict(method=name,=,loss=_loss,accuracy=_acc,
                                   loss_improvement_vs_adam=baseline-_loss))
        if args.test:
            summary[-1]['test_loss'],summary[-1]['test_accuracy'] = evaluate(model,test_loader,criterion)
        print(summary[-1])
    write_csv(args.out/'metrics'/'metrics.csv',metrics)
    write_csv(args.out/'metrics'/'summary.csv',summary)
    write_csv(args.out/'rates'/'rates.csv',rate_rows)
    write_csv(args.out/'s'/'_results.csv',_rows)
    nx.write_graphml(bipartite,args.out/'networks'/'method_.graphml')

if __name__=='__main__':
    if sys.argv[1:2] == ['predict']:
        predict()
        sys.exit(0)
    p = argparse.ArgumentParser()
    add_location(p)
    p.add_argument('--data',default='./data/')
    p.add_argument('--seed',type=int,default=42)
    p.add_argument('--epochs',type=int,default=5)
    p.add_argument('--compare-epochs',type=int,default=5)
    p.add_argument('--window',type=int,default=5)
    p.add_argument('--threshold',type=float,default=.5)
    p.add_argument('--target',type=float,default=.9)
    p.add_argument('--beta',type=float,default=1e-5)
    p.add_argument('--test',action='store_true')
    args = p.parse_args()
    if min(args.epochs,args.compare_epochs)<1 or not -1<=args.threshold<=1:
        p.error('Invalid epoch count or threshold')
    if not 4 <= args.window <= args.epochs:
        p.error('Require 4 <= window <= observation epochs')
    main(args)


    

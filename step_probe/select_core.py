"""VS Code 셀: from select_core import select_core; result = select_core(svg, networks)"""
from collections import Counter
from itertools import combinations
from pathlib import Path
import re
import xml.etree.ElementTree as ET

import numpy as np
import pandas as pd


def read_bars(svg, end_step):
    """첨부 SVG와 동일한 Matplotlib 형식. 축 범위 0..end_step."""
    root = ET.parse(svg, parser=ET.XMLParser(target=ET.TreeBuilder(insert_comments=True)))
    axes = root.find(".//*[@id='axes_1']")
    background = axes.find("./*[@id='patch_2']/{*}path")
    xs = [float(x) for x in re.findall(r'[ML]\s+([-\d.]+)', background.get('d'))]
    bars, labels = [], []
    for group in axes:
        path = group.find('{*}path')
        if path is not None and 'stroke: #555555' in path.get('style', ''):
            points = re.findall(r'[ML]\s+([-\d.]+)\s+([-\d.]+)', path.get('d'))
            x, y = np.array(points, dtype=float).T
            steps = (x - min(xs)) * end_step / (max(xs) - min(xs))
            if not np.allclose(steps / 5, np.round(steps / 5), atol=0.0001):
                raise ValueError('SVG의 축 범위 또는 5-step 격자를 확인하세요.')
            bars.append((round(min(steps)) + 1, round(max(steps)), min(y)))
        for element in group:
            if element.tag is ET.Comment:
                match = re.fullmatch(r'\{(n\d+(?:,n\d+)+)\}', element.text.strip())
                if match:
                    transform = group.find('{*}g').get('transform')
                    y = float(re.search(r'translate\([^ ]+ ([-\d.]+)\)', transform)[1])
                    labels.append((frozenset(match[1].split(',')), y))
    if len(bars) != len(labels) or not bars:
        raise ValueError('막대와 core 라벨 수가 다르거나 SVG 형식이 다릅니다.')
    offsets = [bar[2] - label[1] for bar, label in zip(bars, labels)]
    if np.ptp(offsets) > 0.01:
        raise ValueError('막대 순서와 라벨 높이 불일치')
    return [(s, e, nodes) for (s, e, _), (nodes, _) in zip(bars, labels)]


def node_order(core):
    return tuple(sorted(int(n[1:]) for n in core))


def select_core(svg, networks, end_step=1000, min_run=3, probe='update1'):
    """end_step은 SVG 생성에 사용한 마지막 step. networks는 같은 run의 networks 폴더.
    [수정 2026-12-12, 사용자 결정 A-1] 재결합 지표를 returns(모든 run 수−1) 대신
    recur = 길이 min_run 스냅샷 이상인 run 수 N_ℓ 로 교체. 근거: analysis/run_metric_check.py"""
    import networkx as nx
    from sklearn.metrics import adjusted_rand_score

    bars = read_bars(svg, end_step)
    counts = Counter(group for _, _, group in bars)
    names = [f'n{i}' for i in range(1, 41)]
    files, partitions = [], []
    networks = Path(networks)
    for first in range(1, end_step + 1, 5):
        path = networks / f'steps{first:04d}-{first+4:04d}_{probe}.graphml'  # [수정: probe 인자]
        graph = nx.read_graphml(path)
        if set(graph) != set(names):
            raise ValueError(f'뉴런 집합 불일치: {path}')
        groups = (nx.community.louvain_communities(graph, weight='weight', seed=42)
                  if graph.number_of_edges() else [{n} for n in graph])
        labels = {n: k for k, group in enumerate(groups) for n in group}
        partitions.append([labels[n] for n in names])
        files.append(path)
    partitions = np.asarray(partitions)
    # 서로 다른 {}에 남은 공통 원소도 후보에 포함. 실제 분리 여부는 원 분할에서 검사.
    candidates = set(counts)
    for a, b in combinations(counts, 2):
        shared = a & b
        if len(shared) >= 2:
            candidates.add(shared)
    rows, presence = [], {}
    for group in sorted(candidates, key=node_order):
        indices = np.array(node_order(group)) - 1
        hits = (partitions[:, indices] == partitions[:, indices[:1]]).all(axis=1)
        presence[group] = hits
        edges = np.diff(np.r_[0, hits, 0].astype(int))
        lengths = np.flatnonzero(edges == -1) - np.flatnonzero(edges == 1)
        rows.append(dict(core=group, bars=counts[group], size=len(group),
                         returns=max(0, len(lengths)-1),  # 참고용, 점수에는 미사용
                         recur=int((lengths >= min_run).sum()),
                         longest_steps=5 * int(max(lengths, default=0))))
    for start, end, group in bars:
        if not presence[group][(start-1)//5:end//5].all():
            raise ValueError(f'SVG core와 원 분할 불일치: {start}–{end}, {group}. 같은 run과 Louvain 분할을 확인하세요.')
    table = pd.DataFrame(rows)
    metrics = ['bars', 'size', 'recur', 'longest_steps']  # [수정 A-1] returns → recur
    table['score'] = table[metrics].rank(pct=True).mean(axis=1)
    table = table.sort_values(['score', 'longest_steps', 'recur', 'size', 'bars'],
                              ascending=False, kind='stable')
    winner = table.iloc[0].core
    snapshots = []
    for i in np.flatnonzero(presence[winner]):
        ari = np.mean([adjusted_rand_score(partitions[i], other)
                       for j, other in enumerate(partitions) if j != i])
        snapshots.append(dict(end_step=5*(i+1), path=files[i], mean_ari=ari))
    matches = pd.DataFrame(snapshots).sort_values(['mean_ari', 'end_step'],
                                                  ascending=[False, True])
    best = matches.iloc[0]
    print('지표별 상위 5개 (크기는 노드 수, 길이는 step)')
    for metric in metrics:
        print(metric, [(node_order(r.core), getattr(r, metric))
                       for r in table.nlargest(5, metric).itertuples()])
    print('선정 core', node_order(winner))
    print(matches.to_string(index=False))
    print('기준 네트워크', best.path)
    return table, matches, dict(zip(names, partitions[int(best.end_step)//5-1]))

    # %%

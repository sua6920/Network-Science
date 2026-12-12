# %%
import numpy as np
import pandas as pd
from itertools import combinations

wd = 5
spark_min, spark_max = 3, 6     # 단위: 스냅샷
persistent_cut = 0.80

# 전체 1,000 step의 사후 분석은 len(series).
# 첫 epoch만 보고 다음 학습에 적용하려면 40으로 바꾸세요.
n_observe = len(series)
observed = series[:n_observe]

nodes = sorted(observed[0][0].nodes, key=lambda n: int(n[1:]))
pairs = list(combinations(nodes, 2))
T = len(observed)

# X[t, k] = 스냅샷 t에서 k번째 뉴런 쌍이 같은 군집이면 1
X = np.empty((T, len(pairs)), dtype=bool)
for t, (_, communities) in enumerate(observed):
    label = {node: k for k, group in enumerate(communities) for node in group}
    X[t] = [label[a] == label[b] for a, b in pairs]

# 빨간 폭과 독립적으로 spark를 먼저 검출
# [start, stop)은 스냅샷 인덱스. stop 위치는 포함하지 않음.
sparks = []
for k, (a, b) in enumerate(pairs):
    x = X[:, k].astype(int)
    changes = np.diff(np.r_[0, x, 0])
    starts = np.flatnonzero(changes == 1)
    stops = np.flatnonzero(changes == -1)

    for start, stop in zip(starts, stops):
        if start > 0 and stop < T and spark_min <= stop - start <= spark_max:
            sparks.append((a, b, start, stop))

# 1) 정확히 등분되는 고정 폭만 검사
# 2) 한 폭에 최소 5개 스냅샷: 80%와 100%를 구분할 수 있게 함
# 3) 적어도 3개 폭: 대표 구간을 다른 구간들과 비교하기 위함
rows = []
for width in range(5, T // 3 + 1):
    if T % width:
        continue

    blocks = X.reshape(T // width, width, len(pairs))
    counts = blocks.sum(axis=1)
    persistent = counts / width >= persistent_cut

    # 한 spark가 두 폭에 걸치면 잘린 사건 1개
    n_cut = sum(start // width != (stop - 1) // width
                for _, _, start, stop in sparks)

    # 모든 폭에서 분모가 같도록 전체 '같이 있었던 쌍×시점 수'로 정규화
    total = counts.sum()
    coverage = counts[persistent].sum() / total if total else 0.0

    rows.append({
        "width_snapshots": width,
        "width_steps": width * wd,
        "n_bands": T // width,
        "spark_total": len(sparks),
        "spark_cut": n_cut,
        "persistent_coverage": coverage,
    })

scores = pd.DataFrame(rows)
if scores.empty:
    raise ValueError("현재 관측 길이에서 최소 폭·등분·구간 수 조건을 만족하는 후보가 없습니다.")

scores = scores.sort_values(
    ["spark_cut", "persistent_coverage", "width_steps"],
    ascending=[True, False, False],
)
print(scores.to_string(index=False))

valid = scores[scores["spark_cut"] == 0]
band_edges = None

if valid.empty:
    print("\n판정: 검출된 spark를 모두 보존하는 고정 폭이 없습니다.")
    print("가장 적게 잘리는 후보:", int(scores.iloc[0]["width_steps"]), "step")
else:
    # 지속형 포함률 동률이면 더 긴 폭을 선택
    W = int(valid.iloc[0]["width_snapshots"])
    band_edges = list(range(1, T * wd + 2, W * wd))
    print("\n선택된 고정 폭:", W * wd, "step")
    print("band_edges =", band_edges)
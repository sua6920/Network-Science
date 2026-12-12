"""v3 튜닝 결과 요약 (그림 없이 값만). 사용: python experiments/summarize_v3_tune.py
입력: outputs/v3_avgnet/seed*/tune/L*/net*/{opt}_{grouping}.json
지표 (최종 평가 세트 = probe 51–100 + test, 배치 순서 r=0,1,2 평균):
- auc: 평가 NLL 곡선 평균 (step 20..2000). auc_ratio = auc / 같은 조합의 single(전역 lr만 튜닝) auc. 1보다 작으면 좋음
- final_test_acc: 마지막 step test 정확도
- t90: 평가 정확도 0.90에 처음 도달한 step (미도달 inf)
- tune_obj: 튜닝 세트 목적함수 최종값 (표본 내)
- net_pct: network의 auc가 무작위 분할 10개보다 좋은 비율 (동률 0.5); 0.5가 우연 수준
"""
import json, glob, re
from pathlib import Path
import numpy as np, pandas as pd

rows = []
for f in glob.glob("outputs/v3_avgnet/seed*/tune/L*/net*/*_*.json"):
    if Path(f).name.startswith("base_"): continue
    d = json.loads(Path(f).read_text()); m = re.search(r"seed(\d+)/tune/L(\d+)/net([\d-]+)/", f)
    aucs, accs, t90s = [], [], []
    for fr in d["final"]:
        c = np.array(fr["curve"], dtype=float)
        if fr["diverged"] or len(c) < 2: aucs.append(np.inf); accs.append(np.nan); t90s.append(np.inf); continue
        aucs.append(c[1:, 1].mean()); accs.append(c[-1, 3]); hit = np.flatnonzero(c[:, 2] >= 0.90); t90s.append(c[hit[0], 0] if len(hit) else np.inf)
    best_obj = min([e["obj"] for e in d["evals"]], default=np.nan)
    rows.append(dict(seed=int(m[1]), L=int(m[2]), net=m[3], opt=d["opt"], grouping=d["grouping"], lr=d["lr"],
                     n_groups=len(d["groups"]), n_evals=d["n_evals"], tune_obj=best_obj,
                     auc=np.mean(aucs), final_test_acc=np.nanmean(accs), t90=np.mean(t90s)))
df = pd.DataFrame(rows)
df["kind"] = df.grouping.str.replace(r"\d+$", "", regex=True)
out = []
for (seed, L, net, opt), g in df.groupby(["seed", "L", "net", "opt"]):
    s = g[g.grouping == "single"]
    if not len(s): continue
    base = s.auc.iloc[0]; row = dict(seed=seed, L=L, net=net, opt=opt, single_lr=s.lr.iloc[0], single_auc=base,
                                     single_acc=s.final_test_acc.iloc[0], single_t90=s.t90.iloc[0])
    rnd = g[g.kind == "random"]
    for k in ["network", "layer"]:
        x = g[g.grouping == k]
        if len(x):
            row[f"{k}_ratio"] = x.auc.iloc[0] / base; row[f"{k}_acc"] = x.final_test_acc.iloc[0]; row[f"{k}_t90"] = x.t90.iloc[0]
            row[f"{k}_obj_ratio"] = x.tune_obj.iloc[0] / s.tune_obj.iloc[0]
    if len(rnd):
        row["n_random"] = len(rnd); row["random_ratio_med"] = float(np.median(rnd.auc / base))
        row["random_acc_med"] = float(np.median(rnd.final_test_acc))
        if "network_ratio" in row:
            v = rnd.auc.values / base; nr = row["network_ratio"]
            row["net_pct"] = float(np.mean(nr < v) + 0.5 * np.mean(nr == v))
            o = rnd.tune_obj.values; no = g[g.grouping == "network"].tune_obj.iloc[0]
            row["net_pct_tuneobj"] = float(np.mean(no < o) + 0.5 * np.mean(no == o))
    out.append(row)
R = pd.DataFrame(out)
res = Path("experiments/results"); df.to_csv(res / "v3_tune_by_arm.csv", index=False); R.to_csv(res / "v3_tune_summary.csv", index=False)
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40)
print(R.round(4).to_string())
if "net_pct" in R:
    print("\n== 집계 (무작위 10개가 다 끝난 조합만) ==")
    C = R[R.n_random == R.n_random.max()] if "n_random" in R else R
    for keys, g in C.groupby(["opt"]):
        print(f"{keys}: n={len(g)}  network auc비(대 single) 평균 {g.network_ratio.mean():.4f}, network<single {int((g.network_ratio<1).sum())}/{len(g)}, "
              f"무작위 대비 백분위 평균 {g.net_pct.mean():.2f} (튜닝목적 기준 {g.net_pct_tuneobj.mean():.2f}), "
              f"layer auc비 {g.layer_ratio.mean():.4f}, 무작위 auc비 중앙 {g.random_ratio_med.mean():.4f}")
    for keys, g in C.groupby(["opt", "net"]):
        print(f"  {keys}: n={len(g)} 백분위 {g.net_pct.mean():.2f}, auc비 {g.network_ratio.mean():.4f}")
    for keys, g in C.groupby(["opt", "L"]):
        print(f"  {keys}: n={len(g)} 백분위 {g.net_pct.mean():.2f}, auc비 {g.network_ratio.mean():.4f}")
    sg = R[R.opt == "sgd"].set_index(["seed", "L", "net"]); ad = R[R.opt == "adam"].set_index(["seed", "L", "net"])
    j = sg.join(ad, lsuffix="_sgd", rsuffix="_adam", how="inner")
    if len(j):
        j["sgdnet_vs_adam"] = j.network_ratio_sgd * j.single_auc_sgd / j.single_auc_adam
        print(f"\nSGD+network(튜닝) auc / Adam 단일(튜닝) auc: 평균 {j.sgdnet_vs_adam.mean():.4f}, 1 미만 {int((j.sgdnet_vs_adam<1).sum())}/{len(j)}")
        print(f"SGD 단일 / Adam 단일 auc: 평균 {(j.single_auc_sgd/j.single_auc_adam).mean():.4f}")

# ---- 기본값 기준선 (튜닝 없음: Adam 0.001, SGD 0.1). net01-25 폴더에만 저장, 묶음과 무관
dflt = df[df.grouping == "default"].set_index(["seed", "L", "opt"]).auc
if len(dflt):
    print("\n== 튜닝 없는 기본값 대비 (auc / 기본값 auc; 1 미만이면 기본값보다 좋음) ==")
    T = df[df.grouping != "default"].copy()
    T["vs_default_adam"] = [r.auc / dflt.get((r.seed, r.L, "adam"), np.nan) for r in T.itertuples()]
    for (opt, kind), g in T.groupby(["opt", "kind"]):
        print(f"  {opt:4s} {kind:8s}: 평균 {g.vs_default_adam.mean():.4f}, 1 미만 {int((g.vs_default_adam<1).sum())}/{len(g)}")
    a_def = df[(df.grouping == "default") & (df.opt == "adam")]
    print(f"  Adam 기본값 최종 test 정확도 평균 {a_def.final_test_acc.mean():.4f}")
    print(f"  최종 test 정확도 평균: " + ", ".join(f"{o}/{k} {g.final_test_acc.mean():.4f}" for (o, k), g in df.groupby(["opt", "kind"])))
print("\n== seed별 network 백분위 (adam | sgd) ==")
for seed, g in R.groupby("seed"):
    print(f"  seed {seed}: " + " | ".join(f"{o} {g[g.opt==o].net_pct.mean():.2f}" for o in ["adam", "sgd"]))

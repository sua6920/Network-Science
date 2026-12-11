"""compare.py 결과 요약 (그림 없이 값만). 사용: python experiments/summarize.py outputs/run_v2_seed*/
지표 (배치 순서 r마다 계산 후 평균):
- auc_ratio = 평가 NLL 곡선 평균(step 20..N) / 같은 r Adam의 값  (1보다 작으면 좋음)
- accel = t_adam* / t_method  (t_adam*: Adam이 최소 NLL에 처음 도달한 step, t_method: 그 NLL 이하 첫 도달 step; 미도달이면 0)
- 무작위 분할 대비: core·last의 auc_ratio가 무작위 20개(각각 r 평균) 중 몇 %보다 좋은가 (pct_better_than_random)
"""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd

rows = []
for run in sys.argv[1:]:
    for f in sorted(Path(run).glob("compare/*/curves.json")):
        d = json.loads(f.read_text())
        for r in d["results"]:
            c = np.array(r["curve"])  # step, nll, acc(eval), acc(test)
            rows.append(dict(seed=d["seed"], probe=d["probe"], L=d["branch_after"], arm=r["arm"], order=r["order"],
                             steps=c[:, 0], nll=c[:, 1], acc=c[:, 2], final_acc=c[-1, 2], final_test_acc=c[-1, 3]))
df = pd.DataFrame(rows)
base = {(r.seed, r.L, r.order): r for r in df[df.arm == "adam"].itertuples()}

def metrics(r):
    b = base[(r.seed, r.L, r.order)]
    auc = r.nll[1:].mean() / b.nll[1:].mean()
    i_star = int(np.argmin(b.nll)); target = b.nll[i_star]; t_adam = b.steps[i_star]
    hit = np.flatnonzero(r.nll <= target)
    accel = t_adam / r.steps[hit[0]] if len(hit) and r.steps[hit[0]] > 0 else 0.0
    return pd.Series(dict(auc_ratio=auc, accel=accel, final_acc=r.final_acc, final_test_acc=r.final_test_acc))

M = pd.concat([df[["seed", "probe", "L", "arm", "order"]], df.apply(metrics, axis=1)], axis=1)
M["group"] = M.arm.str.replace(r"\d+$", "", regex=True)
per = M.groupby(["seed", "probe", "L", "arm", "group"], as_index=False)[["auc_ratio", "accel", "final_acc", "final_test_acc"]].mean()

def table(sub):
    out = []
    for (seed, probe, L), g in sub.groupby(["seed", "probe", "L"]):
        rnd = g[g.group == "random"].auc_ratio.values
        row = dict(seed=seed, probe=probe, L=L)
        for arm in ["adam_hd", "core", "last"]:
            x = g[g.arm == arm]
            if len(x):
                row[f"{arm}_auc"] = x.auc_ratio.iloc[0]; row[f"{arm}_accel"] = x.accel.iloc[0]
        row["random_auc_med"] = np.median(rnd); row["random_auc_min"] = rnd.min(); row["random_auc_max"] = rnd.max()
        row["random_accel_med"] = np.median(g[g.group == "random"].accel)
        for arm in ["core", "last"]:
            if f"{arm}_auc" in row:
                row[f"{arm}_pct_better_than_random"] = float(np.mean(row[f"{arm}_auc"] < rnd))
        sh = g[g.group == "shufmult"].auc_ratio.values
        if len(sh): row["shufmult_auc_med"] = np.median(sh)
        out.append(row)
    return pd.DataFrame(out)

T = table(per)
out = Path("experiments/results"); out.mkdir(parents=True, exist_ok=True)
M.to_csv(out / "metrics_by_order.csv", index=False)
per.to_csv(out / "metrics_by_arm.csv", index=False)
T.to_csv(out / "summary.csv", index=False)
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)
fmt = lambda x: f"{x:.4f}" if isinstance(x, float) else str(x)
for title, q in [("본 실험 (seed 42, update1, L=1000)", (T.seed == 42) & (T.probe == "update1") & (T.L == 1000)),
                 ("#5(a) seed별 (update1, L=1000)", (T.probe == "update1") & (T.L == 1000)),
                 ("강건성 seed 0–3 × 배치 2–5 (L=1000)", (T.probe != "update1")),
                 ("관측 길이 절제 (update1)", (T.probe == "update1"))]:
    print(f"\n== {title}")
    cols = ["seed", "probe", "L", "adam_hd_auc", "core_auc", "last_auc", "random_auc_med", "random_auc_min", "random_auc_max",
            "core_pct_better_than_random", "last_pct_better_than_random", "shufmult_auc_med", "adam_hd_accel", "core_accel", "last_accel", "random_accel_med"]
    print(T[q][[c for c in cols if c in T]].sort_values(["L", "seed", "probe"], ascending=[False, True, True]).to_string(index=False, float_format=lambda x: f"{x:.4f}"))

# ---- 집계: 조건별 평균과 Adam보다 좋은(auc_ratio<1) 경우 수
print("\n== 집계 (seed 평균, auc_ratio<1 개수 / 전체)")
def agg(q, label):
    g = T[q]
    parts = [f"{label}: n={len(g)}"]
    for arm in ["adam_hd", "core", "last"]:
        c = f"{arm}_auc"
        if c in g and g[c].notna().any():
            parts.append(f"{arm} 평균 {g[c].mean():.4f} (Adam보다 좋음 {int((g[c] < 1).sum())}/{g[c].notna().sum()})")
    parts.append(f"random 중앙값 평균 {g.random_auc_med.mean():.4f}")
    for arm in ["core", "last"]:
        c = f"{arm}_pct_better_than_random"
        if c in g: parts.append(f"{arm}의 무작위 대비 백분위 평균 {g[c].mean():.2f}")
    print("  " + " | ".join(parts))
agg((T.probe == "update1") & (T.L == 1000), "#5(a) 5 seed, L=1000")
agg((T.probe != "update1"), "강건성 16회")
for L in [1000, 500, 200, 100]:
    agg((T.probe == "update1") & (T.L == L), f"절제 L={L}")

# ---- R2 배수의 근거: 커뮤니티별 q̄ 차이
print("\n== R2 입력: core 분할의 커뮤니티 q̄ (단독 제외) 범위와 배수")
for run in sys.argv[1:]:
    for f in sorted(Path(run).glob("compare/update1_L1000/curves.json")):
        d = json.loads(f.read_text()); info = d["arms"]["core"]["info"]
        big = {c: v for c, v in info.items() if len(v["members"]) >= 2}
        dead = [n for n, v in d["q"].items() if v == 0.0]
        print(f"  seed {d['seed']}: " + ", ".join(f"크기{len(v['members'])} q̄={v['q']:.4f}→×{v['mult']:.2f}" for v in big.values()) + f" | q=0(죽은 뉴런) {dead}")

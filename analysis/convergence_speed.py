"""수렴속도 재분석 (새 학습 없음): 기존 compare/*/curves.json의 평가 정확도 곡선에서
목표 정확도에 처음 도달한 step 수를 조건별로 비교한다.
- 정확도: 평가 세트(probe 51–100 + test, 2,500장), 20 step 간격 (해상도 20 step)
- 목표 정확도 (결과 보기 전 고정): 0.85, 0.88, 0.90
- 분기 시점(step 0)에 이미 목표를 넘은 경우는 해당 목표 비교에서 제외 (NaN)
- 미도달은 inf로 두고, 순위 비교(무작위 대비 백분위)에는 포함, 평균 비율에서는 제외
지표 (배치 순서 r별 계산 후 평균):
- t_target: 첫 도달 step
- speedup = t_adam / t_method (1보다 크면 빠름)
- pct_faster_than_random: core·last의 평균 t가 무작위 20개 분할보다 짧은 비율 (동률 0.5)
사용: python analysis/convergence_speed.py outputs/run_v2_seed*/
"""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd

TARGETS = [0.85, 0.88, 0.90]
rows = []
for run in sys.argv[1:]:
    for f in sorted(Path(run).glob("compare/*/curves.json")):
        d = json.loads(f.read_text())
        for r in d["results"]:
            c = np.array(r["curve"])
            row = dict(seed=d["seed"], probe=d["probe"], L=d["branch_after"], arm=r["arm"], order=r["order"],
                       acc0=c[0, 2])
            for T in TARGETS:
                if c[0, 2] >= T:
                    row[f"t{T}"] = np.nan
                else:
                    hit = np.flatnonzero(c[:, 2] >= T)
                    row[f"t{T}"] = c[hit[0], 0] if len(hit) else np.inf
            rows.append(row)
df = pd.DataFrame(rows)
df["group"] = df.arm.str.replace(r"\d+$", "", regex=True)
# 순서 r 평균 (inf가 하나라도 있으면 inf)
per = df.groupby(["seed", "probe", "L", "arm", "group"], as_index=False)[[f"t{T}" for T in TARGETS] + ["acc0"]].mean()
# adam_hd/adam 이 없는 배치(probe 2–5)는 같은 seed·L의 update1 결과 재사용
out = []
for (seed, probe, L), g in per.groupby(["seed", "probe", "L"]):
    base = per[(per.seed == seed) & (per.L == L) & (per.probe == "update1")]
    row = dict(seed=seed, probe=probe, L=L, acc_at_branch=g.acc0.iloc[0])
    for T in TARGETS:
        k = f"t{T}"
        ta = base[base.arm == "adam"][k].iloc[0]
        row[f"adam_{k}"] = ta
        if np.isnan(ta):
            continue
        ra = g[g.group == "random"][k].values
        row[f"random_med_{k}"] = np.median(ra)
        for arm in ["adam_hd", "core", "last"]:
            src = base if arm == "adam_hd" else g
            x = src[src.arm == arm][k]
            if not len(x): continue
            tv = x.iloc[0]
            row[f"{arm}_{k}"] = tv
            row[f"{arm}_speedup_{k}"] = ta / tv if np.isfinite(tv) and tv > 0 else (0.0 if not np.isfinite(tv) else np.nan)
            if arm != "adam_hd":
                row[f"{arm}_pct_faster_{k}"] = float(np.mean(tv < ra) + 0.5 * np.mean(tv == ra))
    out.append(row)
R = pd.DataFrame(out)
res = Path("analysis/results"); res.mkdir(parents=True, exist_ok=True)
R.to_csv(res / "convergence_speed.csv", index=False)
per.to_csv(res / "convergence_speed_by_arm.csv", index=False)
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 50)
print(R.round(3).to_string())
print("\n== 요약 (L별, 목표별) ==")
for L, g in R.groupby("L"):
    for T in TARGETS:
        k = f"t{T}"
        if f"core_{k}" not in g or g[f"core_{k}"].isna().all(): 
            print(f"L={L} 목표 {T}: 분기 시점에 이미 도달 → 비교 불가"); continue
        s = g.dropna(subset=[f"core_{k}"])
        print(f"L={L} 목표 {T}: n={len(s)}  Adam t 평균 {s[f'adam_{k}'].replace(np.inf,np.nan).mean():.0f}  "
              f"core speedup 평균 {s[f'core_speedup_{k}'].mean():.3f}, core>Adam {int((s[f'core_{k}']<s[f'adam_{k}']).sum())}/{len(s)}, "
              f"core 무작위대비 {s[f'core_pct_faster_{k}'].mean():.2f}  |  last speedup {s[f'last_speedup_{k}'].mean():.3f}, "
              f"last 무작위대비 {s[f'last_pct_faster_{k}'].mean():.2f}  |  adam_hd speedup {s[f'adam_hd_speedup_{k}'].mean():.3f}")

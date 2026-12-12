"""층 + 네트워크 세분 실험 요약 (SGD). 사용: python experiments/summarize_v3_layernet.py
입력: experiments/results/v3_tune_by_arm.csv (summarize_v3_tune.py가 생성; 먼저 실행할 것)
- auc_ratio = auc / 같은 조합 single auc (1 미만이면 좋음)
- ln_pct: layernet auc가 layerrand 10개보다 좋은 비율 (0.5 = 우연)
- layernet vs layer: 세분이 층 3그룹보다 나은가
"""
import numpy as np, pandas as pd
df = pd.read_csv("experiments/results/v3_tune_by_arm.csv")
df = df[df.opt == "sgd"]
out = []
for (seed, L, net), g in df.groupby(["seed", "L", "net"]):
    s = g[g.grouping == "single"]; ln = g[g.grouping == "layernet"]; lr = g[g.grouping.str.startswith("layerrand")]; ly = g[g.grouping == "layer"]
    if not (len(s) and len(ln) and len(lr)): continue
    b = s.auc.iloc[0]; v = lr.auc.values / b; x = ln.auc.iloc[0] / b
    out.append(dict(seed=seed, L=L, net=net, n_rand=len(lr), n_groups=int(ln.n_groups.iloc[0]),
                    layer_ratio=ly.auc.iloc[0] / b, layernet_ratio=x, layerrand_med=float(np.median(v)),
                    ln_pct=float(np.mean(x < v) + 0.5 * np.mean(x == v)),
                    ln_pct_tuneobj=float(np.mean(ln.tune_obj.iloc[0] < lr.tune_obj.values)),
                    layernet_acc=ln.final_test_acc.iloc[0], layer_acc=ly.final_test_acc.iloc[0]))
R = pd.DataFrame(out); R.to_csv("experiments/results/v3_layernet_summary.csv", index=False)
pd.set_option("display.width", 250); print(R.round(4).to_string())
if len(R):
    print(f"\n== 집계 (n={len(R)}) ==")
    print(f"층×네트워크 손실면적비 평균 {R.layernet_ratio.mean():.4f} | 층×무작위 중앙 평균 {R.layerrand_med.mean():.4f} | 층 3그룹 {R.layer_ratio.mean():.4f}")
    print(f"층×네트워크의 층×무작위 대비 백분위 평균 {R.ln_pct.mean():.2f} (튜닝목적 기준 {R.ln_pct_tuneobj.mean():.2f}); 0.5 = 우연, 표준오차 ≈ {0.29/np.sqrt(len(R)):.3f}")
    print(f"층×네트워크 < 층 3그룹: {int((R.layernet_ratio < R.layer_ratio).sum())}/{len(R)}")
    for k in ["net", "L", "seed"]:
        print("  " + k + ": " + ", ".join(f"{a} {g.ln_pct.mean():.2f}" for a, g in R.groupby(k)))

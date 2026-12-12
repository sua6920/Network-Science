# analysis: 지표 변경 근거 (v2 seed42, 검증 배치 1)

| 파일 | 내용 |
|---|---|
| run_metric_check.py / *_v2seed42.log / results/run_metric_check_v2seed42.json | run·공백 길이 분포, N_ℓ의 null 대비 유의성, 미래 동시소속 예측력 |
| hypergrad_edge_compare.py (+`--bias`) / *.log | 현재 엣지 점수 vs 하이퍼그래디언트 신호 h 상관 비교, 편향 효과 |
| make_evidence_figures.py → figures/fig1–5 | 위 결과 그림, core 순위 원본 vs A-1 |
| results/core_scores_{orig,A1}.csv | select_core 점수표 (원본 returns / A-1 recur≥3) |
| results/v2seed42_accuracy_by_step.csv | 저장된 가중치로 평가한 step별 정확도 (천장 효과 판단용) |

결정 (2026-12-12, 사용자): core 점수의 재결합 지표 returns → N₃(길이 3장 이상 run 수). 엣지 점수는 현재 방식 유지.
결과: v2 core는 그대로 {n7,n12,n17}, 기준 네트워크 steps0721-0725_update1 (A-1 점수 0.868, 2위 {n14,n35,n40} 0.865).

# 제출물: 그래디언트 공동변동 네트워크로 학습률 공유 단위를 정할 수 있는가

저자: 전수아 · [소속] · [이메일] · [과목명]

## 1. 제출 파일

| 파일 | 내용 |
|---|---|
| `docs/final/report_ko.pdf` | 보고서 (한국어, 본문 7쪽 + 부록). 원본 `report_ko.md` |
| `docs/final/presentation.pdf`, `presentation.pptx` | 발표 자료 (본편 26장 + 부록 3장, 12분, 발표자 노트에 시간 배분) |
| `docs/final/user_interaction_log.md` | 저자의 모든 질문·검증·로직 제안·로직 선택 기록 (AI 역할의 근거) |
| `step_probe/` | 학습·그래디언트 관측·네트워크 생성·core 선정 코드 (v1 원본 + v2 저장 추가) |
| `experiments/` | 학습률 비교 실험(v2), 평균 네트워크·튜닝(v3), 층×네트워크 실험 코드와 결과 CSV |
| `analysis/` | 무작위 모델 검정·강건성 분석 코드, 로그, 그림 |
| `docs/figures/` | 보고서 그림 R1–R8, 네트워크 그림 N1–N3와 생성 코드 |
| `outputs/` | 실행 기록(`runs_log.csv`), run별 config, 그래프(graphml), 기준 분할(selection.json), 곡선(curves.json) |
| `data/MNIST/raw/` | MNIST 원본 (torchvision 형식) |
| `data_archive/*/README.md`, `SHA256SUMS` | 대용량 값 파일 안내 (본체는 Git LFS) |
| `docs/*.md` | 연구 과정 문서: 원 연구 결정 문서, v2 설계, 비교 설계, 결과 문서, 결정 기록 |

zip에 넣지 않은 대용량 값(재생성 가능, 또는 LFS에서 받기):
- `data_archive/v2_seed42/v2_seed42_gradients.tar.gz` (1.95 GB, probe 그래디언트), `v2_seed42_states.tar.gz`, `v2_seed42_graphs.tar.gz`, `data_archive/v2_seed{0..3}/*_states.tar.gz`
- `outputs/run_v2_seed42_*/weights`, `optimizer` (step별 가중치·Adam 상태, 위 states 아카이브에 포함)
- 받는 법: GitHub 저장소 `sua6920/Network-Science` 클론 후 `git lfs pull --include="data_archive/v2_seed42/*"`, 그다음 `tar -xzf data_archive/v2_seed42/<파일> -C outputs/`

## 2. 환경

- Python 3.10 이상, CPU로 충분 (GPU 불필요)
- `pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu`
- `pip install numpy pandas scipy scikit-learn networkx matplotlib`
- 그림 N1–N3의 ForceAtlas2는 networkx 3.4 이상의 `nx.forceatlas2_layout`을 쓴다.
- 보고서 PDF 재생성: pandoc + Node.js Playwright (`docs/final/report_style.css`, `report_topdf.js`)
- 발표 재생성: 저자가 직접 고친 덱 `docs/deck/user_edit_20261213.pptx`(1–15장, 부록)에 `docs/deck/build_restyle.js`(pptxgenjs)로 만든 16–26장을 `docs/deck/merge_restyle.py`(python-pptx)로 넣음. 이전 단계: `build_final.js` + `copy_user_slides.py`

## 3. 재현 순서 (저장소 루트에서)

```bash
# ① 학습 + probe 그래디언트·가중치·Adam 상태 저장 (v2). 같은 SEED면 비트 단위로 같은 결과
SEED=42 python step_probe/exp.py            # 그림 생략이 기본(FIGURES=1이면 그림), 약 10–20분
for s in 0 1 2 3; do SEED=$s python step_probe/exp.py; done

# ② core·기준 네트워크 선정 (probe 1, 관측 1–1000)
RUN=outputs/run_v2_seed42_<시각> PROBE=update1 END=1000 python step_probe/new_exp.py
RUN=... PROBE=update1 END=1000 python step_probe/image2.py
RUN=... PROBE=update1 END=1000 python step_probe/select_core_action.py

# ③ v2 비교 실험 (core 선정 36건 + 분기 학습 시뮬레이션)
bash experiments/run_all.sh outputs/run_v2_seed42_* outputs/run_v2_seed{0,1,2,3}_*
python experiments/summarize.py

# ④ v3: batch 평균 네트워크 → 기준 네트워크 선정 → 튜닝 → 층×네트워크
for d in outputs/run_v2_seed*; do python experiments/v3_avg_network.py --run $d; done
bash experiments/run_v3_select.sh
bash experiments/run_v3_tune.sh && python experiments/summarize_v3_tune.py
bash experiments/run_v3_layernet.sh && python experiments/summarize_v3_layernet.py

# ⑤ 무작위 모델 검정·강건성 분석 (결과: analysis/*.log)
python analysis/run_metric_check.py        # N_ℓ vs 라벨 섞기 null
python analysis/hypergrad_edge_compare.py  # 엣지 정의별 다음 창 예측력
python analysis/q_reliability.py; python analysis/community_feature_reliability.py
python analysis/convergence_speed.py
python analysis/batch_robustness.py; python analysis/v3_set_agreement.py; python analysis/v3_consensus_check.py
python analysis/modularity_check.py        # 모듈러리티 vs 재배선 null·라벨 섞기 null

# ⑥ 그림
python analysis/make_evidence_figures.py
python docs/figures/make_report_figures.py
python docs/figures/make_network_fa2.py --grad-dir <압축 푼 gradients 폴더>
```

각 스크립트의 인자와 세부 설명은 `analysis/README.md`, `docs/results_comparison_v2.md`, `docs/results_v3_tuning.md`에 있다.

## 4. 그림과 코드·값의 대응

| 그림 | 코드 | 값 |
|---|---|---|
| N1–N3 네트워크 (ForceAtlas2) | `docs/figures/make_network_fa2.py` | LFS 그래디언트, `selection.json` |
| R7 모듈러리티 | `analysis/modularity_check.py` | `analysis/modularity_check.csv` |
| fig1–fig5 N₃·예측력 | `analysis/run_metric_check.py`, `hypergrad_edge_compare.py` | `analysis/*.log`, `analysis/results/` |
| R2 v2 비교 | `experiments/compare.py` | `experiments/results/summary.csv` |
| R3, R4 | `analysis/community_feature_reliability.py`, `convergence_speed.py` | `analysis/*.log` |
| R5 batch 의존성 | `analysis/batch_robustness.py`, `v3_set_agreement.py` | `analysis/*.log` |
| R6 튜닝, R8 층×네트워크 | `experiments/tune.py` | `experiments/results/v3_*summary.csv` |
| R1 천장 효과 | (가중치 평가) | `analysis/results/v2seed42_accuracy_by_step.csv` |

## 5. AI 사용
AI(Claude)는 저자가 정한 "쟁점 제기 → 선 제안 → 저자 결정 → 실행" 규칙 아래에서 코드 작성·실행, 집계, 그림·문서 초안을 맡은 도구였다. 결정과 해석은 저자가 했고, 그 기록이 `docs/final/user_interaction_log.md`다.

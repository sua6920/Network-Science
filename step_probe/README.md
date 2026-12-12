# step_probe: step 단위 probe 그래디언트 → Louvain → core 선정

업로드 원본 그대로 커밋함 (2026-12-11). 파일명만 정리:
`exp (1).py` → `exp.py`, `select_core (1).py` → `select_core.py` (`select_core_action.py`의 `from select_core import ...`에 맞춤).

실행 순서 (원본 기준, 저장소 루트에서 실행):

1. `exp.py` — 학습 1000 step + 매 step 검증 배치 100개 probe 그래디언트 → `outputs/run_*/gradients/step_XXXX.pt`, 5-step 그래프 `networks/`, `edges/`, ARI 그림, `probe1_analysis.pkl`
2. `new_exp.py` — 검증 배치 1의 GraphML 200개 → `probe1_analysis/node_changes.csv`, `stable_spans.csv`, 폭 비교 (마지막 셀 = `window.py`)
3. `image.py` — `group_spans_1-1000.svg`; `image2.py` — `core_events_1-1000.svg`
4. `select_core_action.py` (+ `select_core.py`) — core 선정, 기준 네트워크, `_gephi.graphml`, `_core.png`
   (`select_core_graph.py`는 action의 29–40행과 같은 조각)

연구 결정 기록: `docs/research_decisions_for_claude.md`

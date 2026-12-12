v2 seed 42 run `outputs/run_v2_seed42_20261211_155144_914058` (CPU, torch 2.15.0, code commit de041e9) 값 파일.

- `v2_seed42_gradients.tar.gz`: probe 그래디언트 `gradients/step_0001–1000.pt` (검증 배치 100 × 뉴런 40, 입력 가중치 행)
- `v2_seed42_states.tar.gz`: weights(step 0–1000, 가중치·편향), optimizer(Adam 상태), bias_gradients, rng, config.json, hypergrad_*.npy, probe1_analysis.pkl
- `v2_seed42_graphs.tar.gz`: edges CSV, networks graphml(20,000), ari
- `SHA256SUMS`

압축 해제: `git lfs pull` 후 `tar -xzf data_archive/v2_seed42/<파일> -C outputs/`

#!/bin/bash
# v3 튜닝 실험: seed 5개 × L ∈ {LS} × 네트워크 측정 묶음 {01-25, 26-50} × 옵티마이저 {sgd, adam}
# 각 조합: single(전역 lr) 먼저 → network, layer, random00–09 (같은 규칙·같은 예산의 좌표 탐색)
# 튜닝 채점 세트는 네트워크 측정 묶음과 겹치지 않게 (01-25 → 26-50, 26-50 → 01-25). 최종 평가: probe 51–100 + test
set -u
export PYTHONHASHSEED=0
LS=${LS:-"100 150 200"}; NR=${NR:-10}; P=${P:-4}
combos() { for d in outputs/v3_avgnet/seed*; do for L in $LS; do for s in 01-25 26-50; do for o in sgd adam; do echo "$d $L $s $o"; done; done; done; done; }
job() {  # d L set opt grouping
  local d=$1 L=$2 s=$3 o=$4 g=$5; local t=$([ $s = 01-25 ] && echo 26-50 || echo 01-25)
  local out=$d/tune/L$(printf %04d $L)/net$s; mkdir -p $out/logs
  python experiments/tune.py --run $d --opt $o --grouping $g --end $L --partition $d/avg${s}_L$(printf %04d $L)_analysis/selection.json \
    --tune-probes $(echo $t | sed 's/^0//; s/-0/-/') --out $out > $out/logs/${o}_${g}.log 2>&1 && echo "OK $out $o $g: $(tail -1 $out/logs/${o}_${g}.log)" || echo "FAIL $out $o $g (see $out/logs/${o}_${g}.log)"
}
export -f job
combos | xargs -P $P -L 1 bash -c 'job "$0" "$1" "$2" "$3" single'
combos | while read d L s o; do for g in network layer $(seq -f "random%02g" 0 $((NR-1))); do echo "$d $L $s $o $g"; done; done | xargs -P $P -L 1 bash -c 'job "$0" "$1" "$2" "$3" "$4"'

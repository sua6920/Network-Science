#!/bin/bash
# 층 + 네트워크 세분 실험 (2026-12-13 사용자 승인): 층(layer) 결과가 이미 있는 v3 튜닝 조합에
# layernet(층 × 커뮤니티) + layerrand00–09(층 안 무작위 세분, 같은 크기)를 추가. SGD만 (층 효과가 SGD에서만 나타남).
# single(base_sgd.json)은 기존 v3 결과 재사용.
set -u
export PYTHONHASHSEED=0
NR=${NR:-10}; P=${P:-4}
for d in outputs/v3_avgnet/seed*; do for L in 100 150 200; do for s in 01-25 26-50; do
  for g in layernet $(seq -f "layerrand%02g" 0 $((NR-1))); do echo "$d $L $s sgd $g"; done
done; done; done | xargs -P $P -L 1 bash -c 'source <(declare -f job 2>/dev/null); d=$0 L=$1 s=$2 o=$3 g=$4; t=$([ $s = 01-25 ] && echo 26-50 || echo 1-25)
  out=$d/tune/L$(printf %04d $L)/net$s
  python experiments/tune.py --run $d --opt $o --grouping $g --end $L --partition $d/avg${s}_L$(printf %04d $L)_analysis/selection.json \
    --tune-probes $t --out $out > $out/logs/${o}_${g}.log 2>&1 && echo "OK $out $o $g: $(tail -1 $out/logs/${o}_${g}.log)" || echo "FAIL $out $o $g"'

#!/bin/bash
# v3: batch 평균 네트워크로 기준 네트워크 선정 (기존 new_exp → image2 → select_core_action 그대로, PROBE=avgXX-YY)
# seed 5개 × 묶음 {avg01-25, avg26-50} × 관측 구간 끝 END ∈ {50,100,150,200}
set -u
export MPLBACKEND=Agg PYTHONHASHSEED=0
one() {  # dir probe END
  local log=$1/logs/select_${2}_L$(printf %04d $3).log; mkdir -p $1/logs; : > $log
  for f in new_exp image2 select_core_action; do
    RUN=$1 PROBE=$2 END=$3 python step_probe/$f.py >> $log 2>&1 || { echo "FAIL $f $1 $2 $3 (see $log)"; return 1; }
  done
  echo "OK $1 $2 L=$3: $(grep -o '선정된 core:.*' $log | tail -1)"
}
export -f one
for d in outputs/v3_avgnet/seed*; do for pr in ${SETS:-avg01-25 avg26-50}; do for L in ${LS:-50 100 150 200}; do echo "$d $pr $L"; done; done; done \
  | xargs -P ${P:-4} -L 1 bash -c 'one "$0" "$1" "$2"'

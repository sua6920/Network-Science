#!/bin/bash
# 비교 실험 전체 실행 (docs/comparison_design_v3.md 개정 2). 저장소 루트에서 실행.
# 1) seed별 core 선정: seed 42·0–3 × (update1, L=1000/500/200/100), seed 0–3 × (update2–5, L=1000)
# 2) compare.py 를 3개씩 병렬 실행
set -u
PY=${PY:-python}
export MPLBACKEND=Agg PYTHONHASHSEED=0
RUNS="$@"   # run 폴더들 (첫 번째가 seed 42)
JOBS=${JOBS:-experiments/jobs.txt}; : > $JOBS
select_core() {  # run probe L
  local log=$1/logs/select_${2}_L$(printf %04d $3).log; mkdir -p $1/logs
  for f in new_exp image2 select_core_action; do
    RUN=$1 PROBE=$2 END=$3 $PY step_probe/$f.py >> $log 2>&1 || { echo "FAIL $f $1 $2 $3 (see $log)"; return 1; }
  done
  echo "OK select $1 $2 L=$3: $(grep -o '선정된 core:.*' $log | tail -1)"
}
for run in $RUNS; do
  seed=$(grep -o '"seed": [0-9]*' $run/config.json | grep -o '[0-9]*$')
  for L in 1000 500 200 100; do
    if [ "$seed" = 42 ] && [ $L = 1000 ]; then echo "OK select $run update1 L=1000 (기존 결과 사용)"; else select_core $run update1 $L || continue; fi
    echo "--run $run --probe update1 --end $L" >> $JOBS
  done
  if [ "$seed" != 42 ]; then
    for b in 2 3 4 5; do
      select_core $run update$b 1000 && echo "--run $run --probe update$b --end 1000 --baselines 0" >> $JOBS
    done
  fi
done
echo "compare 작업 $(wc -l < $JOBS)개 시작"
xargs -P 3 -L 1 -I{} sh -c "$PY experiments/compare.py {} > /tmp/cmp_\$(echo '{}' | md5sum | cut -c1-8).log 2>&1 && echo 'OK compare {}' || echo 'FAIL compare {}'" < $JOBS
echo "전체 완료"

#!/bin/bash
# P12: reference-frame test (docs/research/17-p12-reference-frame-test.md). Arms A self / B closed / C open, stock face, 53 hard sentences.
W=/c/Users/anaim/ai-video-work; R=/c/Users/anaim/ai-research-for-video-; H=$R/harness; HW=C:/Users/anaim/ai-research-for-video-/harness
PYM=/c/Users/anaim/anaconda3/envs/musetalk/python.exe; PYMW=C:/Users/anaim/anaconda3/envs/musetalk/python.exe; PYS=/c/Users/anaim/anaconda3/envs/syncnet/python.exe
export PATH="/c/Users/anaim/anaconda3/envs/musetalk/Library/bin:$PATH" PYTHONUTF8=1 MSYS_NO_PATHCONV=1 PYTHONPATH=C:/Users/anaim/ai-video-work/MuseTalk
mkdir -p $W/p12
python - <<'PY'
import csv
pairs={r['id']:r for r in csv.DictReader(open('C:/Users/anaim/ai-video-work/p1/audio/pairs.tsv',encoding='utf-8'),delimiter='\t')}
ids=[r['id'] for r in csv.DictReader(open('C:/Users/anaim/ai-video-work/p12/items.tsv',encoding='utf-8'),delimiter='\t')]
import os
for arm in 'abc':
    with open(f'C:/Users/anaim/ai-video-work/p12/items_closure_{arm}.tsv','w',encoding='utf-8',newline='') as f:
        w=csv.writer(f,delimiter='\t'); w.writerow(['id','path','lang','text'])
        for i in ids: w.writerow([i,f'C:/Users/anaim/ai-video-work/p12/{arm}/{arm}_{i}.mp4',pairs[i]['lang'],pairs[i]['text']])
PY
cd $W/MuseTalk
for pair in "a self" "b closed" "c open"; do set -- $pair
  echo "P12 gen arm $1 $(date +%H:%M) clock $(nvidia-smi --query-gpu=clocks.sm,temperature.gpu --format=csv,noheader)"
  $PYM $HW/overnight/guard.py -- $PYMW $HW/eval/bench_ref.py C:/Users/anaim/ai-video-work/v10_stock.mp4 C:/Users/anaim/ai-video-work/p12/$1 C:/Users/anaim/ai-video-work/p12/items.tsv --tag $1 --ref $2 < /dev/null > $W/p12/gen_$1.log 2>&1
  echo "P12 gen arm $1 rc=$? $(date +%H:%M)"
done
cd $H/eval
for arm in a b c; do $PYS closure_events.py $R/results/round3/p12_$arm $W/p12/items_closure_$arm.tsv < /dev/null > $W/p12/score_$arm.log 2>&1; echo "score $arm rc=$?"; done
cd $R; $PYS harness/eval/p12_analyze.py results/round3/p12_a results/round3/p12_b results/round3/p12_c > $W/p12/analysis.log 2>&1
echo "P12 ALL DONE"

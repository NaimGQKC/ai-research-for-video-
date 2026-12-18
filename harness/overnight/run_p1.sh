#!/bin/bash
# P1: generate all 212 clips with untouched MuseTalk 1.5 (one model load), then score closure events.
W=/c/Users/anaim/ai-video-work
R=/c/Users/anaim/ai-research-for-video-
H=$R/harness
PYM=/c/Users/anaim/anaconda3/envs/musetalk/python.exe
PYS=/c/Users/anaim/anaconda3/envs/syncnet/python.exe
export PATH="/c/Users/anaim/anaconda3/envs/musetalk/Library/bin:$PATH" PYTHONUTF8=1
export PYTHONPATH=C:/Users/anaim/ai-video-work/MuseTalk
until grep -q "^done" $W/ft/p5/run.log; do sleep 20; done
echo "P1 start $(date +%H:%M)"
mkdir -p $W/p1/clips
cd $W/MuseTalk
$PYM $H/overnight/guard.py -- $PYM $H/eval/bench.py C:/Users/anaim/ai-video-work/ft/clips/en_driver.mp4 C:/Users/anaim/ai-video-work/p1/clips C:/Users/anaim/ai-video-work/p1/audio/pairs.tsv --tag mt < /dev/null > $W/p1/gen.log 2>&1
echo "P1 GEN rc=$? $(date +%H:%M)"
python - <<'PY'
import csv
rows=list(csv.DictReader(open('C:/Users/anaim/ai-video-work/p1/audio/pairs.tsv',encoding='utf-8'),delimiter='\t'))
import os
with open('C:/Users/anaim/ai-video-work/p1/items_closure.tsv','w',encoding='utf-8',newline='') as f:
    w=csv.writer(f,delimiter='\t'); w.writerow(['id','path','lang','text'])
    for r in rows:
        p=f"C:/Users/anaim/ai-video-work/p1/clips/mt_{r['id']}.mp4"
        if os.path.exists(p): w.writerow([r['id'],p,r['lang'],r['text']])
PY
cd $H/eval
$PYS closure_events.py $R/results/round3/p1 $W/p1/items_closure.tsv < /dev/null > $W/p1/score.log 2>&1
echo "P1 SCORE rc=$? $(date +%H:%M)"
echo "P1 ALL DONE"

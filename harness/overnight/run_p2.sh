#!/bin/bash
# P2 step 1: SyncNet offset on 120 stratified P1 clips (15 per language x difficulty x voice), clips shrunk to 640 px wide.
W=/c/Users/anaim/ai-video-work
R=/c/Users/anaim/ai-research-for-video-
H=$R/harness
export PATH="/c/Users/anaim/anaconda3/envs/musetalk/Library/bin:$PATH" PYTHONUTF8=1
until grep -q "P1 GEN" $W/ft/run_p1.log; do sleep 30; done
mkdir -p $W/p1/small
python - <<'PY' | tr -d "\r" > $W/p1/p2_list.txt
import csv, random, collections
random.seed(41)
rows=list(csv.DictReader(open('C:/Users/anaim/ai-video-work/p1/audio/pairs.tsv',encoding='utf-8'),delimiter='\t'))
cells=collections.defaultdict(list)
for r in rows: cells[(r['lang'],r['difficulty'],r['voice'])].append(r['id'])
for k,v in sorted(cells.items()):
    for i in random.sample(v,15): print(i)
PY
for id in $(cat $W/p1/p2_list.txt); do
  [ -f $W/p1/clips/mt_$id.mp4 ] && ffmpeg -y -loglevel error -i $W/p1/clips/mt_$id.mp4 -vf scale=640:-2 -c:v libx264 -crf 14 -c:a copy $W/p1/small/mt_$id.mp4 < /dev/null
done
files=$(for id in $(cat $W/p1/p2_list.txt); do echo C:/Users/anaim/ai-video-work/p1/small/mt_$id.mp4; done)
/c/Users/anaim/anaconda3/envs/syncnet/python.exe $H/eval/score_sync.py C:/Users/anaim/ai-video-work/syncnet_python $R/results/round3/p2_sync.csv $files < /dev/null > $W/p1/p2_sync.log 2>&1
echo "P2 STEP1 DONE rc=$?"

#!/bin/bash
# P18: silence-referenced audio extrapolation (docs/research/23-p18-silence-extrapolation.md). Waits for P14/P15.
W=/c/Users/anaim/ai-video-work
PYM=C:/Users/anaim/anaconda3/envs/musetalk/python.exe; PYS=C:/Users/anaim/anaconda3/envs/syncnet/python.exe
export PATH="/c/Users/anaim/anaconda3/envs/musetalk/Library/bin:$PATH" PYTHONUTF8=1 MSYS_NO_PATHCONV=1 PYTHONPATH=C:/Users/anaim/ai-video-work/MuseTalk
until grep -q "P14 ALL DONE" $W/p14_master.log; do sleep 30; done
cd $W/MuseTalk; VID=C:/Users/anaim/ai-video-work/ft/clips/en_driver.mp4
for w in 1.0 1.5 2.0; do
  mkdir -p $W/p18/w$w
  echo "P18 gen w=$w $(date +%H:%M) clock $(nvidia-smi --query-gpu=clocks.sm,temperature.gpu --format=csv,noheader)"
  $PYM C:/Users/anaim/ai-research-for-video-/harness/product/tight_batch.py $VID C:/Users/anaim/ai-video-work/p14_items.tsv C:/Users/anaim/ai-video-work/p18/w$w --margins 7 --cfgw $w < /dev/null > $W/p18/gen_w$w.log 2>&1
  echo "P18 gen w=$w rc=$? $(date +%H:%M)"
done
for w in 1.0 1.5 2.0; do
  files=$(ls $W/p18/w$w/m7_*.mp4 | sed 's#/c/#C:/#')
  $PYS C:/Users/anaim/ai-research-for-video-/harness/eval/score_sync.py C:/Users/anaim/ai-video-work/syncnet_python C:/Users/anaim/ai-research-for-video-/results/round3/p18_sync_w$w.csv $files < /dev/null > $W/p18/sync_w$w.log 2>&1
  echo "P18 sync w=$w rc=$? $(date +%H:%M)"
done
echo "P18 ALL DONE"

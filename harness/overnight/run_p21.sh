#!/bin/bash
# P21 jaw-follow warp (docs/research/26-p21-jaw-follow-warp.md). Waits for P20.
W=/c/Users/anaim/ai-video-work
PYM=C:/Users/anaim/anaconda3/envs/musetalk/python.exe; PYS=C:/Users/anaim/anaconda3/envs/syncnet/python.exe
export PATH="/c/Users/anaim/anaconda3/envs/musetalk/Library/bin:$PATH" PYTHONUTF8=1 MSYS_NO_PATHCONV=1 PYTHONPATH=C:/Users/anaim/ai-video-work/MuseTalk
until grep -q "P20 ALL DONE" $W/p20_master.log; do sleep 30; done
mkdir -p $W/p21; cd $W/MuseTalk
echo "P21 gen $(date +%H:%M) clock $(nvidia-smi --query-gpu=clocks.sm,temperature.gpu --format=csv,noheader)"
$PYM C:/Users/anaim/ai-research-for-video-/harness/product/tight_batch.py C:/Users/anaim/ai-video-work/ft/clips/en_driver.mp4 C:/Users/anaim/ai-video-work/p14_items.tsv C:/Users/anaim/ai-video-work/p21 --margins 7 --regions j w < /dev/null > $W/p21/gen.log 2>&1
echo "P21 gen rc=$? $(date +%H:%M)"
for arm in official m7 j7 w7; do
  files=$(ls $W/p21/${arm}_*.mp4 | sed 's#/c/#C:/#')
  $PYS C:/Users/anaim/ai-research-for-video-/harness/eval/score_sync.py C:/Users/anaim/ai-video-work/syncnet_python C:/Users/anaim/ai-research-for-video-/results/round3/p21_sync_$arm.csv $files < /dev/null > $W/p21/sync_$arm.log 2>&1
  echo "P21 sync $arm rc=$? $(date +%H:%M)"
done
echo "P21 ALL DONE"

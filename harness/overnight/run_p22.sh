#!/bin/bash
# P22 jaw warp controls (docs/research/27-p22-jaw-warp-controls.md). Waits for P21.
W=/c/Users/anaim/ai-video-work
PYM=C:/Users/anaim/anaconda3/envs/musetalk/python.exe; PYS=C:/Users/anaim/anaconda3/envs/syncnet/python.exe
export PATH="/c/Users/anaim/anaconda3/envs/musetalk/Library/bin:$PATH" PYTHONUTF8=1 MSYS_NO_PATHCONV=1 PYTHONPATH=C:/Users/anaim/ai-video-work/MuseTalk
until grep -q "P21 ALL DONE" $W/p21_master.log; do sleep 30; done
mkdir -p $W/p22; cd $W/MuseTalk
echo "P22 gen $(date +%H:%M) clock $(nvidia-smi --query-gpu=clocks.sm,temperature.gpu --format=csv,noheader)"
$PYM C:/Users/anaim/ai-research-for-video-/harness/product/tight_batch.py C:/Users/anaim/ai-video-work/ft/clips/en_driver.mp4 C:/Users/anaim/ai-video-work/p14_items.tsv C:/Users/anaim/ai-video-work/p22 --margins 7 --regions w x e < /dev/null > $W/p22/gen.log 2>&1
echo "P22 gen rc=$? $(date +%H:%M)"
for arm in official m7 w7 x7 e7; do
  files=$(ls $W/p22/${arm}_*.mp4 | sed 's#/c/#C:/#')
  $PYS C:/Users/anaim/ai-research-for-video-/harness/eval/score_sync.py C:/Users/anaim/ai-video-work/syncnet_python C:/Users/anaim/ai-research-for-video-/results/round3/p22_sync_$arm.csv $files < /dev/null > $W/p22/sync_$arm.log 2>&1
  echo "P22 sync $arm rc=$? $(date +%H:%M)"
done
echo "P22 ALL DONE"

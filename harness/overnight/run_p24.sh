#!/bin/bash
# P24: jaw warp v2 (docs/research/30-p24-warp-v2.md). Waits for P23.
W=/c/Users/anaim/ai-video-work
PYM=C:/Users/anaim/anaconda3/envs/musetalk/python.exe; PYS=C:/Users/anaim/anaconda3/envs/syncnet/python.exe
export PATH="/c/Users/anaim/anaconda3/envs/musetalk/Library/bin:$PATH" PYTHONUTF8=1 MSYS_NO_PATHCONV=1 PYTHONPATH=C:/Users/anaim/ai-video-work/MuseTalk
until grep -q "P23 ALL DONE" $W/p23_master.log; do sleep 30; done
mkdir -p $W/p24; cd $W/MuseTalk
echo "P24 gen $(date +%H:%M)"
$PYM C:/Users/anaim/ai-research-for-video-/harness/product/tight_batch_v2.py C:/Users/anaim/ai-video-work/ft/clips/en_driver.mp4 C:/Users/anaim/ai-video-work/p14_items.tsv C:/Users/anaim/ai-video-work/p24 --margins 7 --regions w u s < /dev/null > $W/p24/gen.log 2>&1
echo "P24 gen rc=$? $(date +%H:%M)"
for arm in official m7 w7 u7 s7; do
  files=$(ls $W/p24/${arm}_*.mp4 | sed 's#/c/#C:/#')
  $PYS C:/Users/anaim/ai-research-for-video-/harness/eval/score_sync.py C:/Users/anaim/ai-video-work/syncnet_python C:/Users/anaim/ai-research-for-video-/results/round3/p24_sync_$arm.csv $files < /dev/null > $W/p24/sync_$arm.log 2>&1
  echo "P24 sync $arm rc=$? $(date +%H:%M)"
done
echo "P24 ALL DONE"

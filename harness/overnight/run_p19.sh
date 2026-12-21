#!/bin/bash
# P19 jaw vs cheek (docs/research/24-p19-jaw-vs-cheek.md). Waits for P17.
W=/c/Users/anaim/ai-video-work
PYM=C:/Users/anaim/anaconda3/envs/musetalk/python.exe; PYS=C:/Users/anaim/anaconda3/envs/syncnet/python.exe
export PATH="/c/Users/anaim/anaconda3/envs/musetalk/Library/bin:$PATH" PYTHONUTF8=1 MSYS_NO_PATHCONV=1 PYTHONPATH=C:/Users/anaim/ai-video-work/MuseTalk
until grep -q "P17 ALL DONE" $W/p17_master.log; do sleep 30; done
mkdir -p $W/p19; cd $W/MuseTalk
echo "P19 gen $(date +%H:%M) clock $(nvidia-smi --query-gpu=clocks.sm,temperature.gpu --format=csv,noheader)"
$PYM C:/Users/anaim/ai-research-for-video-/harness/product/tight_batch.py C:/Users/anaim/ai-video-work/ft/clips/en_driver.mp4 C:/Users/anaim/ai-video-work/p14_items.tsv C:/Users/anaim/ai-video-work/p19 --margins 7 --regions j c < /dev/null > $W/p19/gen.log 2>&1
echo "P19 gen rc=$? $(date +%H:%M)"
for arm in official m7 j7 c7; do
  files=$(ls $W/p19/${arm}_*.mp4 | sed 's#/c/#C:/#')
  $PYS C:/Users/anaim/ai-research-for-video-/harness/eval/score_sync.py C:/Users/anaim/ai-video-work/syncnet_python C:/Users/anaim/ai-research-for-video-/results/round3/p19_sync_$arm.csv $files < /dev/null > $W/p19/sync_$arm.log 2>&1
  echo "P19 sync $arm rc=$? $(date +%H:%M)"
done
echo "P19 ALL DONE"

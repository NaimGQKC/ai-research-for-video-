#!/bin/bash
# P13: mask-margin sweep (docs/research/18-p13-mask-margin-sweep.md). 36 sentences x 2 faces x 5 pastes (official, m7, m14, m24), 3 s clips.
W=/c/Users/anaim/ai-video-work; R=/c/Users/anaim/ai-research-for-video-
PYM=C:/Users/anaim/anaconda3/envs/musetalk/python.exe; PYS=C:/Users/anaim/anaconda3/envs/syncnet/python.exe
export PATH="/c/Users/anaim/anaconda3/envs/musetalk/Library/bin:$PATH" PYTHONUTF8=1 MSYS_NO_PATHCONV=1 PYTHONPATH=C:/Users/anaim/ai-video-work/MuseTalk
cd $W/MuseTalk
for face in stock:C:/Users/anaim/ai-video-work/v10_stock.mp4 driver:C:/Users/anaim/ai-video-work/ft/clips/en_driver.mp4; do
  name=${face%%:*}; vid=${face#*:}
  echo "P13 gen $name $(date +%H:%M) clock $(nvidia-smi --query-gpu=clocks.sm,temperature.gpu --format=csv,noheader)"
  $PYM C:/Users/anaim/ai-research-for-video-/harness/product/tight_batch.py $vid C:/Users/anaim/ai-video-work/p13_items.tsv C:/Users/anaim/ai-video-work/p13/$name --margins 7 14 24 < /dev/null > $W/p13/gen_$name.log 2>&1
  echo "P13 gen $name rc=$? $(date +%H:%M)"
done
for name in stock driver; do
  for arm in official m7 m14 m24; do
    files=$(ls $W/p13/$name/${arm}_*.mp4 | sed 's#/c/#C:/#')
    $PYS C:/Users/anaim/ai-research-for-video-/harness/eval/score_sync.py C:/Users/anaim/ai-video-work/syncnet_python C:/Users/anaim/ai-research-for-video-/results/round3/p13_sync_${name}_$arm.csv $files < /dev/null > $W/p13/sync_${name}_$arm.log 2>&1
    echo "P13 sync $name $arm rc=$? $(date +%H:%M)"
  done
done
echo "P13 ALL DONE"

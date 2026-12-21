#!/bin/bash
# P16: does the sync gap between tight and official paste depend on the source jaw motion? docs/research/21-p16-source-jaw-motion.md. Waits for P13.
W=/c/Users/anaim/ai-video-work; R=/c/Users/anaim/ai-research-for-video-
PYM=C:/Users/anaim/anaconda3/envs/musetalk/python.exe; PYS=C:/Users/anaim/anaconda3/envs/syncnet/python.exe
export PATH="/c/Users/anaim/anaconda3/envs/musetalk/Library/bin:$PATH" PYTHONUTF8=1 MSYS_NO_PATHCONV=1 PYTHONPATH=C:/Users/anaim/ai-video-work/MuseTalk
until grep -q "P13 ALL DONE" $W/p13_master.log; do sleep 30; done
mkdir -p $W/p16; cd $W/MuseTalk
VID=C:/Users/anaim/ai-video-work/ft/clips/en_driver.mp4; FR=$(cat $W/p16_freeze.txt)
for win in w172:--start:172 w86:--start:86 w258:--start:258 w0:--start:0 frozen:--freeze:$FR; do
  IFS=: read name flag val <<< "$win"
  echo "P16 gen $name $(date +%H:%M) clock $(nvidia-smi --query-gpu=clocks.sm,temperature.gpu --format=csv,noheader)"
  $PYM C:/Users/anaim/ai-research-for-video-/harness/product/tight_batch.py $VID C:/Users/anaim/ai-video-work/p16_items.tsv C:/Users/anaim/ai-video-work/p16/$name --margins 7 24 $flag $val < /dev/null > $W/p16/gen_$name.log 2>&1
  echo "P16 gen $name rc=$? $(date +%H:%M)"
done
for name in w172 w86 w258 w0 frozen; do
  for arm in official m7 m24; do
    files=$(ls $W/p16/$name/${arm}_*.mp4 | sed 's#/c/#C:/#')
    $PYS C:/Users/anaim/ai-research-for-video-/harness/eval/score_sync.py C:/Users/anaim/ai-video-work/syncnet_python C:/Users/anaim/ai-research-for-video-/results/round3/p16_sync_${name}_$arm.csv $files < /dev/null > $W/p16/sync_${name}_$arm.log 2>&1
    echo "P16 sync $name $arm rc=$? $(date +%H:%M)"
  done
done
echo "P16 ALL DONE"

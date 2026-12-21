#!/bin/bash
# P14 audio advance (0/40/80 ms) and P15 mode-vs-sample latents. Waits for P13 to finish first. See docs/research/19-p14-audio-advance.md and 20-p15-latent-mode.md
W=/c/Users/anaim/ai-video-work; R=/c/Users/anaim/ai-research-for-video-
PYM=C:/Users/anaim/anaconda3/envs/musetalk/python.exe; PYS=C:/Users/anaim/anaconda3/envs/syncnet/python.exe
export PATH="/c/Users/anaim/anaconda3/envs/musetalk/Library/bin:$PATH" PYTHONUTF8=1 MSYS_NO_PATHCONV=1 PYTHONPATH=C:/Users/anaim/ai-video-work/MuseTalk
until grep -q "P20 ALL DONE" $W/p20_master.log; do sleep 30; done
mkdir -p $W/p14
cd $W/MuseTalk
for face in driver:C:/Users/anaim/ai-video-work/ft/clips/en_driver.mp4; do   # one presenter only (audit: stock = first 10 s of driver)
  name=${face%%:*}; vid=${face#*:}
  echo "P14 gen $name sample $(date +%H:%M) clock $(nvidia-smi --query-gpu=clocks.sm,temperature.gpu --format=csv,noheader)"
  $PYM C:/Users/anaim/ai-research-for-video-/harness/product/tight_shift.py $vid C:/Users/anaim/ai-video-work/p14_items.tsv C:/Users/anaim/ai-video-work/p14/$name --latent sample --advance 0 40 80 < /dev/null > $W/p14/gen_${name}_sample.log 2>&1
  echo "P14 gen $name sample rc=$? $(date +%H:%M)"
  $PYM C:/Users/anaim/ai-research-for-video-/harness/product/tight_shift.py $vid C:/Users/anaim/ai-video-work/p14_items.tsv C:/Users/anaim/ai-video-work/p14/$name --latent mode --advance 0 < /dev/null > $W/p14/gen_${name}_mode.log 2>&1
  echo "P14 gen $name mode rc=$? $(date +%H:%M)"
done
for name in driver; do
  for arm in sample_adv0 sample_adv40 sample_adv80 mode_adv0; do
    files=$(ls $W/p14/$name/${arm}_*.mp4 | sed 's#/c/#C:/#')
    $PYS C:/Users/anaim/ai-research-for-video-/harness/eval/score_sync.py C:/Users/anaim/ai-video-work/syncnet_python C:/Users/anaim/ai-research-for-video-/results/round3/p14_sync_${name}_$arm.csv $files < /dev/null > $W/p14/sync_${name}_$arm.log 2>&1
    echo "P14 sync $name $arm rc=$? $(date +%H:%M)"
  done
done
echo "P14 ALL DONE"

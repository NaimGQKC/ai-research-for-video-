#!/bin/bash
# P17: matched-audio control (docs/research/22-p17-matched-audio.md). Waits for P16.
W=/c/Users/anaim/ai-video-work
PYM=C:/Users/anaim/anaconda3/envs/musetalk/python.exe; PYS=C:/Users/anaim/anaconda3/envs/syncnet/python.exe
export PATH="/c/Users/anaim/anaconda3/envs/musetalk/Library/bin:$PATH" PYTHONUTF8=1 MSYS_NO_PATHCONV=1 PYTHONPATH=C:/Users/anaim/ai-video-work/MuseTalk
until grep -q "P16 ALL DONE" $W/p16_master.log; do sleep 30; done
cd $W/MuseTalk
for clip in en_driver en_real es_driver es_real; do
  echo "P17 gen $clip $(date +%H:%M) clock $(nvidia-smi --query-gpu=clocks.sm,temperature.gpu --format=csv,noheader)"
  mkdir -p $W/p17/$clip
  $PYM C:/Users/anaim/ai-research-for-video-/harness/product/tight_batch.py C:/Users/anaim/ai-video-work/ft/clips/$clip.mp4 C:/Users/anaim/ai-video-work/p17_items_$clip.tsv C:/Users/anaim/ai-video-work/p17/$clip --margins 7 24 < /dev/null > $W/p17/gen_$clip.log 2>&1
  echo "P17 gen $clip rc=$? $(date +%H:%M)"
done
for arm in official m7 m24 src; do
  if [ $arm = src ]; then files=$(ls $W/p17/src_*.mp4 | sed 's#/c/#C:/#'); else files=$(ls $W/p17/*/${arm}_*.mp4 | sed 's#/c/#C:/#'); fi
  $PYS C:/Users/anaim/ai-research-for-video-/harness/eval/score_sync.py C:/Users/anaim/ai-video-work/syncnet_python C:/Users/anaim/ai-research-for-video-/results/round3/p17_sync_$arm.csv $files < /dev/null > $W/p17/sync_$arm.log 2>&1
  echo "P17 sync $arm rc=$? $(date +%H:%M)"
done
echo "P17 ALL DONE"

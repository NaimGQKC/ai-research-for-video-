#!/bin/bash
# P20: own voice on mismatched footage (docs/research/25-p20-own-voice-mismatch.md). Waits for P19.
W=/c/Users/anaim/ai-video-work
PYM=C:/Users/anaim/anaconda3/envs/musetalk/python.exe; PYS=C:/Users/anaim/anaconda3/envs/syncnet/python.exe
export PATH="/c/Users/anaim/anaconda3/envs/musetalk/Library/bin:$PATH" PYTHONUTF8=1 MSYS_NO_PATHCONV=1 PYTHONPATH=C:/Users/anaim/ai-video-work/MuseTalk
until grep -q "P19 ALL DONE" $W/p19_master.log; do sleep 30; done
cd $W/MuseTalk
for clip in en_driver en_real es_driver es_real; do
  echo "P20 gen $clip $(date +%H:%M) clock $(nvidia-smi --query-gpu=clocks.sm,temperature.gpu --format=csv,noheader)"
  mkdir -p $W/p20/$clip
  $PYM C:/Users/anaim/ai-research-for-video-/harness/product/tight_batch.py C:/Users/anaim/ai-video-work/ft/clips/$clip.mp4 C:/Users/anaim/ai-video-work/p20_items_$clip.tsv C:/Users/anaim/ai-video-work/p20/$clip --margins 7 24 < /dev/null > $W/p20/gen_$clip.log 2>&1
  echo "P20 gen $clip rc=$? $(date +%H:%M)"
done
for arm in official m7 m24; do
  files=$(ls $W/p20/*/${arm}_*.mp4 | sed 's#/c/#C:/#')
  $PYS C:/Users/anaim/ai-research-for-video-/harness/eval/score_sync.py C:/Users/anaim/ai-video-work/syncnet_python C:/Users/anaim/ai-research-for-video-/results/round3/p20_sync_$arm.csv $files < /dev/null > $W/p20/sync_$arm.log 2>&1
  echo "P20 sync $arm rc=$? $(date +%H:%M)"
done
echo "P20 ALL DONE"

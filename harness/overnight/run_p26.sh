#!/bin/bash
# P26: microphone protection (docs/research/32-p26-mic-protection.md). Waits for P25.
W=/c/Users/anaim/ai-video-work
PYM=C:/Users/anaim/anaconda3/envs/musetalk/python.exe; PYS=C:/Users/anaim/anaconda3/envs/syncnet/python.exe
export PATH="/c/Users/anaim/anaconda3/envs/musetalk/Library/bin:$PATH" PYTHONUTF8=1 MSYS_NO_PATHCONV=1 PYTHONPATH=C:/Users/anaim/ai-video-work/MuseTalk
until grep -q "P25 ALL DONE" $W/p25_master.log; do sleep 30; done
cd $W/MuseTalk
for face in es_marta es_jordi es_jesus es_gema; do
  mkdir -p $W/p26/$face
  echo "P26 gen $face $(date +%H:%M)"
  $PYM C:/Users/anaim/ai-research-for-video-/harness/product/tight_batch_v3.py C:/Users/anaim/ai-video-work/faces_proc/$face.mp4 C:/Users/anaim/ai-video-work/p23/items_mismatch_$face.tsv C:/Users/anaim/ai-video-work/p26/$face --margins 7 --regions u p < /dev/null > $W/p26/gen_$face.log 2>&1
  echo "P26 gen $face rc=$? $(date +%H:%M)"
done
for arm in official m7 u7 p7; do
  files=$(ls $W/p26/*/${arm}_*.mp4 | sed 's#/c/#C:/#')
  $PYS C:/Users/anaim/ai-research-for-video-/harness/eval/score_sync.py C:/Users/anaim/ai-video-work/syncnet_python C:/Users/anaim/ai-research-for-video-/results/round3/p26_sync_$arm.csv $files < /dev/null > $W/p26/sync_$arm.log 2>&1
  echo "P26 sync $arm rc=$? $(date +%H:%M)"
done
echo "P26 ALL DONE"

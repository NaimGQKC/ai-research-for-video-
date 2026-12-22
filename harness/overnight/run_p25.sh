#!/bin/bash
# P25: warp variants on the 8 new faces (docs/research/31-p25-warp-v2-eight-faces.md). Waits for P18.
W=/c/Users/anaim/ai-video-work
PYM=C:/Users/anaim/anaconda3/envs/musetalk/python.exe; PYS=C:/Users/anaim/anaconda3/envs/syncnet/python.exe
export PATH="/c/Users/anaim/anaconda3/envs/musetalk/Library/bin:$PATH" PYTHONUTF8=1 MSYS_NO_PATHCONV=1 PYTHONPATH=C:/Users/anaim/ai-video-work/MuseTalk
until grep -q "P18 ALL DONE" $W/p18_master.log; do sleep 30; done
cd $W/MuseTalk
for face in es_marta es_jordi es_jesus es_gema en_kendra en_sudha en_william en_omar; do
  mkdir -p $W/p25/$face
  echo "P25 gen $face $(date +%H:%M)"
  $PYM C:/Users/anaim/ai-research-for-video-/harness/product/tight_batch_v2.py C:/Users/anaim/ai-video-work/faces_proc/$face.mp4 C:/Users/anaim/ai-video-work/p23/items_mismatch_$face.tsv C:/Users/anaim/ai-video-work/p25/$face --margins 7 --regions w u s < /dev/null > $W/p25/gen_$face.log 2>&1
  echo "P25 gen $face rc=$? $(date +%H:%M)"
done
for arm in official m7 w7 u7 s7; do
  files=$(ls $W/p25/*/${arm}_*.mp4 | sed 's#/c/#C:/#')
  $PYS C:/Users/anaim/ai-research-for-video-/harness/eval/score_sync.py C:/Users/anaim/ai-video-work/syncnet_python C:/Users/anaim/ai-research-for-video-/results/round3/p25_sync_$arm.csv $files < /dev/null > $W/p25/sync_$arm.log 2>&1
  echo "P25 sync $arm rc=$? $(date +%H:%M)"
done
echo "P25 ALL DONE"

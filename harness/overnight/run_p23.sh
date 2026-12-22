#!/bin/bash
# P23: repeat the paste findings on 8 new faces (docs/research/29-p23-eight-faces.md)
W=/c/Users/anaim/ai-video-work
PYM=C:/Users/anaim/anaconda3/envs/musetalk/python.exe; PYS=C:/Users/anaim/anaconda3/envs/syncnet/python.exe
export PATH="/c/Users/anaim/anaconda3/envs/musetalk/Library/bin:$PATH" PYTHONUTF8=1 MSYS_NO_PATHCONV=1 PYTHONPATH=C:/Users/anaim/ai-video-work/MuseTalk
FACES="es_marta es_jordi es_jesus es_gema en_kendra en_sudha en_william en_omar"
until grep -q "P22 ALL DONE" $W/p22_master.log; do sleep 30; done
cd $W/MuseTalk
for face in $FACES; do
  for cond in matched mismatch; do
    if [ $cond = matched ]; then R="j w"; else R="j w x"; fi
    mkdir -p $W/p23/$cond/$face
    echo "P23 gen $face $cond $(date +%H:%M) clock $(nvidia-smi --query-gpu=clocks.sm,temperature.gpu --format=csv,noheader)"
    $PYM C:/Users/anaim/ai-research-for-video-/harness/product/tight_batch.py C:/Users/anaim/ai-video-work/faces_proc/$face.mp4 C:/Users/anaim/ai-video-work/p23/items_${cond}_$face.tsv C:/Users/anaim/ai-video-work/p23/$cond/$face --margins 7 --regions $R < /dev/null > $W/p23/gen_${cond}_$face.log 2>&1
    echo "P23 gen $face $cond rc=$? $(date +%H:%M)"
  done
done
for cond in matched mismatch; do
  if [ $cond = matched ]; then ARMS="official m7 j7 w7"; else ARMS="official m7 j7 w7 x7"; fi
  for arm in $ARMS; do
    files=$(ls $W/p23/$cond/*/${arm}_*.mp4 | sed 's#/c/#C:/#')
    $PYS C:/Users/anaim/ai-research-for-video-/harness/eval/score_sync.py C:/Users/anaim/ai-video-work/syncnet_python C:/Users/anaim/ai-research-for-video-/results/round3/p23_sync_${cond}_$arm.csv $files < /dev/null > $W/p23/sync_${cond}_$arm.log 2>&1
    echo "P23 sync $cond $arm rc=$? $(date +%H:%M)"
  done
done
echo "P23 ALL DONE"

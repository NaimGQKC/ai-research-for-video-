#!/bin/bash
# E4 (lip-sync judge in training), run after the master chain; fixes the import path the first attempt missed.
W=/c/Users/anaim/ai-video-work
R=/c/Users/anaim/ai-research-for-video-
H=$R/harness
PYM=/c/Users/anaim/anaconda3/envs/musetalk/python.exe
export PATH="/c/Users/anaim/anaconda3/envs/musetalk/Library/bin:$PATH"
export PYTHONPATH=C:/Users/anaim/ai-video-work/MuseTalk
WC=C:/Users/anaim/ai-video-work
PYMC=C:/Users/anaim/anaconda3/envs/musetalk/python.exe
HC=C:/Users/anaim/ai-research-for-video-/harness
G="$PYM $H/overnight/guard.py --"
until grep -q "MARK ALL DONE" $W/ft/master.log; do sleep 30; done
cd $W/MuseTalk
BATCH=4
rm -rf $W/ft/fit_e4
$G $PYM $H/finetune/train.py $W/ft/data2/data.npz $W/ft/fit_e4 --steps 12 --batch 4 --stride 3 --sync 0.05 --wav $W/ft/data2/full16k.wav < /dev/null > $W/ft/fit_e4.log 2>&1
rc=$?
if [ $rc -ne 0 ]; then
  echo "E4 fit batch4 failed rc=$rc, trying batch 2"
  BATCH=2; rm -rf $W/ft/fit_e4
  $G $PYM $H/finetune/train.py $W/ft/data2/data.npz $W/ft/fit_e4 --steps 12 --batch 2 --stride 3 --sync 0.05 --wav $W/ft/data2/full16k.wav < /dev/null > $W/ft/fit_e4b.log 2>&1
  rc=$?
fi
rm -rf $W/ft/fit_e4
echo "E4 fit rc=$rc batch=$BATCH"
if [ $rc -eq 0 ]; then
  $G $PYM $H/finetune/train.py $W/ft/data2/data.npz $W/ft/run3 --steps 4000 --batch $BATCH --stride 3 --sync 0.05 --wav $W/ft/data2/full16k.wav < /dev/null > $W/ft/train3.log 2>&1
  echo "E4 train rc=$?"
  MSYS_NO_PATHCONV=1 $PYM $HC/overnight/guard.py -- $PYMC $HC/eval/dubtest.py $WC/ft/clips $WC/ft/dub e4=$WC/ft/run3/unet_step4000.pth,$WC/ft/data2/multipliers.json < /dev/null > $W/ft/dub_e4.log 2>&1
  echo "E4 dub rc=$?"
  $G $PYM $H/finetune/evaluate.py $W/ft/data2/data.npz $W/ft/eval_e4.csv e4=$W/ft/run3/unet_step4000.pth < /dev/null > $W/ft/eval_e4.log 2>&1
fi
echo "E4 ALL DONE"

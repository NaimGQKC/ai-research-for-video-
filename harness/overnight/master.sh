#!/bin/bash
# Everything after stage A, in order. Each stage writes a marker line to master.log.
W=/c/Users/anaim/ai-video-work
R=/c/Users/anaim/ai-research-for-video-
H=$R/harness
PYM=/c/Users/anaim/anaconda3/envs/musetalk/python.exe
export PATH="/c/Users/anaim/anaconda3/envs/musetalk/Library/bin:$PATH"
G="$PYM $H/overnight/guard.py --"
PYMC=C:/Users/anaim/anaconda3/envs/musetalk/python.exe
HC=C:/Users/anaim/ai-research-for-video-/harness
WC=C:/Users/anaim/ai-video-work   # Windows-style path: needed inside NAME=weights,multipliers arguments
M=$WC/ft/data2/multipliers.json
# wait for stage A to finish
true
echo "MARK restart 3"
# B: physio sentences through untouched MuseTalk, closure scores
bash $H/overnight/stage_b.sh > $W/ft/stage_b.log 2>&1
echo "MARK B done"
# C: how much footage the audio-only mouth model needs
cd $W/MuseTalk
$G $PYM $H/finetune/audio_curve.py $W/ft/data2/data.npz $R/results/audio_curve.csv > $W/ft/audio_curve.log 2>&1
echo "MARK C done rc=$?"
# E4 fit test: judge plus training in 8 GB
cd $W/MuseTalk
BATCH=4
rm -rf $W/ft/fit_e4
$G $PYM $H/finetune/train.py $W/ft/data2/data.npz $W/ft/fit_e4 --steps 12 --batch 4 --stride 3 --sync 0.05 --wav $W/ft/data2/full16k.wav > $W/ft/fit_e4.log 2>&1
rc=$?
if [ $rc -ne 0 ]; then
  echo "MARK E4 fit batch4 failed rc=$rc, trying batch 2"
  BATCH=2; rm -rf $W/ft/fit_e4
  $G $PYM $H/finetune/train.py $W/ft/data2/data.npz $W/ft/fit_e4 --steps 12 --batch 2 --stride 3 --sync 0.05 --wav $W/ft/data2/full16k.wav > $W/ft/fit_e4b.log 2>&1
  rc=$?
fi
rm -rf $W/ft/fit_e4
echo "MARK E4 fit rc=$rc batch=$BATCH"
if [ $rc -eq 0 ]; then
  $G $PYM $H/finetune/train.py $W/ft/data2/data.npz $W/ft/run3 --steps 4000 --batch $BATCH --stride 3 --sync 0.05 --wav $W/ft/data2/full16k.wav > $W/ft/train3.log 2>&1
  echo "MARK E4 train rc=$?"
  MSYS_NO_PATHCONV=1 $PYM $HC/overnight/guard.py -- $PYMC $HC/eval/dubtest.py $WC/ft/clips $WC/ft/dub e4=$WC/ft/run3/unet_step4000.pth,$M > $W/ft/dub_e4.log 2>&1
  echo "MARK E4 dub rc=$?"
fi
# E5: mouth-first order
$G $PYM $H/finetune/train.py $W/ft/data2/data.npz $W/ft/run4 --steps 4000 --stride 3 --mouth_first 2000 > $W/ft/train4.log 2>&1
echo "MARK E5 train rc=$?"
MSYS_NO_PATHCONV=1 $PYM $HC/overnight/guard.py -- $PYMC $HC/eval/dubtest.py $WC/ft/clips $WC/ft/dub e5=$WC/ft/run4/unet_step4000.pth,$M > $W/ft/dub_e5.log 2>&1
echo "MARK E5 dub rc=$?"
MODELS="base=models/musetalkV15/unet.pth"
[ -f $W/ft/run3/unet_step4000.pth ] && MODELS="$MODELS e4=$W/ft/run3/unet_step4000.pth"
[ -f $W/ft/run4/unet_step4000.pth ] && MODELS="$MODELS e5=$W/ft/run4/unet_step4000.pth"
$G $PYM $H/finetune/evaluate.py $W/ft/data2/data.npz $W/ft/eval_run3_4.csv $MODELS > $W/ft/eval_run3_4.log 2>&1
echo "MARK ALL DONE"

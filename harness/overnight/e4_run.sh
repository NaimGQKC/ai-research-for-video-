#!/bin/bash
# E4 for real: batch 2 (batch 4 spills past 8 GB into system memory and runs 14x slower), 6000 steps = about the same samples as E3.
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
cd $W/MuseTalk
$G $PYM $H/finetune/train.py $W/ft/data2/data.npz $W/ft/run3 --steps 6000 --batch 2 --stride 3 --sync 0.05 --wav $W/ft/data2/full16k.wav < /dev/null > $W/ft/train3.log 2>&1
echo "E4 train rc=$?"
MSYS_NO_PATHCONV=1 $PYM $HC/overnight/guard.py -- $PYMC $HC/eval/dubtest.py $WC/ft/clips $WC/ft/dub e4=$WC/ft/run3/unet_step6000.pth,$WC/ft/data2/multipliers.json < /dev/null > $W/ft/dub_e4.log 2>&1
echo "E4 dub rc=$?"
$G $PYM $H/finetune/evaluate.py $W/ft/data2/data.npz $W/ft/eval_e4.csv e4=$W/ft/run3/unet_step6000.pth < /dev/null > $W/ft/eval_e4.log 2>&1
echo "E4 eval rc=$?"
echo "E4 ALL DONE"

#!/bin/bash
# Stage A: finish the experiment 3 tests (dubbing test for two models, then the paired test on data2)
W=/c/Users/anaim/ai-video-work
H=/c/Users/anaim/ai-research-for-video-/harness
PY=/c/Users/anaim/anaconda3/envs/musetalk/python.exe
export PATH="/c/Users/anaim/anaconda3/envs/musetalk/Library/bin:$PATH"
cd $W/MuseTalk
M=$W/ft/data2/multipliers.json
$PY $H/overnight/guard.py -- $PY $H/eval/dubtest.py $W/ft/clips $W/ft/dub \
  basechinfree=models/musetalkV15/unet.pth,$M chinfree=$W/ft/run2/unet_step4000.pth,$M
echo "STAGE_A_DUB_DONE rc=$?"
$PY $H/overnight/guard.py -- $PY $H/finetune/evaluate.py $W/ft/data2/data.npz $W/ft/eval_run2.csv \
  base=models/musetalkV15/unet.pth s2000=$W/ft/run2/unet_step2000.pth s4000=$W/ft/run2/unet_step4000.pth
echo "STAGE_A_EVAL_DONE rc=$?"

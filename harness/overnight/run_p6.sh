#!/bin/bash
# P6: sequence-aware real-mouth retrieval (runs concurrently with P1 generation; both under the heat guard)
W=C:/Users/anaim/ai-video-work
R=C:/Users/anaim/ai-research-for-video-
PYM=C:/Users/anaim/anaconda3/envs/musetalk/python.exe
export PATH="/c/Users/anaim/anaconda3/envs/musetalk/Library/bin:$PATH"
export PYTHONUTF8=1 MSYS_NO_PATHCONV=1 PYTHONPATH=C:/Users/anaim/ai-video-work/MuseTalk
mkdir -p /c/Users/anaim/ai-video-work/ft/p6
cd /c/Users/anaim/ai-video-work/MuseTalk
$PYM $R/harness/overnight/guard.py -- $PYM $R/harness/finetune/seq_transfer.py $W/ft/data2/data.npz $W/ft/p6/p6 $W/ft/data2/full16k.wav < /dev/null > /c/Users/anaim/ai-video-work/ft/p6/run.log 2>&1
echo "P6 rc=$?"

#!/bin/bash
export PATH="/c/Users/anaim/anaconda3/envs/musetalk/Library/bin:$PATH" PYTHONUTF8=1 MSYS_NO_PATHCONV=1 PYTHONPATH=C:/Users/anaim/ai-video-work/MuseTalk
cd /c/Users/anaim/ai-video-work/MuseTalk
OUT=${1:-C:/Users/anaim/ai-video-work/ft/p7c}
C:/Users/anaim/anaconda3/envs/musetalk/python.exe C:/Users/anaim/ai-research-for-video-/harness/finetune/replace3_eval.py C:/Users/anaim/ai-video-work/ft/data2/data.npz C:/Users/anaim/ai-video-work/ft/p6/p6 $OUT C:/Users/anaim/ai-video-work/ft/data2/full16k.wav < /dev/null
echo "P7B rc=$?"

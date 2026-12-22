#!/bin/bash
# Stage profile, after P26
W=/c/Users/anaim/ai-video-work
export PATH="/c/Users/anaim/anaconda3/envs/musetalk/Library/bin:$PATH" PYTHONUTF8=1 MSYS_NO_PATHCONV=1 PYTHONPATH=C:/Users/anaim/ai-video-work/MuseTalk
until grep -q "P26 ALL DONE" $W/p26_master.log; do sleep 30; done
sleep 30; cd $W/MuseTalk
C:/Users/anaim/anaconda3/envs/musetalk/python.exe C:/Users/anaim/ai-research-for-video-/harness/eval/profile_stages.py < /dev/null > $W/profile_stages.log 2>&1
echo "P27 rc=$? $(date +%H:%M)"
echo "P27 ALL DONE"

#!/bin/bash
# one GPU job at a time: P7c (long window) first, then P2 step 1
bash /c/Users/anaim/ai-research-for-video-/harness/overnight/run_p7c.sh > /c/Users/anaim/ai-video-work/ft/p7c_run.log 2>&1
bash /c/Users/anaim/ai-research-for-video-/harness/overnight/run_p2.sh > /c/Users/anaim/ai-video-work/ft/run_p2.log 2>&1

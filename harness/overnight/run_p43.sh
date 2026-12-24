# P43 (doc 51, amendment 1): 12 clips and the owner's first part with seed 2024.  Starts again after a graphics driver reset, at most 4 times; finished clips are kept.
. C:/Users/anaim/ai-video-work/env.sh; mkdir -p $W/p43
for t in 1 2 3 4; do echo "TRY $t $(date +%H:%M)"; cd $R; bash $R/harness/overnight/run_p31_look.sh p43 > $W/p43/try_$t.txt 2>&1; cp $W/p31/p43.log $W/p43/try_$t.log; n=$(ls $W/runs/p43_s2_*/raw.npz $W/runs/me_me45a_s2/raw.npz 2>/dev/null | wc -l); echo "$(grep rc= $W/p43/try_$t.txt) done $n of 13 $(date +%H:%M)"; [ $n -ge 13 ] && break; sleep 60; done

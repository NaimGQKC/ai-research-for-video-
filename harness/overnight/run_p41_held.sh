# P41 held-out (doc 48 with amendment 1): `shift` on the 28 windows.  The memory-code check passed (mean 0.0134 of 255, $W/p41/memcheck.txt).
# The graphics driver can reset and kill the run (event 153); finished clips are kept, so start again, at most 4 times, after a rest of a minute.
. C:/Users/anaim/ai-video-work/env.sh; grep -q OK $W/p41/memcheck.txt || exit 1
for t in 1 2 3 4; do echo "TRY $t $(date +%H:%M)"; cd $R; bash $R/harness/overnight/run_p31_look.sh p41h > $W/p41/held_$t.txt 2>&1; cp $W/p31/p41h.log $W/p41/held_$t.log; n=$(ls $W/runs/p41_shift_n38_*/raw.npz | wc -l); echo "$(grep rc= $W/p41/held_$t.txt) done $n of 28 $(date +%H:%M)"; [ $n -ge 28 ] && break; sleep 60; done

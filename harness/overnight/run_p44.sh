# P44 (doc 52).  run_p44.sh LIST NAMES_PREFIX TOTAL   makes $W/p31/LIST.json; starts again after a graphics driver reset, at most 4 times; finished clips are kept
. C:/Users/anaim/ai-video-work/env.sh; mkdir -p $W/p44
for t in 1 2 3 4; do echo "TRY $t $(date +%H:%M)"; cd $R; bash $R/harness/overnight/run_p31_look.sh $1 > $W/p44/${1}_$t.txt 2>&1; cp $W/p31/$1.log $W/p44/${1}_$t.log; n=$(ls $W/runs/$2*/raw.npz 2>/dev/null | wc -l); echo "$(grep rc= $W/p44/${1}_$t.txt) done $n of $3 $(date +%H:%M)"; [ $n -ge $3 ] && break; sleep 60; done

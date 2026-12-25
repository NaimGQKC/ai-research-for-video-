# P54 time and memory (doc 59, amendment 1, points 6 and 7).  Starts when the 28 clips are scored, so the processor is free.  20 passes / package / package / 20 passes, each run with a thrown-away warm-up clip; then an 8 s clip under a memory limit.
. C:/Users/anaim/ai-video-work/env.sh; cd $R
until grep -q "skin colour" $W/p54h/extra.txt 2>/dev/null; do sleep 20; done; sleep 60
for t in 0 1 2 3; do S=""; case $t in 1|2) S=$W/small/unet_q8.pt;; esac; echo "BLOCK $t small='$S' $(date +%H:%M:%S)"; LS_SMALL=$S bash $R/harness/overnight/run_p44.sh p54t$t p54t_${t}_ 5; sleep 60; done
for c in 35:3.5 28:2.8; do echo "CAP ${c#*:} $(date +%H:%M:%S)"; LS_SMALL=$W/small/unet_q8.pt LS_CAP_GB=${c#*:} bash $R/harness/overnight/run_p31_look.sh p54m${c%%:*}; grep -ciE "out of memory|FAILED" $W/p31/p54m${c%%:*}.log; sleep 30; done; date

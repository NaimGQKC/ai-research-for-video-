# P41 held-out scores (CPU).  score_p41_held.sh ID...   lips, sync and detail for ls, far, shift into p41h/
. C:/Users/anaim/ai-video-work/env.sh; cd $R; S=$R/harness; O=$W/p41h; mkdir -p $O; export OMP_NUM_THREADS=1
echo $* | tr ' ' '\n' | P40_OUT=p41h P40_ARMS=ls=p38_ls,far=p40_far,shift=p41_shift xargs -P 3 -n 5 $P $S/product/seam/p40_render.py || echo RENDER FAILED
echo $* | tr ' ' '\n' | ARMS=source,ls,far,shift xargs -P 5 -I{} $PS $S/eval/p32_lips.py $O/vid $O/lips_{}.csv {} > $O/lips.log 2>&1 || echo LIPS FAILED, see lips.log
for a in far:p40_ shift:p41_; do echo $* | tr ' ' '\n' | RUNPRE=${a#*:} xargs -P 4 -I{} sh -c "$P $S/eval/p36_texture.py ${a%:*} {} > $O/tex_${a%:*}_{}.txt 2>&1" || echo TEXTURE FAILED; done
F=""; for i in $*; do for a in ls far shift; do F="$F $O/vid/${a}_$i.mp4"; done; done; SYNC_WORKERS=4 $PS $S/eval/score_sync.py $W/syncnet_python $O/sync.csv $F < /dev/null > $O/sync.log 2>&1 || echo SYNC FAILED, see sync.log; echo "SCORED $(date +%H:%M)"

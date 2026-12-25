# P44 scores (CPU).  score_p44.sh OUT "arm=runprefix arm=runprefix ..." ID...   (first arm = base; run prefixes without the last _)   texture ruler, lips, sync, stills into $W/OUT
. C:/Users/anaim/ai-video-work/env.sh; cd $R; S=$R/harness; o=$1; O=$W/$1; A=$2; shift 2; mkdir -p $O; export OMP_NUM_THREADS=1 PYTHONUTF8=1
N=$(for a in $A; do echo ${a%%=*}; done); C=$(echo $A | tr ' ' ','); D=$(for a in $A; do echo ${a}_; done)
$P $S/eval/p44_detail.py $D -- $* > $O/detail.txt 2>&1 < /dev/null &   # independent of the videos, so next to them
echo $* | tr ' ' '\n' | P40_OUT=$o P40_ARMS=$C xargs -P 3 -n 2 $P $S/product/seam/p40_render.py > $O/render.log 2>&1 || echo RENDER FAILED
echo $* | tr ' ' '\n' | ARMS=source,$(echo $N | tr ' ' ',') xargs -P 5 -I{} $PS $S/eval/p32_lips.py $O/vid $O/lips_{}.csv {} > $O/lips.log 2>&1 || echo LIPS FAILED &
F=""; for i in $*; do for a in $N; do F="$F $O/vid/${a}_$i.mp4"; done; done; SYNC_WORKERS=4 $PS $S/eval/score_sync.py $W/syncnet_python $O/sync.csv $F < /dev/null > $O/sync.log 2>&1 || echo SYNC FAILED
wait; tail -$(echo $N | wc -w) $O/detail.txt
$P - $O $N <<'P'
import csv, glob, sys, numpy as np
O, *N = sys.argv[1:]; L = [r for f in glob.glob(O + "/lips_*.csv") for r in csv.DictReader(open(f))]; S = {r["file"]: r for r in csv.DictReader(open(O + "/sync.csv"))}
for a in N:
    q = [r for r in L if r["arm"] == a]; print(f"{a:8s} clips {len(q)}", *[f"{k} {np.mean([float(r[k]) for r in q]):.3f}" for k in ("open_p90", "closed", "corr_source", "flicker")], f"lse_c {np.mean([float(S[a + '_' + r['id'] + '.mp4']['lse_c']) for r in q]):.2f}")
P
echo "SCORED $(date +%H:%M)"

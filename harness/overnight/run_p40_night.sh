# P40 (doc 47): check on the practice clips while the two new people are prepared, then far + ls on up to 30 held-out windows until 09:20, then the blind video and the scores
. C:/Users/anaim/ai-video-work/env.sh; S=$R/harness; mkdir -p $W/p40; cd $R
D=""; for i in en_kendra_1 en_william_3 enph05hb en_omar_2; do [ -s $W/runs/p39_far_$i/raw.npz ] && D="$D $i"; done; echo "practice clips:$D $(date +%H:%M)"
(IDS="$(echo $D)" bash $S/overnight/score_p39.sh far > $W/p40/gate.txt 2>&1) &
G=$!; (FACES="tw_raphael ig_valentine" JS="0 1 2 3 4" bash $S/overnight/run_p38_prep.sh); cd $R; wait $G; grep -v ^LOOK $W/p40/gate.txt
I=""; for j in 0 1 2 3 4; do for f in tw_raphael ig_valentine; do I="$I n38_${f}_$j"; done; done; $P $S/product/seam/p38_cfg.py $W/p31/p38b.json $I || echo "CFG FAILED, going on with the 20 ready windows"
$P $S/product/seam/p40_cfg.py $W/p31/p40.json || { echo P40 CFG FAILED; exit 1; }
if grep -q "^NOGO" $W/p40/gate.txt; then echo "NOGO: only the ls arm"; $P -c "import json;W='$W/p31/p40.json';c=[x for x in json.load(open(W)) if x['name'].startswith('p38_ls_')];json.dump(c,open(W,'w'));print(len(c))"; elif grep -q "^GO" $W/p40/gate.txt; then echo "GO"; else echo "SCORE FAILED: gate unknown, making both arms, look at it by hand"; fi
echo "START $(date +%H:%M)"; LS_STOP_AT=09:20 bash $S/overnight/run_p31_look.sh p40; echo "GENERATED $(date +%H:%M)"; cd $R
X=""; for i in $($P -c "import json;print(*[c['name'][7:] for c in json.load(open('$W/p31/p40.json')) if c['name'].startswith('p38_ls_')])" | tr -d '\r'); do [ -s $W/runs/p38_ls_$i/raw.npz ] && [ -s $W/runs/p40_far_$i/raw.npz ] && X="$X $i"; done; echo "complete pairs: $(echo $X | wc -w)"
[ -z "$X" ] && exit 0
$P $S/product/seam/pairs_blind.py $W/review/p40_far 4047 ls=p38_ls far=p40_far $X < /dev/null; echo "BLIND VIDEO $(date +%H:%M)"
echo $X | tr ' ' '\n' | xargs -P 3 -n 5 $P $S/product/seam/p40_render.py; export OMP_NUM_THREADS=1
echo $X | tr ' ' '\n' | ARMS=source,ls,far xargs -P 5 -I{} $PS $S/eval/p32_lips.py $W/p40/vid $W/p40/lips_{}.csv {} > /dev/null 2>&1
F=""; for i in $X; do F="$F $W/p40/vid/ls_$i.mp4 $W/p40/vid/far_$i.mp4"; done; SYNC_WORKERS=4 $PS $S/eval/score_sync.py $W/syncnet_python $W/p40/sync.csv $F < /dev/null > /dev/null 2>&1; echo "SCORED $(date +%H:%M)"

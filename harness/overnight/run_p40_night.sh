# P40 (doc 47): check on the practice clips while the two new people are prepared, then far + ls on 30 held-out windows, then scores and the blind video
. C:/Users/anaim/ai-video-work/env.sh; S=$R/harness; mkdir -p $W/p40; cd $R
D=""; for i in en_kendra_1 en_william_3 enph05hb en_omar_2; do [ -s $W/runs/p39_far_$i/raw.npz ] && D="$D $i"; done; echo "practice clips:$D $(date +%H:%M)"
(IDS="$(echo $D)" bash $S/overnight/score_p39.sh far > $W/p40/gate.txt 2>&1) &
G=$!; (FACES="tw_raphael ig_valentine" JS="0 1 2 3 4 5" bash $S/overnight/run_p38_prep.sh); cd $R; wait $G; grep -v ^LOOK $W/p40/gate.txt
I=""; for j in 0 1 2 3 4 5; do for f in tw_raphael ig_valentine; do I="$I n38_${f}_$j"; done; done; $P $S/product/seam/p38_cfg.py $W/p31/p38b.json $I || { echo CFG FAILED; exit 1; }
$P $S/product/seam/p40_cfg.py $W/p31/p40.json || { echo P40 CFG FAILED; exit 1; }
if ! grep -q "^GO" $W/p40/gate.txt; then echo "NOGO: only the ls arm"; $P -c "import json;W='$W/p31/p40.json';c=[x for x in json.load(open(W)) if x['name'].startswith('p38_ls_')];json.dump(c,open(W,'w'));print(len(c))"; fi
echo "START $(date +%H:%M)"; bash $S/overnight/run_p31_look.sh p40; echo "GENERATED $(date +%H:%M)"

. C:/Users/anaim/ai-video-work/env.sh
S=$R/harness; V=$W/p32/vid; T=$W/p32/part; O=$R/results/round3; mkdir -p $T
IDS=$($P -c "import sys; sys.path.insert(0,'$S/product/seam'); import p32_render as p; print(' '.join(p.ids()))" | tr -d '\r'); echo $IDS | tr ' ' '\n' > $W/p32/ids.txt
for k in 0 1 2 3 4; do L=$(awk "NR%5==$k" $W/p32/ids.txt); $P $S/product/seam/p32_render.py $L < /dev/null > $T/render_$k.log 2>&1 & done; wait; cat $T/render_*.log | grep -c RENDERED; grep -h Error $T/render_*.log
for k in 0 1 2 3; do L=$(awk "NR%4==$k" $W/p32/ids.txt); OMP_NUM_THREADS=1 $PS $S/eval/p32_lips.py $V $T/lips_$k.csv $L < /dev/null > $T/lips_$k.log 2>&1 & done; wait
(head -1 $T/lips_0.csv; tail -q -n +2 $T/lips_?.csv) > $O/p32_lips.csv
SYNC_WORKERS=6 $PS $S/eval/score_sync.py $W/syncnet_python $O/p32_sync.csv $V/pk_*.mp4 $V/ls_*.mp4 < /dev/null | wc -l
$P $S/eval/sync_pairs.py ls pk $O/p32_sync.json $O/p32_sync.csv
echo P32 SCORE DONE

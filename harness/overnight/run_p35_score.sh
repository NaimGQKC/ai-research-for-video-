. C:/Users/anaim/ai-video-work/env.sh
S=$R/harness; V=$W/p35/vid; T=$W/p35/part; O=$R/results/round3; mkdir -p $V $T; export PYTHONPATH=
for k in 0 1 2 3 4; do L=$(tr -d '\r' < $W/p32/ids.txt | awk "NR%5==$k"); $P $S/product/seam/p35_render.py $L < /dev/null > $T/render_$k.log 2>&1 & done; wait; cat $T/render_?.log | grep -c RENDERED; grep -h Error $T/render_?.log
for i in $(tr -d '\r' < $W/p32/ids.txt); do ln -f $W/p32/vid/source_$i.mp4 $W/p32/vid/ls_$i.mp4 $W/p33/vid/auto_$i.mp4 $V/; done
for k in 0 1 2 3; do L=$(tr -d '\r' < $W/p32/ids.txt | awk "NR%4==$k"); ARMS=source,auto,ls,mix OMP_NUM_THREADS=1 $PS $S/eval/p32_lips.py $V $T/lips_$k.csv $L < /dev/null > $T/lips_$k.log 2>&1 & done
SYNC_WORKERS=6 $PS $S/eval/score_sync.py $W/syncnet_python $O/p35_sync.csv $V/mix_*.mp4 < /dev/null | wc -l; wait
(head -1 $T/lips_0.csv; tail -q -n +2 $T/lips_?.csv) > $O/p35_lips.csv
$P $S/eval/sync_pairs.py mix ls $O/p35_sync.json $O/p35_sync.csv $O/p32_sync.csv
$P $S/eval/sync_pairs.py mix auto $O/p35_sync_vs_auto.json $O/p35_sync.csv $O/p33_sync.csv
echo P35 SCORE DONE

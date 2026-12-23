. C:/Users/anaim/ai-video-work/env.sh
S=$R/harness; V=$W/p33/vid; T=$W/p33/part; O=$R/results/round3; mkdir -p $V $T
for k in 0 1 2 3 4; do L=$(awk "NR%5==$k" $W/p32/ids.txt); $P $S/product/seam/p33_render.py $L < /dev/null > $T/render_$k.log 2>&1 & done; wait; cat $T/render_*.log | grep -c RENDERED; grep -h Error $T/render_*.log
(echo id,arm,rim; cat $T/render_*.log | tr -d '\r' | grep ^RIM | cut -d' ' -f2) > $O/p33_rim.csv
for i in $(cat $W/p32/ids.txt); do ln -f $W/p32/vid/source_$i.mp4 $V/ ; ln -f $W/p32/vid/pk_$i.mp4 $V/; ln -f $V/auto_$i.mp4 $V/ls_$i.mp4; done   # p32_lips.py reads source/pk/ls: here "ls" is the new arm
for k in 0 1 2 3; do L=$(awk "NR%4==$k" $W/p32/ids.txt); OMP_NUM_THREADS=1 $PS $S/eval/p32_lips.py $V $T/lips_$k.csv $L < /dev/null > $T/lips_$k.log 2>&1 & done; wait
(head -1 $T/lips_0.csv; tail -q -n +2 $T/lips_?.csv) | sed 's/,ls,/,auto,/' > $O/p33_lips.csv
SYNC_WORKERS=6 $PS $S/eval/score_sync.py $W/syncnet_python $O/p33_sync.csv $V/auto_*.mp4 < /dev/null | wc -l
$P $S/eval/sync_pairs.py auto pk $O/p33_sync.json $O/p33_sync.csv $O/p32_sync.csv
echo P33 DONE

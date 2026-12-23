# P38: landmarks + MuseTalk + overlap-fixed drafts for the 20 new windows   (FACES="a b" JS="0 1 2" run_p38_prep.sh)
. C:/Users/anaim/ai-video-work/env.sh; S=$R/harness; cd $W/MuseTalk; export PYTHONPATH=$W/MuseTalk
for f in $FACES; do
  $P $S/overnight/guard.py -- $P $S/product/tight_batch.py $W/p38/in/$f.mp4 $W/p38/items_$f.tsv $W/p38/cache_$f --margins 7 --seconds 0.4 < /dev/null > $W/p38/cache_$f.log 2>&1; echo "landmarks $f rc=$? $(date +%H:%M)"
done
(head -1 $W/p38/jobs_${FACES%% *}.tsv; for f in $FACES; do tail -n +2 $W/p38/jobs_$f.tsv; done) > $W/p38/jobs.tsv
$P $S/overnight/guard.py -- $P $S/product/seam/dump.py $W/p38/jobs.tsv $W/seam/dump < /dev/null > $W/p38/dump.log 2>&1; echo "musetalk rc=$? $(ls $W/seam/dump/n38_*.npz | wc -l) in all"
unset PYTHONPATH; cd $R; for f in $FACES; do for j in $JS; do i=n38_${f}_$j; cp $W/seam/dump/$i.wav $W/p32/in/$i.wav; done; done
for f in $FACES; do $P $S/product/seam/p34_draft.py $(for j in $JS; do echo n38_${f}_$j; done) < /dev/null > $W/p38/draft_$f.log 2>&1 & done; wait; cat $W/p38/draft_*.log | grep -c ^DRAFT; grep -h Error $W/p38/draft_*.log $W/p38/cache_*.log $W/p38/dump.log | head; echo PREP DONE

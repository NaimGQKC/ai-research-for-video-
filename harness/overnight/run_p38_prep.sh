# P38: landmarks + MuseTalk + overlap-fixed drafts for the 20 new windows
. C:/Users/anaim/ai-video-work/env.sh; S=$R/harness; cd $W/MuseTalk; export PYTHONPATH=$W/MuseTalk
for f in en_omar en_william en_kendra presenter; do
  $P $S/overnight/guard.py -- $P $S/product/tight_batch.py $W/p38/in/$f.mp4 $W/p38/items_$f.tsv $W/p38/cache_$f --margins 7 --seconds 0.4 < /dev/null > $W/p38/cache_$f.log 2>&1; echo "landmarks $f rc=$? $(date +%H:%M)"
done
(head -1 $W/p38/jobs_en_omar.tsv; for f in en_omar en_william en_kendra presenter; do tail -n +2 $W/p38/jobs_$f.tsv; done) > $W/p38/jobs.tsv
$P $S/overnight/guard.py -- $P $S/product/seam/dump.py $W/p38/jobs.tsv $W/seam/dump < /dev/null > $W/p38/dump.log 2>&1; echo "musetalk rc=$? $(ls $W/seam/dump/n38_*.npz | wc -l) of 20"
unset PYTHONPATH; cd $R; for f in en_omar en_william en_kendra presenter; do for j in 0 1 2 3 4; do i=n38_${f}_$j; cp $W/seam/dump/$i.wav $W/p32/in/$i.wav; done; done
for f in en_omar en_william en_kendra presenter; do $P $S/product/seam/p34_draft.py n38_${f}_0 n38_${f}_1 n38_${f}_2 n38_${f}_3 n38_${f}_4 < /dev/null > $W/p38/draft_$f.log 2>&1 & done; wait; cat $W/p38/draft_*.log | grep -c ^DRAFT; grep -h Error $W/p38/draft_*.log $W/p38/cache_*.log $W/p38/dump.log | head; echo PREP DONE

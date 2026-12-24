# run_me.sh ID MODE      one person's clip with the best method so far: LatentSync, open-mouth example (doc 47), moving block borders (doc 48), picture frame kept whole.
# needs long/in_ID.mp4 (25 pictures a second) and p32/in/ID.wav.  MODE prep: landmarks | NAME FROM TO: make frames FROM..TO as run me_NAME
. C:/Users/anaim/ai-video-work/env.sh; i=$1; S=$R/harness; V=$W/long/in_$i.mp4; A=$W/p32/in/$i.wav; t0=$SECONDS; say(){ echo "$(date +%H:%M:%S) +$((SECONDS-t0))s $*"; }
if [ "$2" = prep ]; then
printf 'id\twav\n%s\t%s\n' $i $A > $W/long/items_$i.tsv; printf 'id\tvideo\titems\n%s\t%s\t%s\n' $i $V $W/long/items_$i.tsv > $W/long/jobs_$i.tsv; cd $W/MuseTalk; export PYTHONPATH=$W/MuseTalk
$P $S/overnight/guard.py -- $P $S/product/tight_batch.py $V $W/long/items_$i.tsv $W/long/cache_$i --margins 7 --seconds 0.4 < /dev/null > $W/long/cache_$i.log 2>&1; say landmarks rc=$?
DUMP_SECONDS=${3:-60} $P $S/overnight/guard.py -- $P $S/product/seam/dump.py $W/long/jobs_$i.tsv $W/seam/dump < /dev/null > $W/long/dump_$i.log 2>&1; say dump rc=$?; ls -la $W/seam/dump/$i.npz || tail -5 $W/long/cache_$i.log $W/long/dump_$i.log; exit; fi
cd $R; $P $S/product/seam/me_clip.py cfg $i $2 $3 $4 || exit 1; bash $S/overnight/run_p31_look.sh me_$2; say latentsync; cd $R; $P $S/product/seam/me_clip.py paste $i $2 $3 $4; say done

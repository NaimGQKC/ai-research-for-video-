# run_long.sh ID SOURCE VIDEO_START VOICE_START SECONDS CROP      whole chain for one long clip: MuseTalk draft, overlap fix, LatentSync last 35 %, paste
. C:/Users/anaim/ai-video-work/env.sh
i=$1; S=$R/harness; mkdir -p $W/long; V=$W/long/in_$i.mp4; A=$W/p32/in/$i.wav; t0=$SECONDS; say(){ echo "$(date +%H:%M:%S) +$((SECONDS-t0))s $* | $(nvidia-smi --query-gpu=clocks.sm,temperature.gpu --format=csv,noheader)"; }
[ -f $V ] || ffmpeg -y -v error -ss $3 -t $5 -i $2 -an -vf "crop=$6,scale=720:720:flags=lanczos,fps=25" -c:v libx264 -crf 10 -pix_fmt yuv420p -threads 6 $V
[ -f $A ] || ffmpeg -y -v error -ss $4 -t $5 -i $2 -vn -ar 16000 -ac 1 $A
printf 'id\twav\n%s\t%s\n' $i $A > $W/long/items_$i.tsv; printf 'id\tvideo\titems\n%s\t%s\t%s\n' $i $V $W/long/items_$i.tsv > $W/long/jobs_$i.tsv
if [ ! -f $W/seam/dump/$i.npz ]; then
cd $W/MuseTalk; export PYTHONPATH=$W/MuseTalk; say cut
$P $S/overnight/guard.py -- $P $S/product/tight_batch.py $V $W/long/items_$i.tsv $W/long/cache_$i --margins 7 --seconds 0.4 < /dev/null > $W/long/cache_$i.log 2>&1; say landmarks rc=$?
DUMP_SECONDS=$5 $P $S/overnight/guard.py -- $P $S/product/seam/dump.py $W/long/jobs_$i.tsv $W/seam/dump < /dev/null > $W/long/dump_$i.log 2>&1; say musetalk rc=$?
fi
[ -f $W/seam/dump/$i.npz ] || { tail -5 $W/long/cache_$i.log $W/long/dump_$i.log; exit 1; }
unset PYTHONPATH; cd $R; [ -f $W/p34/draft_$i.mp4 ] || $P $S/product/seam/p34_draft.py $i < /dev/null || exit 1; say draft
$P $S/product/seam/long_prep.py cfg $i || exit 1
bash $S/overnight/run_p31_look.sh $i; say latentsync
[ -f $W/runs/p35_mix_$i/raw.npz ] || { echo LATENTSYNC FAILED; exit 1; }
$P $S/product/seam/long_prep.py paste $i; say paste

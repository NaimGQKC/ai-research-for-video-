. C:/Users/anaim/ai-video-work/env.sh
# wait for both runs to end (done marker or error), then score sync on the processor
until grep -qE "P28 VERIFY DONE|Traceback" $W/dub_fast/p28/verify.log && grep -qE "P29 HELDOUT DONE|Traceback|Error" $W/seam/p29.log; do sleep 15; done
cd $W/syncnet_python 2>/dev/null || cd "$(ls -d $W/*sync*python* | head -1)"; SN=$(pwd -W)
$PS $R/harness/eval/score_sync.py "$SN" $R/results/round3/p29_sync.csv $W/seam/p29/sk5_*.mp4 < /dev/null
$PS $R/harness/eval/score_sync.py "$SN" $R/results/round3/p28_sync.csv $W/dub_fast/p28/out/{ref,crop,crop16}_*.mp4 < /dev/null
$P $R/harness/eval/sync_pairs.py sk5 s7 $R/results/round3/p29_sync.json $R/results/round3/p29_sync.csv $R/results/round3/p27_sync_held.csv
$P $R/harness/eval/sync_pairs.py crop ref $R/results/round3/p28_sync_crop.json $R/results/round3/p28_sync.csv
$P $R/harness/eval/sync_pairs.py crop16 ref $R/results/round3/p28_sync_crop16.json $R/results/round3/p28_sync.csv
echo SYNC CHAIN DONE

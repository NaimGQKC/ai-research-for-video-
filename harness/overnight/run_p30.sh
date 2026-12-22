. C:/Users/anaim/ai-video-work/env.sh
S=$R/harness/product/seam
$P $S/p30_blind.py $W/seam/dump $W/seam/p29_ids.txt $W/review/p30_all_fixes < /dev/null
$P $S/p30_heldout.py $W/seam/dump $W/seam/p30 $R/results/round3/p30_colour.csv $(cat $W/seam/p29_ids.txt | tr -d '\r') < /dev/null | tail -1
$PS $R/harness/eval/score_sync.py $W/syncnet_python $R/results/round3/p30_sync.csv $W/seam/p30/pk_*.mp4 < /dev/null | tail -1
$P $R/harness/eval/sync_pairs.py pk s7 $R/results/round3/p30_sync.json $R/results/round3/p30_sync.csv $R/results/round3/p27_sync_held.csv
$P -c "
import csv,numpy as np
g={(q['id'],q['arm']):float(q['lip_flicker']) for q in csv.DictReader(open('$R/results/round3/p30_colour.csv'))}; r=np.array([g[i,'pk']/g[i,'s7'] for i,a in g if a=='pk']); print('flicker median',np.median(r).round(3),'max',r.max().round(3),'n',len(r))"
echo P30 CHAIN DONE

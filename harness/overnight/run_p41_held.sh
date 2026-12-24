# P41 held-out (doc 48 with amendment 1): first the check of the piecewise memory code, then `shift` on the 28 windows
. C:/Users/anaim/ai-video-work/env.sh; cd $R; S=$R/harness
if [ ! -s $W/p41/memcheck.txt ]; then
$P -c "import json;W='$W/p31/';c=[x for x in json.load(open(W+'p41.json')) if x['name']=='p41_shift_en_william_3'][0];json.dump([dict(c,name='p41_memcheck')],open(W+'p41mem.json','w'))"
bash $S/overnight/run_p31_look.sh p41mem; cd $R
$P -c "import numpy as np;f=lambda r:np.load('$W/runs/'+r+'/raw.npz')['faces'].astype(float);d=np.abs(f('p41_memcheck')-f('p41_shift_en_william_3'));print('mean',d.mean().round(4),'worst frame',d.mean((1,2,3)).max().round(4),'OK' if d.mean()<.05 else 'DIFFERENT')" > $W/p41/memcheck.txt; fi
cat $W/p41/memcheck.txt; grep -q OK $W/p41/memcheck.txt || exit 1
echo "START $(date +%H:%M)"; bash $S/overnight/run_p31_look.sh p41h; echo "GENERATED $(date +%H:%M)"

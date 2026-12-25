# P54 eye material (doc 59).  Waits until the time and memory test is over ($1 = its output file), then whole frames of one clip per person and the 12 blind pairs, both arms with the face-outline paste.
. C:/Users/anaim/ai-video-work/env.sh; cd $R/harness/product/seam; export PYTHONUTF8=1 FACE=1
until grep -q "CAP 2.8" "$1" && tail -3 "$1" | grep -q " 2026\r\?$"; do sleep 30; done
I=$($P -c "
import random
r=random.Random(5400); left=dict(en_omar=[0,2,3],en_william=[1,2,3],ig_valentine=[2,3,4],presenter=[0,3,4],tw_raphael=[0,1,3])
x=['en_kendra_1','en_kendra_%d'%r.choice([2,4])]+[f'{p}_{k}' for p,v in left.items() for k in r.sample(v,2)]
print(' '.join('n38_'+i for i in x))" < /dev/null | tr -d '\r'); echo "IDS $I"; set -- $I
$P whole_frames.py $W/p54h/whole st20=p41_shift c7q8=p54_c7q8 $1 $3 $5 $7 $9 ${11} < /dev/null
$P pairs_blind.py $W/review/p54_blind 5400 st20=p41_shift c7q8=p54_c7q8 $I < /dev/null; date

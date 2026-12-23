# P38: gate on the 5 practice clips (doc 44 / 45), then the 40 held-out runs only if it passes
. C:/Users/anaim/ai-video-work/env.sh; S=$R/harness; V=$W/p36/vid; cd $R
for i in en_kendra_1 enph05hb en_william_1; do $P $S/product/seam/p36_look.py inner55 $i < /dev/null & $P $S/eval/p36_texture.py inner55 $i < /dev/null & done; wait
for i in en_kendra_1 enph05hb en_william_1 en_william_3 en_omar_2; do ARMS=source,ls,inner55 OMP_NUM_THREADS=1 $PS $S/eval/p32_lips.py $V $W/p36/gate_$i.csv $i < /dev/null > /dev/null 2>&1 & done; wait
$P - <<'PY'
import csv,glob,sys
R={(r["arm"],r["id"]):r for f in glob.glob("C:/Users/anaim/ai-video-work/p36/gate_*.csv") for r in csv.DictReader(open(f))}; I=sorted({i for _,i in R}); d=[float(R[("inner55",i)]["open_p90"])-float(R[("ls",i)]["open_p90"]) for i in I]
print("GATE",dict(zip(I,[round(x,3) for x in d])),"mean",round(sum(d)/len(d),4)); assert len(I)==5; sys.exit(0 if sum(d)/len(d)>=.01 else 3)
PY
if [ $? -ne 0 ]; then echo "GATE NOT PASSED, stopping"; exit 0; fi
echo "GATE PASSED $(date +%H:%M)"; bash $S/overnight/run_p31_look.sh p38; echo P38 GENERATED

# P39 scoring on the CPU: IDS="a b" score_p39.sh TAG...   (runs p39_TAG_ID against ls on the 5 practice clips; aims in doc 46)
. C:/Users/anaim/ai-video-work/env.sh; S=$R/harness; V=$W/p36/vid; O=$W/${OUT:-p39}; mkdir -p $O; cd $R; export RUNPRE=${RUNPRE:-p39_} OUT=${OUT:-p39} OMP_NUM_THREADS=2; export I="${IDS:-en_kendra_1 enph05hb en_william_1 en_william_3 en_omar_2}"
for t in "$@"; do for i in $I; do $P $S/product/seam/p36_look.py $t $i < /dev/null & done; wait; for i in $I; do $P $S/eval/p36_texture.py $t $i < /dev/null > $O/tex_${t}_$i.txt & done; wait; done
A=source,ls,$(echo "$@" | tr ' ' ','); for i in $I; do ARMS=$A $PS $S/eval/p32_lips.py $V $O/lips_$i.csv $i < /dev/null > /dev/null 2>&1 & done; wait
F=""; for t in ls "$@"; do for i in $I; do F="$F $V/${t}_$i.mp4"; done; done; SYNC_WORKERS=4 $PS $S/eval/score_sync.py $W/syncnet_python $O/sync.csv $F < /dev/null > /dev/null 2>&1
$P - "$@" <<'PY'
import csv,glob,re,sys,numpy as np
import os; O="C:/Users/anaim/ai-video-work/"+os.environ["OUT"]+"/"; R={(r["arm"],r["id"]):r for f in glob.glob(O+"lips_*.csv") for r in csv.DictReader(open(f))}; import os; I=os.environ["I"].split()
S={r["file"]:float(r["lse_c"]) for r in csv.DictReader(open(O+"sync.csv"))}
def row(a): return {k:np.array([float(R[(a,i)][k]) for i in I]) for k in("open_p90","corr_source","closed","flicker")}
L=row("ls"); print("source open",row("source")["open_p90"].mean().round(3))
for a in["ls"]+sys.argv[1:]:
    r=row(a); t=[]
    if a!="ls":
        for i in I: x=open(O+f"tex_{a}_{i}.txt").read(); t.append(float(re.search(rf" {a}_above=([\d.]+)",x)[1])/float(re.search(r" ls_above=([\d.]+)",x)[1]))
    print(a,"open",r["open_p90"].round(3),"mean",r["open_p90"].mean().round(3),"diff",(r["open_p90"]-L["open_p90"]).mean().round(3),"| copy diff",(r["corr_source"]-L["corr_source"]).mean().round(3),"| flicker x",(r["flicker"]/L["flicker"]).mean().round(2),"| closed",r["closed"].mean().round(2),"| detail x",np.round(np.mean(t),2) if t else "-","| sync",round(np.mean([S[f"{a}_{i}.mp4"] for i in I]),2))
    if a=="far": print("GO" if len(I)>=3 and (r["open_p90"]-L["open_p90"]).mean()>=.02 and np.mean(t)>=.95 and (r["flicker"]/L["flicker"]).mean()<=1.15 else "NOGO")
PY

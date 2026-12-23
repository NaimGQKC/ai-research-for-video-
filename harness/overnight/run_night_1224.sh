# night of 2026-12-24: P39 exploration, then prepare the two new people, then the LatentSync arm for all 32 new windows
. C:/Users/anaim/ai-video-work/env.sh; S=$R/harness
bash $S/overnight/run_p31_look.sh p39; echo "P39 GENERATED $(date +%H:%M)"; sleep 15
FACES="tw_raphael ig_valentine" JS="0 1 2 3 4 5" bash $S/overnight/run_p38_prep.sh; cd $R
I=""; for j in 0 1 2 3 4 5; do for f in tw_raphael ig_valentine; do I="$I n38_${f}_$j"; done; done; $P $S/product/seam/p38_cfg.py $W/p31/p38b.json $I || echo CFG FAILED
$P - <<'PY'
import json,os
W="C:/Users/anaim/ai-video-work/p31/"; a=[c for f in("p38","p38b") if os.path.exists(W+f+".json") for c in json.load(open(W+f+".json")) if c["name"].startswith("p38_ls_")]; a.sort(key=lambda c:int(c["name"][-1])); json.dump(a,open(W+"p38ls.json","w")); print(len(a),"ls runs")
PY
bash $S/overnight/run_p31_look.sh p38ls; echo "NIGHT DONE $(date +%H:%M)"

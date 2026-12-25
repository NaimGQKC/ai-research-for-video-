# Scores each practice arm of P48-P53 as soon as its 4 clips exist (CPU only), then prints the verdict against the limits of doc 57.  Skips arms that are already scored.
. C:/Users/anaim/ai-video-work/env.sh; cd $R; export PYTHONUTF8=1; I="en_kendra_1 en_william_3 enph05hb en_omar_2"
for a in p53_q8 p53_q4 p51_all p51_from3 p49_g1 p49_early p49_mid p50_drop p50_tr8 p50_dpm8 p50_ays7; do
  for i in $I; do for k in $(seq 1 1500); do [ -s $W/runs/${a}_$i/raw.npz ] && break; sleep 20; done; done; sleep 20
  n=${a#*_}; grep -q SCORED $W/$a/score.txt 2>/dev/null || { mkdir -p $W/$a; bash $R/harness/overnight/score_p44.sh $a "st10=p46_st10 $n=$a" $I > $W/$a/score.txt 2>&1; }
  $P harness/eval/p46_held.py $a st10=p46_st10 $n=$a -- $I > $W/$a/verdict.txt 2>&1; echo "=== $a $(date +%H:%M)"; grep limit $W/$a/verdict.txt | cut -d'|' -f1 || tail -3 $W/$a/verdict.txt
done

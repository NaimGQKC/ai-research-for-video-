# P56 (doc 61): sharper examples with the small version, 6 clips; scores; whole frames.
. C:/Users/anaim/ai-video-work/env.sh; cd $R; export PYTHONUTF8=1
I="n38_presenter_1 n38_presenter_3 n38_en_omar_2 n38_en_omar_3 n38_presenter_2 n38_en_william_2"; A="c7q8=p54_c7q8 sharp=p56_sharp"
LS_SMALL=$W/small/unet_q8.pt bash $R/harness/overnight/run_p44.sh p56 p56_sharp_ 6; mkdir -p $W/p56
bash $R/harness/overnight/score_p44.sh p56 "$A" $I > $W/p56/score.txt 2>&1
$P harness/eval/p46_held.py p56 $A -- $I > $W/p56/verdict.txt 2>&1 < /dev/null
$P harness/eval/p54_extra.py p56 $A -- $I > $W/p56/extra.txt 2>&1 < /dev/null
$P harness/product/seam/whole_frames.py $W/p56/whole $A $I < /dev/null
tail -5 $W/p56/score.txt; grep limit $W/p56/verdict.txt | cut -d'|' -f1; tail -12 $W/p56/extra.txt; date

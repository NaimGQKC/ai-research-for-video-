# P45 (doc 53, amendments 1-3): textured versions of the 10 sharply filmed clips and of the owner's first part, blind pairs, scores.  Processor only.
. C:/Users/anaim/ai-video-work/env.sh; cd $R; export PYTHONUTF8=1
I="n38_en_omar_0 n38_en_omar_1 n38_en_omar_2 n38_en_omar_3 n38_en_omar_4 n38_presenter_0 n38_presenter_1 n38_presenter_2 n38_presenter_3 n38_presenter_4"
$P harness/product/seam/skin.py p41_shift_ p45_fin_ 2 1 $(for i in $I; do echo $i=$W/p32/in/$i.mp4; done)
cd harness/product/seam; cp $W/runs/me_skinf_me45a/raw.npz $W/runs/me_me45a_skin/raw.npz; $P me_clip.py paste me45 me45a_skin 0 363 < /dev/null
$P me_pair.py $W/review/p45_me/your_clip.mp4 4503 me45 0 363 old=$W/long/me_me45a.mp4 skin=$W/long/me_me45a_skin.mp4
$P pairs_blind.py $W/review/p45_sharp 4504 shift=p41_shift skin=p45_fin $I < /dev/null
cd $R; bash harness/overnight/score_p44.sh p45h "shift=p41_shift skin=p45_fin" $I

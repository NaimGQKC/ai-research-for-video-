# The owner's first 14.5 s (me45a) again with the small version; same example frames and sound as the 20-pass clip; pasted inside the face outline.  Stays outside the repo.
. C:/Users/anaim/ai-video-work/env.sh; cd $R; export PYTHONUTF8=1
LS_SMALL=$W/small/unet_q8.pt bash $R/harness/overnight/run_p44.sh me_me45a_sm me_me45a_sm 1
cd $R/harness/product/seam; $P me_clip.py paste me45 me45a_sm 0 363 < /dev/null; grep -ao "PROFILE me_[^{]*" $W/p31/me_me45a_sm.log; date

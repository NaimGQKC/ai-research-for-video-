. C:/Users/anaim/ai-video-work/env.sh
cd $W/LatentSync16; export PYTHONPATH=$W/LatentSync16 LS_CONFIG=configs/unet/stage2_512.yaml LS_CKPT=checkpoints/latentsync_unet.pt
C:/Users/anaim/anaconda3/envs/musetalk/python.exe $R/harness/overnight/guard.py -- C:/Users/anaim/anaconda3/envs/latentsync16/python.exe $R/harness/eval/profile_latentsync.py $W/p31/${1:-cfg}.json < /dev/null > $W/p31/${1:-cfg}.log 2>&1
echo rc=$?; grep -E "PROFILE|Traceback|Error:" $W/p31/${1:-cfg}.log | tail -14 | cut -c1-260

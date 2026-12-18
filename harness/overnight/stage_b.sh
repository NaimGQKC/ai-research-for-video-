#!/bin/bash
# Stage B: physio-style sentences (normal and 20% slower speech) through untouched MuseTalk 1.5, then closure scoring.
W=/c/Users/anaim/ai-video-work
R=/c/Users/anaim/ai-research-for-video-
H=$R/harness
PYM=/c/Users/anaim/anaconda3/envs/musetalk/python.exe
PYS=/c/Users/anaim/anaconda3/envs/syncnet/python.exe
export PYTHONUTF8=1 PYTHONIOENCODING=utf-8
export PATH="/c/Users/anaim/anaconda3/envs/musetalk/Library/bin:$PATH"
FF=/c/Users/anaim/anaconda3/envs/musetalk/Library/bin
mkdir -p $R/results/physio
tail -n +2 $H/testset/physio_sentences.tsv | while IFS=$'\t' read -r id lang voice rate text; do
  name=phys_${id}_${lang}
  out=$W/runs/$name
  if ls $out/v15/*.mp4 >/dev/null 2>&1; then echo "skip $name"; else
    mkdir -p $out; cd $W/MuseTalk
    cat > $out/task.yaml <<YAML
task_0:
 video_path: "C:/Users/anaim/ai-video-work/physio/${id}_${lang}_face.mp4"
 audio_path: "C:/Users/anaim/ai-video-work/physio/${id}_${lang}.wav"
 bbox_shift: 0
YAML
    $PYM $H/overnight/guard.py -- $PYM -m scripts.inference --inference_config $out/task.yaml --result_dir $out \
      --unet_model_path models/musetalkV15/unet.pth --unet_config models/musetalkV15/musetalk.json \
      --version v15 --ffmpeg_path $FF --use_float16 < /dev/null > $out/log.txt 2>&1
    echo "RAN $name rc=$?"
  fi
  vid=$(ls $out/v15/*.mp4 2>/dev/null | head -1)
  if [ -n "$vid" ]; then
    $PYS $H/eval/closure_metric.py $R/results/physio/$name.csv --text "$text" --lang $lang "$vid" < /dev/null > $out/closure.txt 2>&1
    echo "SCORED $name rc=$?"
  fi
done
echo "STAGE_B_DONE"

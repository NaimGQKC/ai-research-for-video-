# Trial 22 (doc 64): 5 s sample and voice print only, against the short sample.   voice_t22.sh ARM ...   out: $W/voice/t21/ARM_LINE_SEED.wav
. C:/Users/anaim/ai-video-work/env.sh; D=$W/voice; O=$D/t21; cd $R; export PYTHONUTF8=1
for s in 1 2 3; do for l in v1 v2 m1 m2 m3 m5; do t=$($P -c "import json;print(json.load(open('$D/same/lines.json',encoding='utf-8'))['$l'][1])" | tr -d '\r')
for a in "$@"; do o=$O/${a}_${l}_$s.wav; [ -s $o ] && continue; case $l in v*) r=me_both; k=memo5;; *) r=vidref; k=vid5;; esac; e=""
case $a in s5) r=$k;; xp) e="--request-option x_vector_only_mode=true --request-option text_conditioning_mode=prefill";; xi) e="--request-option x_vector_only_mode=true --request-option text_conditioning_mode=incremental";; esac
if [ -z "$e" ]; then set -- "$@"; T=(--reference-text "$(cat $D/ref/$r.txt)"); else T=(); fi
"$D/bin/cuda/audiocpp_cli.exe" --task clon --family qwen3_tts --model $D/models/qwen3-tts-q6k.gguf --backend cuda --text "$t" --voice-ref $D/ref/$r.wav "${T[@]}" $e --language English --seed $s --mode streaming --request-option stream_chunk_policy=fixed --request-option stream_frames_per_event=12 --session-option qwen3_tts.stream_decoder=stateful --out $o > ${o%.wav}.log 2>&1 < /dev/null || { echo "FAILED $a $l $s"; grep -v ggml_cuda ${o%.wav}.log | tail -2 | cut -c1-300; exit 1; }
done; done; echo "seed $s done $(date +%H:%M)"; done
$P harness/eval/voice_speed.py short long "$@"

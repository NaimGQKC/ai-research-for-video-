# Voice trial 3 (doc 58): same calm sample, model and script; only the seed changes.   voice_takes.sh SEED...
. C:/Users/anaim/ai-video-work/env.sh; D=$W/voice; X=$D/bin/cuda/audiocpp_cli.exe
T="Nobody tells you this about buying a home. The price you see is not the price you pay! So before you sign anything, ask one question: how much are the fees?"
for s in "$@"; do o=$D/out/take_calm_$s.wav; [ -s $o ] && continue; t0=$(date +%s)
"$X" --task clon --family qwen3_tts --model $D/models/qwen3-tts-12hz-1.7b-base-q8_0_v2.gguf --backend cpu --text "$T" --voice-ref $D/ref/me_ref.wav --reference-text "$(cat $D/ref/calm.txt)" --language English --seed $s --out $o > $D/out/take_calm_$s.log 2>&1 < /dev/null
echo "calm $s rc=$? $(( $(date +%s)-t0 )) s $(date +%H:%M)"; done

# Voice trial 4 (doc 58): three hooks with a feeling, calm sample, several seeds.   voice_hooks.sh SEED...
. C:/Users/anaim/ai-video-work/env.sh; D=$W/voice; X=$D/bin/cuda/audiocpp_cli.exe
declare -A T; T[surprise]="Wait, what? I just saw a flat go for half the asking price! And nobody was talking about it. Here is how that happened."
T[worry]="Please don't make the mistake I made. I signed too fast, and it cost me thousands. Here is what I wish someone had told me."
T[excited]="Oh my god, this is my favourite trick ever! It takes two minutes, it costs nothing, and it works every single time. Let me show you!"
for s in "$@"; do for h in surprise worry excited; do o=$D/out/hook_${h}_$s.wav; [ -s $o ] && continue; t0=$(date +%s)
"$X" --task clon --family qwen3_tts --model $D/models/qwen3-tts-12hz-1.7b-base-q8_0_v2.gguf --backend cpu --text "${T[$h]}" --voice-ref $D/ref/me_ref.wav --reference-text "$(cat $D/ref/calm.txt)" --language English --seed $s --out $o > $D/out/hook_${h}_$s.log 2>&1 < /dev/null
echo "$h $s rc=$? $(( $(date +%s)-t0 )) s $(date +%H:%M)"; done; done

# Voice trial 6 (doc 58): hooks with feeling, calm against lively sample.   voice_feel.sh SEED...
. C:/Users/anaim/ai-video-work/env.sh; D=$W/voice; X=$D/bin/cuda/audiocpp_cli.exe
declare -A T; T[surprise]="Wait, what? I just saw a flat go for half the asking price! And nobody was talking about it. Here is how that happened."
T[excited]="Oh my god, this is my favourite trick ever! It takes two minutes, it costs nothing, and it works every single time. Let me show you!"
declare -A V=([calm]=me_ref [lively]=me_lively)
for s in "$@"; do for h in surprise excited; do for r in calm lively; do o=$D/out/feel_${h}_${r}_$s.wav; [ -s $o ] && continue; t0=$(date +%s)
"$X" --task clon --family qwen3_tts --model $D/models/qwen3-tts-12hz-1.7b-base-q8_0_v2.gguf --backend cpu --text "${T[$h]}" --voice-ref $D/ref/${V[$r]}.wav --reference-text "$(cat $D/ref/$r.txt)" --language English --seed $s --out $o > $D/out/feel_${h}_${r}_$s.log 2>&1 < /dev/null
echo "$h $r $s rc=$? $(( $(date +%s)-t0 )) s $(date +%H:%M)"; done; done; done

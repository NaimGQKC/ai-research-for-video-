# Voice trial 2 (doc 58): same model, script and seeds; only the sample of the owner changes.   voice_ref.sh SEED...
. C:/Users/anaim/ai-video-work/env.sh; D=$W/voice; X=$D/bin/cuda/audiocpp_cli.exe
T="Nobody tells you this about buying a home. The price you see is not the price you pay! So before you sign anything, ask one question: how much are the fees?"
for s in "$@"; do for r in calm lively; do o=$D/out/ref_${r}_$s.wav; [ -s $o ] && continue; w=$D/ref/me_ref.wav; [ $r = lively ] && w=$D/ref/me_lively.wav; t0=$(date +%s)
"$X" --task clon --family qwen3_tts --model $D/models/qwen3-tts-12hz-1.7b-base-q8_0_v2.gguf --backend cpu --text "$T" --voice-ref $w --reference-text "$(cat $D/ref/$r.txt)" --language English --seed $s --out $o > $D/out/ref_${r}_$s.log 2>&1 < /dev/null
echo "$r $s rc=$? $(( $(date +%s)-t0 )) s $(date +%H:%M)"; done; done

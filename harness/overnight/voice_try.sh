# Voice trial (J1): voice_try.sh MODEL(q|c) LANG(en|es|fr) SEED BACKEND(cpu|cuda) BIN     -> $W/voice/out/MODEL_LANG_SEED.wav ; the owner's own voice, stays on this laptop
. C:/Users/anaim/ai-video-work/env.sh; D=$W/voice; m=$1; l=$2; s=$3; b=$4; X=$5; o=$D/out/${m}_${l}_$s.wav; [ -s $o ] && exit 0
R="$(cat $D/ref/calm.txt)"   # the words of the private sample stay outside the repository
case $l in
en) T="Buying a home doesn't have to be complicated. First, look at the neighborhood. Then, look at the price. And before you sign anything, ask how much the fees are.";;
es) T="Comprar una casa no tiene por qué ser complicado. Primero, mira el barrio. Después, mira el precio. Y antes de firmar nada, pregunta cuánto cuestan los gastos.";;
fr) T="Acheter une maison, ce n'est pas forcément compliqué. D'abord, regardez le quartier. Ensuite, regardez le prix. Et avant de signer, demandez combien coûtent les frais.";;
esac
t0=$(date +%s)
if [ $m = q ]; then case $l in en) L=English;; es) L=Spanish;; fr) L=French;; esac
  "$X" --task clon --family qwen3_tts --model $D/models/qwen3-tts-12hz-1.7b-base-q8_0_v2.gguf --backend $b --text "$T" --voice-ref $D/ref/me_ref.wav --reference-text "$R" --language $L --seed $s --out $o
else
  if [ $l = en ]; then K="--reference-text"; "$X" --task clon --family cosyvoice3 --model $D/models/cosyvoice3-q8_0.gguf --backend $b --text "$T" --voice-ref $D/ref/me_ref.wav --reference-text "$R" --request-option template_name=zero_shot --request-option seed=$s --out $o
  else "$X" --task clon --family cosyvoice3 --model $D/models/cosyvoice3-q8_0.gguf --backend $b --text "$T" --voice-ref $D/ref/me_ref.wav --request-option template_name=cross_lingual --request-option seed=$s --out $o; fi
fi > $D/out/${m}_${l}_$s.log 2>&1 < /dev/null
echo "$m $l $s rc=$? $(( $(date +%s)-t0 )) s $(ls -la $o 2>/dev/null | awk '{print $5}')"

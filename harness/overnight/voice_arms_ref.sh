# Voice trial 7b (doc 58): as voice_arms.sh, with another sample of the owner.   voice_arms_ref.sh SUFFIX SAMPLE "ARM ..." SEED...      out: $W/voice/t7/ARM_HOOK_SEED.wav  (qv needs q first)   QM=other voice file   QX=extra options for Qwen   BIN=program folder BK=cpu
. C:/Users/anaim/ai-video-work/env.sh; D=$W/voice; X=$D/bin/${BIN:-cuda}/audiocpp_cli.exe; O=$D/t7; mkdir -p $O; Z=$1; N=$2; A=$3; shift 3
Q="--family qwen3_tts --model $D/models/${QM:-qwen3-tts-12hz-1.7b-base-q8_0_v2.gguf} ${QX:-}"; C="--family cosyvoice3 --model $D/models/cosyvoice3-q8_0.gguf"; V="--voice-ref $D/ref/$N.wav"; TX="$(cat $D/ref/$N.txt)"
declare -A T I; T[surprise]="Wait, what? I just saw a flat go for half the asking price! And nobody was talking about it. Here is how that happened."
T[worry]="Please don't make the mistake I made. I signed too fast, and it cost me thousands. Here is what I wish someone had told me."
T[excited]="Oh my god, this is my favourite trick ever! It takes two minutes, it costs nothing, and it works every single time. Let me show you!"
I[surprise]="Speak in a surprised tone, as if you cannot believe it."; I[worry]="Speak in a worried, serious tone, with regret."; I[excited]="Speak in a very excited, happy tone."
for a in $A; do n=0; t0=$(date +%s); for s in "$@"; do for h in surprise worry excited; do o=$O/${a}${Z}_${h}_$s.wav; [ -s $o ] && continue
case $a in
q) "$X" --task clon $Q --backend ${BK:-cuda} --text "${T[$h]}" $V --reference-text "$TX" --language English --seed $s --out $o;;
qc) "$X" --task clon $Q --backend cuda --text "${T[$h]}" $V --reference-text "$TX" --language English --seed $s --request-option temperature=0.6 --request-option subtalker_temperature=0.6 --out $o;;
qv) "$X" --task vc $C --backend cuda --audio $O/q${Z}_${h}_$s.wav $V --seed $s --out $o;;
c) "$X" --task clon $C --backend cuda --text "${T[$h]}" $V --reference-text "$TX" --request-option template_name=zero_shot --request-option seed=$s --out $o;;
ci) "$X" --task clon $C --backend cuda --text "${T[$h]}" $V --request-option template_name=instruct --request-option "instruct=${I[$h]}" --request-option seed=$s --out $o;;
esac > ${o%.wav}.log 2>&1 < /dev/null || echo "FAILED $a $h $s"; n=$((n+1)); done; done; echo "$a$Z: $n takes, $(( $(date +%s)-t0 )) s, $(nvidia-smi --query-gpu=temperature.gpu --format=csv,noheader) C, $(date +%H:%M)"; done

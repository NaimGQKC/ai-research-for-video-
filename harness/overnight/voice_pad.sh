# Voice trial 7c (doc 58): convert with 0.5 s silence in front, cut off afterwards.   voice_pad.sh FROMARM TOARM SAMPLE SEED...
. C:/Users/anaim/ai-video-work/env.sh; D=$W/voice; X=$D/bin/cuda/audiocpp_cli.exe; O=$D/t7; F=$1; A=$2; N=$3; shift 3; n=0; t0=$(date +%s); mkdir -p $O/tmp
for s in "$@"; do for h in surprise worry excited; do o=$O/${A}_${h}_$s.wav; [ -s $o ] && continue; p=$O/tmp/in_$s.wav; q=$O/tmp/out_$s.wav
ffmpeg -v error -y -i $O/${F}_${h}_$s.wav -af "adelay=500:all=1,apad=pad_dur=0.3" $p < /dev/null
"$X" --task vc --family cosyvoice3 --model $D/models/cosyvoice3-q8_0.gguf --backend cuda --audio $p --voice-ref $D/ref/$N.wav --seed $s --out $q > ${o%.wav}.log 2>&1 < /dev/null || echo "FAILED $h $s"
ffmpeg -v error -y -ss 0.42 -i $q -af "afade=t=in:d=0.03" $o < /dev/null; rm -f $p $q; n=$((n+1)); done; done; echo "$A: $n takes, $(( $(date +%s)-t0 )) s, $(date +%H:%M)"

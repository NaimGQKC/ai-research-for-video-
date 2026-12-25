# Voice memory (doc 58, note after trial 12): one take per setting, highest graphics memory of the whole card, sound compared with the plain run.   voice_mem.sh SCRIPT SEED "NAME|OPTIONS" ...
. C:/Users/anaim/ai-video-work/env.sh; D=$W/voice; O=$D/mem; mkdir -p $O; H=$1; S=$2; shift 2; declare -A T; . $R/harness/overnight/voice_new_texts.sh; TX="$(cat $D/ref/me_both.txt)"
for a in "$@"; do n=${a%%|*}; nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits -lms 50 > $O/$n.txt & M=$!; t=$(date +%s%N)
"$D/bin/cuda/audiocpp_cli.exe" --task clon --family qwen3_tts --model $D/models/qwen3-tts-q6k.gguf --backend cuda --text "${T[$H]}" --voice-ref $D/ref/me_both.wav --reference-text "$TX" --language English --seed $S ${a#*|} --out $O/$n.wav > $O/$n.log 2>&1 < /dev/null; e=$?
kill $M; echo "$n exit $e: $(( ($(date +%s%N)-t)/100000000 ))/10 s, card before $(head -1 $O/$n.txt), highest $(sort -n $O/$n.txt | tail -1) MB"; [ $e = 0 ] || grep -v ggml_cuda $O/$n.log | tail -1 | cut -c1-250; sleep 1; done
$P - $O "$@" <<'E'
import sys,wave,numpy as np
def rd(n):
    w=wave.open(f"{sys.argv[1]}/{n}.wav");return np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(float)
N=[a.split("|")[0] for a in sys.argv[2:]];b=rd(N[0])
for n in N[1:]:
    try:x=rd(n)
    except Exception as e:print(n,"no sound",e);continue
    k=min(len(x),len(b));d=x[:k]-b[:k];print(f"{n}: length {len(x)/24000:.2f} s against {len(b)/24000:.2f}, difference {10*np.log10((d@d+1e-9)/(b[:k]@b[:k])):.0f} dB, same wave {np.corrcoef(x[:k],b[:k])[0,1]:.5f}")
E

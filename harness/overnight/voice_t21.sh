# Trial 21 (doc 64): short against long sample, Qwen 6 bits, six lines, three seeds.  out: $W/voice/t21/ARM_LINE_SEED.wav
. C:/Users/anaim/ai-video-work/env.sh; D=$W/voice; mkdir -p $D/t21; Y=C:/Users/anaim/anaconda3/envs/musetalk/python.exe
cd $R; C:/Users/anaim/anaconda3/envs/latentsync16/python.exe -u harness/eval/voice_same.py qwen cosy 2>/dev/null; $P harness/eval/voice_same_numbers.py qwen cosy > results/voice_trial20_numbers.txt 2>&1
for s in ${SEEDS:-1 2 3}; do for l in v1 v2 m1 m2 m3 m5; do for a in short long; do o=$D/t21/${a}_${l}_$s.wav; [ -s $o ] && continue
r=$($Y -c "import json;print(json.load(open('$D/same/lines.json',encoding='utf-8'))['$l'][0])" | tr -d '\r'); [ $a = long ] && r=long46; t=$($Y -c "import json,sys;sys.stdout.reconfigure(encoding='utf-8');print(json.load(open('$D/same/lines.json',encoding='utf-8'))['$l'][1])" | tr -d '\r')
"$D/bin/cuda/audiocpp_cli.exe" --task clon --family qwen3_tts --model $D/models/qwen3-tts-q6k.gguf --backend cuda --text "$t" --voice-ref $D/ref/$r.wav --reference-text "$(cat $D/ref/$r.txt)" --language English --seed $s --mode streaming --request-option stream_chunk_policy=fixed --request-option stream_frames_per_event=12 --session-option qwen3_tts.stream_decoder=stateful --out $o > ${o%.wav}.log 2>&1 < /dev/null || { echo "FAILED $a $l $s"; grep -v ggml_cuda ${o%.wav}.log | tail -2 | cut -c1-300; exit 1; }
done; done; echo "seed $s done $(date +%H:%M), $(nvidia-smi --query-gpu=memory.used,temperature.gpu --format=csv,noheader)"; done
$Y - <<'P'
import json,wave,numpy as np
D="C:/Users/anaim/ai-video-work/voice/";L=list(json.load(open(D+"same/lines.json",encoding="utf-8")))
def dur(f):   # first to last loud 10 ms, limit 18 dB under the loud parts
    w=wave.open(f);y=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(float);n=w.getframerate()//100;k=len(y)//n;r=np.convolve(np.sqrt((y[:k*n].reshape(k,n)**2).mean(1)),np.ones(3)/3,"same");i=np.where(r>.12*np.quantile(r,.95))[0];return (i[-1]-i[0])/100
import glob;S=sorted({f[:-4].split("_")[-1] for f in glob.glob(D+"t21/long_*.wav")});Z={a:np.array([np.mean([dur(D+f"same/{l}.wav")/dur(D+f"t21/{a}_{l}_{s}.wav") for s in S]) for l in L]) for a in("short","long")}
print("times faster than real, mean of seeds",S);[print(a,dict(zip(L,z.round(2))),"mean",z.mean().round(3)) for a,z in Z.items()]
e={a:abs(z-1) for a,z in Z.items()};print("closer to 1 with long:",int((e["long"]<e["short"]).sum()),"of",len(L),"; mean distance from 1:",{a:round(float(abs(z.mean()-1)),3) for a,z in Z.items()})
P

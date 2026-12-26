# Trial 20 (doc 64): the two new systems.  bash voice_t20b.sh "LINES or empty" SEED1 SEED2 SYSTEM ...   one after the other on the card, with the highest graphics memory of each
. C:/Users/anaim/ai-video-work/env.sh; export PYTHONUTF8=1; PY=C:/Users/anaim/anaconda3/envs/latentsync16/python.exe; L=$1; A=$2; B=$3; shift 3
for s in "$@"; do
  nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits -lms 500 > $W/voice/mem_$s.txt & M=$!
  $PY -W ignore $R/harness/eval/voice_same.py $s ${L:+--lines $L} --seeds $A $B < /dev/null 2>&1 | grep -vE 'FutureWarning|torch.load'
  kill $M; echo "$s: highest graphics memory $(sort -n $W/voice/mem_$s.txt | tail -1) MiB, lowest $(sort -n $W/voice/mem_$s.txt | head -1)"
done

# Slim voice program (processor only): time and ordinary memory over time.   voice_ram.sh SCRIPT SEED "NAME|OPTIONS" ...
. C:/Users/anaim/ai-video-work/env.sh; D=$W/voice; O=$D/mem; mkdir -p $O; H=$1; S=$2; shift 2; declare -A T; . $R/harness/overnight/voice_new_texts.sh; export TEXT="${T[$H]}" TX="$(cat $D/ref/me_both.txt)" S; $P - "$@" <<'E'
import os,shlex,subprocess,sys,time,psutil
D="C:/Users/anaim/ai-video-work/voice/"
for a in sys.argv[1:]:
    n,o=a.split("|");t=time.time();c=[D+"bin/slim/audiocpp_cli.exe","--task","clon","--family","qwen3_tts","--model",D+"models/qwen3-tts-q6k.gguf","--backend","cpu","--threads","8","--text",os.environ["TEXT"],"--voice-ref",D+"ref/me_both.wav","--reference-text",os.environ["TX"],"--language","English","--seed",os.environ["S"],"--out",f"{D}mem/{n}.wav"]+shlex.split(o)
    p=subprocess.Popen(c,stdin=subprocess.DEVNULL,stdout=open(f"{D}mem/{n}.log","w"),stderr=subprocess.STDOUT);q=psutil.Process(p.pid);M=[]
    while p.poll() is None:
        try:m=q.memory_info();M.append((m.rss/1e9,m.private/1e9))
        except psutil.Error:pass
        time.sleep(.25)
    k=max(1,len(M)//14);print(f"{n} exit {p.returncode}: {time.time()-t:.0f} s, highest in use {max(m[0] for m in M):.2f} GB, own {max(m[1] for m in M):.2f} GB | own over time",*[f"{m[1]:.1f}" for m in M[::k]],flush=True)
E

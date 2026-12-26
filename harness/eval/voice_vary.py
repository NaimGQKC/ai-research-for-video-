"""Trial 24 (doc 64): how different are several takes of one hook?  voice_vary.py make TEXTS.json (latentsync16 python, graphics card)  |  voice_vary.py numbers TEXTS.json (musetalk python)
Arms: both = standard sample, lively = only the lively part of it, cosy = CosyVoice with the standard sample; seeds 1 to 4; every take kept"""
import json, os, subprocess, sys, time
R = "C:/Users/anaim/ai-research-for-video-/harness/"; D = "C:/Users/anaim/ai-video-work/voice/"; sys.path[:0] = [R + "eval", R + "product"]; T = json.load(open(sys.argv[2], encoding="utf-8")); O = D + "t24/"; os.makedirs(O, exist_ok=True)
Q = ["--family", "qwen3_tts", "--model", D + "models/qwen3-tts-q6k.gguf", "--language", "English", "--mode", "streaming", "--request-option", "stream_chunk_policy=fixed", "--request-option", "stream_frames_per_event=12", "--session-option", "qwen3_tts.stream_decoder=stateful"]
ARM = dict(both=("me_both", Q), lively=("me_lively", Q), cosy=("me_both", ["--family", "cosyvoice3", "--model", D + "models/cosyvoice3-q8_0.gguf", "--request-option", "template_name=zero_shot"]))
if sys.argv[1] == "make":
    import voice_take as V; K = V.Check(); log = open(O + "words.csv", "a", encoding="utf-8")
    for a, (ref, opt) in ARM.items():
        for n, text in T.items():
            for k in range(1, 5):
                o = O + f"{a}_{n}_{k}.wav"
                if os.path.exists(o): continue
                t = time.time(); subprocess.run([D + "bin/cuda/audiocpp_cli.exe", "--task", "clon", "--backend", "cuda", "--text", text, "--voice-ref", D + f"ref/{ref}.wav", "--reference-text", open(D + f"ref/{ref}.txt", encoding="utf-8").read().strip(), *opt, *(["--request-option", f"seed={k}"] if a == "cosy" else ["--seed", str(k)]), "--out", o], check=True, stdin=subprocess.DEVNULL, capture_output=True, timeout=300)
                V.fade(o); ok, like, h = K(o, text); print(a, n, k, f"{time.time() - t:.0f} s", "right" if ok else "WRONG: " + h, f"{like:.2f}", flush=True); log.write(f"{a},{n},{k},{int(ok)},{like:.3f}\n"); log.flush()
else:
    import numpy as np, librosa; from concurrent.futures import ProcessPoolExecutor
    def one(f):
        y, s = librosa.load(f, sr=16000); r = librosa.feature.rms(y=y, frame_length=640, hop_length=160)[0]; i = np.where(r > .12 * np.quantile(r, .95))[0]; y = y[i[0] * 160:(i[-1] + 1) * 160]
        f0, v, _ = librosa.pyin(y, fmin=65, fmax=350, sr=s, hop_length=160, frame_length=1024); z = 12 * np.log2(f0[v] / 100); return len(y) / s, np.median(z), np.quantile(z, .9) - np.quantile(z, .1)
    F = [(a, n, k) for a in ARM for n in T for k in range(1, 5)]
    if __name__ == "__main__":
        with ProcessPoolExecutor(4) as ex: Z = list(ex.map(one, [O + f"{a}_{n}_{k}.wav" for a, n, k in F]))
        W = {tuple(l.split(",")[:3]): l.strip().split(",")[3:] for l in open(O + "words.csv")}
        print("arm    hook seed  seconds  pitch st  pitch movement st  words  likeness")
        for f, z in zip(F, Z): w = W[(f[0], f[1], str(f[2]))]; print(f"{f[0]:6} {f[1]:4} {f[2]}     {z[0]:.2f}     {z[1]:+.1f}      {z[2]:.1f}               {'right' if w[0] == '1' else 'WRONG'}  {w[1]}")

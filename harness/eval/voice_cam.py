"""Second voice judge (doc 58): CAM++ speaker recogniser from the CosyVoice3 file.  voice_cam.py [WAV...]  run with the latentsync16 python (onnxruntime).  Prints cosine to the owner's real recording."""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/product"); import tv_paths
import glob, os, subprocess, sys, numpy as np, onnxruntime as ort
V = tv_paths.WORK + "voice/"; so = ort.SessionOptions(); so.intra_op_num_threads = 4; N = ort.InferenceSession(V + "models/campplus.onnx", so, providers=["CPUExecutionProvider"])
def bank():
    m = lambda f: 1127 * np.log(1 + f / 700); lo, hi = m(20), m(8000); d = (hi - lo) / 81; f = m(np.arange(256) * 16000 / 512); B = np.zeros((80, 257))
    for i in range(80): l = lo + i * d; B[i, :256] = np.clip(np.minimum((f - l) / d, (l + 2 * d - f) / d), 0, None)
    return B
B = bank(); PW = (.5 - .5 * np.cos(2 * np.pi * np.arange(400) / 399)) ** .85
def fbank(y):   # Kaldi filter bank, no dither
    k = 1 + (len(y) - 400) // 160; x = y[np.arange(400)[None] + 160 * np.arange(k)[:, None]].astype(np.float64); x -= x.mean(1, keepdims=True); x = np.concatenate([x[:, :1] * .03, x[:, 1:] - .97 * x[:, :-1]], 1) * PW
    return np.log(np.maximum((np.abs(np.fft.rfft(x, 512)) ** 2) @ B.T, np.finfo(np.float32).eps)).astype(np.float32)
def embed(y): f = fbank(y); e = N.run(None, {N.get_inputs()[0].name: (f - f.mean(0))[None]})[0].ravel(); return e / np.linalg.norm(e)
def wav(p):   # time limit and retry: on 2026-12-25 one ffmpeg hung for 20 minutes on a file that is fine
    for k in range(3):
        try: return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], stdout=subprocess.PIPE, stdin=subprocess.DEVNULL, check=True, timeout=30).stdout, np.int16).astype(np.float32) / 32768
        except subprocess.TimeoutExpired: print("ffmpeg hung, again:", p, flush=True)
    raise RuntimeError("ffmpeg hung three times on " + p)
def parts(y, n=8 * 16000): return [embed(y[i:i + n]) for i in range(0, len(y) - n + 1, n)]
def mean(P): m = np.mean(P, 0); return m / np.linalg.norm(m)
if __name__ == "__main__":
    P = parts(wav(V + "ref/full24.wav")); m = mean(P)
    if sys.argv[1:2] == ["--dir"]:   # all takes of a trial -> cam.csv, against the whole recording and against the part no sample was cut from
        from concurrent.futures import ThreadPoolExecutor
        o = embed(wav(V + "ref/outside.wav")); F = sorted(glob.glob(f"{V}{sys.argv[2]}/*_[0-9]*.wav"))
        with ThreadPoolExecutor(2) as ex: E = list(ex.map(lambda f: embed(wav(f)), F))
        open(f"{V}{sys.argv[2]}/cam.csv", "w").write("file,cam,cam_out\n" + "".join(f"{os.path.basename(f)},{float(e @ m):.4f},{float(e @ o):.4f}\n" for f, e in zip(F, E))); print("outside part against the whole", round(float(o @ m), 3), len(F), "takes"); sys.exit()
    if sys.argv[1:]: [print(f"{float(embed(wav(p)) @ m):.3f} {p}") for p in sys.argv[1:]]; sys.exit()
    print("real, each 8 s against the other parts:", " ".join(f"{float(e @ mean(P[:i] + P[i + 1:])):.3f}" for i, e in enumerate(P)))
    print("other people:", " ".join(f"{os.path.basename(f)[4:-4]} {float(embed(wav(f)) @ m):.3f}" for f in sorted(glob.glob(tv_paths.WORK + "p32/in/n38_*_0.wav"))))
    good = ["ref_calm_11", "take_calm_13", "take_calm_14", "take_calm_17", "take_calm_18", "hook_worry_24"]; bad = ["ref_calm_12", "take_calm_15", "take_calm_16", "hook_excited_22", "hook_excited_24", "hook_surprise_21", "hook_surprise_24", "hook_worry_22"]
    S = {k: float(embed(wav(f"{V}out/{k}.wav")) @ m) for k in good + bad}
    for k in sorted(S, key=S.get, reverse=True): print(f"{S[k]:.3f} {'good' if k in good else 'NOT '} {k}")
    r = lambda g, b: (sum(S[a] > S[z] for a in g for z in b), len(g) * len(b)); print("right order, all:", r(good, bad), "calm script only:", r(good[:5], bad[:3]))

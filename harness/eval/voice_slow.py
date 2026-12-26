"""Trial 19 (doc 58): takes slowed in time, same pitch.  voice_slow.py DIR FACTOR ...   latentsync16 python, processor only; words with the 8-bit checker, voice with CAM++"""
import glob, os, re, subprocess, sys, numpy as np, torch
R = "C:/Users/anaim/ai-research-for-video-/harness/"; W = "C:/Users/anaim/ai-video-work/"; D = W + "voice/"; sys.path[:0] = [R + "eval", R + "product"]
import voice_take as V, voice_cam as C; torch.set_num_threads(4); K = V.Check(); T = {}
for f in ("voice_new_texts.sh", "voice_arms_ref.sh"): T.update(re.findall(r'T\[(\w+)\]="(.*?)"', open(R + "overnight/" + f, encoding="utf-8").read()))
d = sys.argv[1]; F = sorted(glob.glob(f"{D}{d}/q6BT_[a-z]*_[0-9]*.wav")); os.makedirs(f"{D}{d}/slow", exist_ok=True); g = np.random.default_rng(0); out = {}
for x in ["1"] + sys.argv[2:]:
    O = []
    for f in F:
        s = f if x == "1" else f"{D}{d}/slow/S{x}_{os.path.basename(f)}"
        if x != "1": subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", f, "-af", f"atempo={1 / float(x):.5f}", s], check=True, stdin=subprocess.DEVNULL, timeout=30)
        ok, like, h = K(s, T[os.path.basename(f).split("_")[1]]); O.append((ok, like)); 
        if not ok: print("  wrong", x, os.path.basename(f), h[:150], flush=True)
    out[x] = O; q = np.array([o[1] for o in O]); e = q - np.array([o[1] for o in out["1"]]); b = e[g.integers(0, len(e), (10000, len(e)))].mean(1)
    print(f"{d} x{x}: words right {sum(o[0] for o in O)} of {len(O)}, like {q.mean():.3f} (lowest {q.min():.2f}), against unslowed {e.mean():+.3f} ({np.quantile(b, .025):+.3f} to {np.quantile(b, .975):+.3f})", flush=True)

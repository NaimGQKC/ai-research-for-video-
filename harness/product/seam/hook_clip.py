"""New words in the owner's copied voice on the owner's own video.  hook_clip.py cfg LIST NAME=WAV@FROM ...   |  hook_clip.py paste NAME=WAV@FROM ...     (FROM = first frame of me45; run with the small file, 7 passes; private, stays on the laptop)"""
import json, os, subprocess, sys
import cv2, numpy as np
import p32_render as p
from lab import load, mouth_box
W = p.W; I = "me45"; z = np.load(f"{p.DUMP}/{I}.npz"); LM = z["real_lm"]; N = len(z["res"]); cmd = sys.argv[1]; J = [(x.split("=")[0], *x.split("=")[1].rsplit("@", 1)) for x in sys.argv[3 if cmd == "cfg" else 2:]]; out = []
for name, wav, a in J:
    a = int(a); v, w = W + f"long/hook_{name}_in.mp4", W + f"long/hook_{name}_in.wav"
    if cmd == "cfg":
        subprocess.run([p.FF, "-y", "-v", "error", "-i", wav, "-af", "loudnorm=I=-16:TP=-1.5,adelay=120:all=1,apad=pad_dur=0.4", "-ac", "1", "-ar", "16000", w], check=True); d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", w], capture_output=True, text=True).stdout); n = int(d * 25); b = a + n; assert b <= N, (name, b, N)
        L = LM.astype(float)[:, 48:68]; g = np.linalg.norm(L[:, 13:16] - L[:, [19, 18, 17]], axis=2).mean(1) / np.linalg.norm(L[:, 0] - L[:, 6], axis=1); g = g[a:b]; ok = np.where(g >= np.quantile(g, .8))[0]; far = lambda k: (lambda f: int(f[np.argmin(abs(f - k))]) if len(f) else int(ok[np.argmax(abs(ok - k))]))(ok[abs(ok - k) >= 15])
        subprocess.run([p.FF, "-y", "-v", "error", "-i", str(z["video"]), "-vf", f"select=between(n\\,{a}\\,{b - 1}),setpts=N/25/TB", "-an", "-r", "25", "-c:v", "libx264", "-crf", "8", "-pix_fmt", "yuv420p", v], check=True); assert int(cv2.VideoCapture(v).get(7)) == n
        out.append(dict(steps=7, plan={"ts": [999, 795, 645, 500, 343, 173, 24], "solver": "dpm"}, guidance=1.5, seq_cfg=True, vae_slicing=True, frames=16, cache_face=True, mask_paste=True, hq_encode=True, skip_done=True, video=v, audio=w, ref_map=[far(k) for k in range(n)], windows="shift", name=f"hook_{name}")); print(name, n, "frames from", a)
    else:
        r = np.load(W + f"runs/hook_{name}/raw.npz"); F, M = r["faces"], r["mats"]; c = cv2.VideoCapture(v); print(name, "made", len(F), "clip", int(c.get(7))); n = min(len(F), int(c.get(7))); src = [c.read()[1] for _ in range(n)]; D = dict(frames=src, res=np.zeros(n), real_lm=LM[a:a + n]); H, w0 = src[0].shape[:2]
        o = np.load; np.load = lambda *_, **__: {"faces": F, "mats": M}; V = p.render_ls(D, "x", "x", face=True); np.load = o; s = W + f"long/hook_{name}_snd.wav"
        subprocess.run([p.FF, "-y", "-v", "error", "-i", wav, "-af", "loudnorm=I=-16:TP=-1.5,adelay=120:all=1,apad=pad_dur=0.4", "-ar", "48000", "-t", str(n / 25), s], check=True); p.write(W + f"long/hook_{name}.mp4", V, (w0, H), s, 17); k = np.linspace(3, n - 4, 6).astype(int); cv2.imwrite(W + f"long/hook_{name}.png", np.vstack([np.hstack([cv2.resize(f[q], (300, int(300 * H / w0))) for q in k]) for f in (src, V)])); print("CLIP", name, n)
if cmd == "cfg": json.dump(out, open(W + f"p31/{sys.argv[2]}.json", "w"))

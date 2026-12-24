"""One person's own clip.  me_clip.py cfg|paste ID NAME FROM TO   (frames)  -> run me_NAME, then long/me_NAME.mp4 with the original sound quality, plus a sheet of stills"""
import json, os, subprocess, sys
import cv2, numpy as np
import p32_render as p
from lab import load, mouth_box
cmd, i, name = sys.argv[1:4]; W = p.W; a, b = int(sys.argv[4]), int(sys.argv[5]); z = np.load(f"{p.DUMP}/{i}.npz"); N = len(z["res"]); b = min(b, N); n = b - a; v, w = W + f"long/me_{name}_in.mp4", W + f"long/me_{name}_in.wav"
if cmd == "cfg":
    L = z["real_lm"].astype(float)[:, 48:68]; g = np.linalg.norm(L[:, 13:16] - L[:, [19, 18, 17]], axis=2).mean(1) / np.linalg.norm(L[:, 0] - L[:, 6], axis=1); g = g[a:b]; ok = np.where(g >= np.quantile(g, .8))[0]; far = lambda k: (lambda f: int(f[np.argmin(abs(f - k))]) if len(f) else int(ok[np.argmax(abs(ok - k))]))(ok[abs(ok - k) >= 15])
    subprocess.run([p.FF, "-y", "-v", "error", "-i", str(z["video"]), "-vf", f"select=between(n\\,{a}\\,{b - 1}),setpts=N/25/TB", "-an", "-r", "25", "-c:v", "libx264", "-crf", "8", "-pix_fmt", "yuv420p", v], check=True); subprocess.run([p.FF, "-y", "-v", "error", "-ss", str(a / 25), "-i", W + f"p32/in/{i}.wav", "-t", str(n / 25), w], check=True); assert int(cv2.VideoCapture(v).get(7)) == n
    json.dump([dict(steps=20, guidance=1.5, seq_cfg=True, vae_slicing=True, frames=16, cache_face=True, mask_paste=True, hq_encode=True, skip_done=True, video=v, audio=w, ref_map=[far(k) for k in range(n)], windows="shift", name=f"me_{name}")], open(W + f"p31/me_{name}.json", "w")); print("frames", n, "of", N)
else:
    r = np.load(W + f"runs/me_{name}/raw.npz"); F, M = r["faces"], r["mats"]; c = cv2.VideoCapture(v); src = [c.read()[1] for _ in range(n)]; D = dict(frames=src, res=np.zeros(n), real_lm=z["real_lm"][a:b])
    H, w0 = src[0].shape[:2]; o = np.load; np.load = lambda *_, **__: {"faces": F, "mats": M}; V = p.render_ls(D, "x", "x", face=True); np.load = o; snd = W + "me/voice.m4a"; snd2 = W + f"long/me_{name}_snd.wav"
    subprocess.run([p.FF, "-y", "-v", "error", "-ss", str(a / 25), "-i", snd if i.startswith("me") and os.path.exists(snd) else w, "-t", str(n / 25), "-ar", "48000", snd2], check=True); p.write(W + f"long/me_{name}.mp4", V, (w0, H), snd2, 17)
    L = z["real_lm"][a:b].astype(float); x1, y1 = L[:, :, 0].min(1).astype(int), L[:, 27, 1].astype(int); S = int(np.median(L[:, :, 0].max(1) - L[:, :, 0].min(1)) * 1.05); R = []; q = np.linspace(3, n - 4, 24).astype(int)
    for k0 in range(3): R += [np.hstack([cv2.resize(cv2.copyMakeBorder(f[k], 0, 400, 0, 400, cv2.BORDER_REPLICATE)[max(0, y1[k]):max(0, y1[k]) + S, max(0, x1[k]):max(0, x1[k]) + S], (240, 240)) for k in q[k0 * 8:k0 * 8 + 8]]) for f in (src, V)]
    cv2.imwrite(W + f"long/me_{name}.png", np.vstack(R)); print("CLIP DONE", n, os.path.getsize(W + f"long/me_{name}.mp4") / 2 ** 20)

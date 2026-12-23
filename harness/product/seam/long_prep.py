"""Rehearsal of a long clip, CPU helpers.  long_prep.py cfg ID  -> writes p31/ID.json for LatentSync (mix, last 35 %)   |   long_prep.py paste ID -> final video + strip of stills"""
import json, os, subprocess, sys
import cv2, numpy as np
import p32_render as p
from lab import load, mouth_box
cmd, i = sys.argv[1:3]; W = p.W
if cmd == "cfg":
    z = np.load(f"{p.DUMP}/{i}.npz"); L = z["real_lm"].astype(float)[:, 48:68]; n = len(z["res"]); b = json.load(open(W + "p31/p35.json"))[0]
    gap = np.linalg.norm(L[:, 13:16] - L[:, [19, 18, 17]], axis=2).mean(1) / np.linalg.norm(L[:, 0] - L[:, 6], axis=1); ok = np.where(gap <= np.quantile(gap, .2))[0]
    v, a = W + f"long/cut_{i}.mp4", W + f"long/cut_{i}.wav"   # MuseTalk can give a frame less than the video has: cut picture and sound to the frames it made
    subprocess.run([p.FF, "-y", "-v", "error", "-i", str(z["video"]), "-frames:v", str(n), "-an", "-c:v", "libx264", "-crf", "8", "-pix_fmt", "yuv420p", "-threads", "6", v], check=True)
    subprocess.run([p.FF, "-y", "-v", "error", "-i", W + f"p32/in/{i}.wav", "-t", str(n / 25), a], check=True); assert int(cv2.VideoCapture(v).get(7)) == n
    json.dump([dict(b, name=f"p35_mix_{i}", video=v, audio=a, init=W + f"p34/draft_{i}.mp4", ref_map=[int(ok[np.argmin(abs(ok - k))]) for k in range(n)], strength=.35, skip_done=True)], open(W + f"p31/{i}.json", "w")); print("frames", n)
else:
    D = load(p.DUMP, i); n = len(D["res"]); V = p.render_ls(D, i, "p35_mix"); H, w = D["frames"][0].shape[:2]; os.makedirs(W + "long", exist_ok=True); p.write(W + f"long/{i}.mp4", V, (w, H), W + f"long/cut_{i}.wav", 17); x1, y1, x2, y2 = mouth_box(D); R = []
    q = np.linspace(5, n - 6, 32).astype(int)
    for r in range(4): R += [np.hstack([cv2.resize(v[k][y1 - 60:y2 + 40, x1 - 40:x2 + 40], (240, 200)) for k in q[r * 8:r * 8 + 8]]) for v in (D["frames"], V)]
    cv2.imwrite(W + f"long/{i}.png", np.vstack(R)); print("LONG DONE", n)

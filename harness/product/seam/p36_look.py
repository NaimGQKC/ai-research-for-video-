"""P36 exploration: stills (real, draft, mix, LatentSync, lips-only) and 640-px videos for the lip and sync scores.  p36_look.py RUNTAG ID"""
import os, sys
import cv2, numpy as np
import p32_render as p
from lab import load, mouth_box
tag, i = sys.argv[1:3]; D = load(p.DUMP, i); n = len(D["res"]); c = cv2.VideoCapture(p.W + f"p34/draft_{i}.mp4"); O = p.W + "p36"; os.makedirs(O + "/vid", exist_ok=True); has = lambda r: os.path.exists(p.W + f"runs/{r}_{i}/raw.npz")
V = {"source": D["frames"], "draft": [c.read()[1] for _ in range(n)], "mix": p.render_ls(D, i, "p35_mix" if has("p35_mix") else "p34_s35"), "ls": p.render_ls(D, i, "p32_ls" if has("p32_ls") else "p34_ls"), tag: p.render_ls(D, i, os.environ.get("RUNPRE", "p36_") + tag)}
wav = next(q for q in (p.W + f"p32/in/{i}.wav", p.W + f"p31/in/{i}.wav") if os.path.exists(q)); H, w0 = D["frames"][0].shape[:2]; h = int(round(H * 640 / w0 / 2) * 2)
for a, v in V.items(): p.write(f"{O}/vid/{a}_{i}.mp4", (cv2.resize(x, (640, h), interpolation=cv2.INTER_AREA) for x in v), (640, h), wav, 14)
x1, y1, x2, y2 = mouth_box(D); q = np.linspace(6, n - 6, 7).astype(int); R = []
for a, v in V.items(): t = [cv2.resize(v[k][y1 - 25:y2 + 15, x1:x2], (270, 230), interpolation=cv2.INTER_CUBIC) for k in q]; cv2.putText(t[0], a, (5, 18), 0, .55, (255, 255, 255), 2); R.append(np.hstack(t))
cv2.imwrite(f"{O}/{tag}_{i}.png", np.vstack(R)); print("LOOK", i, flush=True)

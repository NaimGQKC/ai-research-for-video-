"""P33 held-out (CPU): python p33_render.py ID...   writes 640-px auto_ videos (same encoding as P32) and prints the line strength of real footage, pk and auto."""
import sys, cv2, numpy as np
import p32_render as p, fit_lips as f
from lab import load
for i in sys.argv[1:]:
    D = load(p.DUMP, i); V = {"pk": f.render(D, "pk"), "auto": f.render(D, "auto")}; sc = [(b[2] - b[0]) / 256 for b in D["boxes"]]; H, w = D["frames"][0].shape[:2]; h = int(round(H * 640 / w / 2) * 2)
    for a, v, L in (("real", D["frames"], D["real_lm"]), ("pk", V["pk"], D["glm"]), ("auto", V["auto"], D["glm"])): print("RIM %s,%s,%.3f" % (i, a, np.mean([f.rim(v[k], L[k][48:60].astype(float), sc[k]) for k in range(len(sc))])), flush=True)
    p.write(p.W + f"p33/vid/auto_{i}.mp4", (cv2.resize(x, (640, h), interpolation=cv2.INTER_AREA) for x in V["auto"]), (640, h), p.W + f"p32/in/{i}.wav", 14); print("RENDERED", i, flush=True)

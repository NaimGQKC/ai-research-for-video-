"""P40 (CPU): 640-px videos for the scores and stills.  p40_render.py ID..."""
import os, sys
import cv2, numpy as np
import p32_render as p
from lab import load, mouth_box
O = p.W + os.environ.get("P40_OUT", "p40"); ARMS = [a.split("=") for a in os.environ.get("P40_ARMS", "ls=p38_ls,far=p40_far").split(",")]; os.makedirs(O + "/vid", exist_ok=True)
for i in sys.argv[1:]:
    D = load(p.DUMP, i); n = len(D["res"]); V = {"source": D["frames"], **{a: p.render_ls(D, i, r) for a, r in ARMS}}; H, w0 = D["frames"][0].shape[:2]; h = int(round(H * 640 / w0 / 2) * 2)
    for a, v in V.items(): p.write(f"{O}/vid/{a}_{i}.mp4", (cv2.resize(x, (640, h), interpolation=cv2.INTER_AREA) for x in v), (640, h), next(q for q in (p.W + f"{d}/in/{i}.wav" for d in ("p32", "p31")) if os.path.exists(q)), 14)
    x1, y1, x2, y2 = mouth_box(D); R = []
    for a, v in V.items(): t = [cv2.resize(v[k][y1 - 25:y2 + 15, x1:x2], (270, 230), interpolation=cv2.INTER_CUBIC) for k in np.linspace(6, n - 6, 7).astype(int)]; cv2.putText(t[0], f"{a} {i}", (5, 18), 0, .5, (255, 255, 255), 2); R.append(np.hstack(t))
    cv2.imwrite(f"{O}/still_{i}.png", np.vstack(R)); print("RENDERED", i, flush=True)

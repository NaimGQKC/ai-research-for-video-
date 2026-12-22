"""P31 side-by-side stills for one clip: original | ours (package, cached) | each LatentSync run found.   python p31_compare.py ID OUTDIR"""
import os, sys
import cv2, numpy as np
sys.path.insert(0, "C:/Users/anaim/ai-research-for-video-/harness/product/seam")
import lab
from package import render_pk
cv2.setNumThreads(2); W = "C:/Users/anaim/ai-video-work/"; i, out = sys.argv[1:3]; ks = (8, 24, 40, 56)
D = lab.load(W + "seam/dump", i); x1, y1, x2, y2 = lab.mouth_box(D); cache = f"{out}/ours_{i}.npz"
cut = lambda f: cv2.resize(f[y1:y2, x1:x2], (480, 342), interpolation=cv2.INTER_CUBIC)
if not os.path.exists(cache): np.savez(cache, ours=np.stack([f[y1:y2, x1:x2] for f in render_pk(D)]))
ours = np.load(cache)["ours"]; V = {"original": [cut(D["frames"][k]) for k in ks], "ours": [cv2.resize(ours[k], (480, 342), interpolation=cv2.INTER_CUBIC) for k in ks]}
for s in (5, 20):
    p = W + f"runs/p31_st{s}_{i}/out.mp4"
    if os.path.exists(p):
        c = cv2.VideoCapture(p); fr = []
        while True:
            ok, f = c.read()
            if not ok: break
            fr.append(f)
        V[f"LatentSync {s}"] = [cut(fr[min(k, len(fr) - 1)]) for k in ks]
for n, v in V.items():
    for t, k in zip(v, ks): cv2.putText(t, f"{n} {i} f{k}", (6, 18), 0, .5, (255, 255, 255), 3); cv2.putText(t, f"{n} {i} f{k}", (6, 18), 0, .5, (0, 0, 0), 1)
cv2.imwrite(f"{out}/{i}.png", np.vstack([np.hstack([v[q] for v in V.values()]) for q in range(len(ks))])); print(i, list(V))

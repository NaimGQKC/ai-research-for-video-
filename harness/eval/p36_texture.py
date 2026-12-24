"""P36: detail left around the lips (share of real), same ruler as p35_texture.py, read from the p36_look crops' full-size sources.  p36_texture.py RUNTAG ID..."""
import os, sys; sys.path.insert(0, "C:/Users/anaim/ai-research-for-video-/harness/product/seam")
import cv2, numpy as np
import p32_render as p
from lab import load
tag = sys.argv[1]; has = lambda r, i: os.path.exists(p.W + f"runs/{r}_{i}/raw.npz")
def hp(f, s): g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32); return np.abs(cv2.GaussianBlur(g, (0, 0), .8 * s) - cv2.GaussianBlur(g, (0, 0), 2.5 * s))
for i in sys.argv[2:]:
    D = load(p.DUMP, i); n = len(D["res"]); R = {}; I = list(range(2, n, 6)); runs = {"mix": "p35_mix" if has("p35_mix", i) else "p34_s35", "ls": "p32_ls" if has("p32_ls", i) else "p34_ls", tag: os.environ.get("RUNPRE", "p36_") + tag}; runs = {a: ("p38_ls" if a == "ls" and has("p38_ls", i) else r) for a, r in runs.items()}; runs = {a: r for a, r in runs.items() if has(r, i)}
    E = dict(D, res=D["res"][I], frames=[D["frames"][k] for k in I]); V = {}
    for a, r in runs.items():   # paste only the measured frames
        z = np.load(p.W + f"runs/{r}_{i}/raw.npz"); F, M = z["faces"][I], z["mats"][I]; o = np.load; np.load = lambda *_: {"faces": F, "mats": M}; V[a] = p.render_ls(E, i, r); np.load = o
    for j, k in enumerate(I):
        L = D["real_lm"][k].astype(float); s = (D["boxes"][k][2] - D["boxes"][k][0]) / 256; f0 = D["frames"][k]; lips = np.zeros(f0.shape[:2], np.uint8); [cv2.fillConvexPoly(lips, cv2.convexHull(q[48:68].astype(np.int32)), 1) for q in (L, D["glm"][k])]; lips = cv2.dilate(lips, np.ones((int(9 * s),) * 2, np.uint8)); h0 = hp(f0, s); H = {a: hp(v[j], s) for a, v in V.items()}
        for name, pts in (("above", L[[31, 32, 33, 34, 35, 54, 53, 52, 51, 50, 49, 48]]), ("below", L[[48, 59, 58, 57, 56, 55, 54, 10, 9, 8, 7, 6]])):
            m = np.zeros_like(lips); cv2.fillPoly(m, [pts.astype(np.int32)], 1); m = (m > 0) & (lips == 0)
            if m.sum() >= 40: [R.setdefault((a, name), []).append(x[m].mean() / h0[m].mean()) for a, x in H.items()]
    print("TEX", i, *[f"{a}_{b}={np.median(R[(a, b)]):.2f}" for b in ("above", "below") for a in V], flush=True)

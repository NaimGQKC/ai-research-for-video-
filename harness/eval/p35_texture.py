"""P35: how much fine skin/beard detail is left around the lips (share of the real frame's), for the draft, the mix and LatentSync alone.  p35_texture.py ID..."""
import sys; sys.path.insert(0, "C:/Users/anaim/ai-research-for-video-/harness/product/seam")
import cv2, numpy as np
import p32_render as p
from lab import load, mouth_box
def hp(f, s): g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32); return np.abs(cv2.GaussianBlur(g, (0, 0), .8 * s) - cv2.GaussianBlur(g, (0, 0), 2.5 * s))
for i in sys.argv[1:]:
    D = load(p.DUMP, i); n = len(D["res"]); I = range(2, n, 6); c = cv2.VideoCapture(p.W + f"p34/draft_{i}.mp4"); dr = [c.read()[1] for _ in range(n)]; V = {"draft": dr, "mix": p.render_ls(D, i, "p35_mix"), "ls": p.render_ls(D, i)}; R = {}
    for k in I:
        L = D["real_lm"][k].astype(float); s = (D["boxes"][k][2] - D["boxes"][k][0]) / 256; f0 = D["frames"][k]
        lips = np.zeros(f0.shape[:2], np.uint8); [cv2.fillConvexPoly(lips, cv2.convexHull(q[48:68].astype(np.int32)), 1) for q in (L, D["glm"][k])]; lips = cv2.dilate(lips, np.ones((int(9 * s),) * 2, np.uint8))
        for name, pts in (("above", L[[31, 32, 33, 34, 35, 54, 53, 52, 51, 50, 49, 48]]), ("below", L[[48, 59, 58, 57, 56, 55, 54, 10, 9, 8, 7, 6]])):
            m = np.zeros_like(lips); cv2.fillPoly(m, [pts.astype(np.int32)], 1); m = (m > 0) & (lips == 0)
            if m.sum() < 40: continue
            z = hp(f0, s)[m].mean(); [R.setdefault((a, name), []).append(hp(v[k], s)[m].mean() / z) for a, v in V.items()]
    print("TEX", i, *[f"{a}_{b}={np.median(R[(a, b)]):.2f}" for b in ("above", "below") for a in ("draft", "mix", "ls") if (a, b) in R], flush=True)
    x1, y1, x2, y2 = mouth_box(D); q = [int(x) for x in np.linspace(8, n - 8, 6)]
    cv2.imwrite(p.W + f"p35/tex_{i}.png", np.vstack([np.hstack([cv2.resize(v[k][y1 - 20:y2, x1:x2], (300, 250), interpolation=cv2.INTER_CUBIC) for k in q]) for v in (D["frames"], *V.values())]))

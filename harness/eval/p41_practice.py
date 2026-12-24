"""P41 practice check: gap between block borders and the rest, per arm.  p41_practice.py ARM=RUNPREFIX... -- ID...   (CPU; first arm = reference)
Same measure as p41_seams.py.  For moving borders "border" means the stock places (every 16th frame), so all arms are compared at the same frames."""
import os, sys; sys.path.insert(0, "C:/Users/anaim/ai-research-for-video-/harness/product/seam")
from concurrent.futures import ProcessPoolExecutor
import cv2, numpy as np
import p32_render as p
from lab import load
def one(j):
    a, r, i = j; f = p.W + f"runs/{r}{i}/raw.npz"
    if not os.path.exists(f): return a, i, None
    cv2.setNumThreads(1); D = load(p.DUMP, i); n = len(D["res"]); z = np.load(f); F, M = z["faces"], z["mats"]; h, w = F.shape[1:3]; m = cv2.resize(p.REGION, (w, h)); m[:int(h * .5)] = 0; m /= m.sum(); b = lambda x: cv2.GaussianBlur(x, (0, 0), w / 200); hp = lambda x: float((np.abs(x - cv2.GaussianBlur(x, (0, 0), w / 100)) * m).sum())
    g = [cv2.cvtColor(F[k], cv2.COLOR_RGB2GRAY).astype(np.float32) for k in range(n)]; s = [cv2.cvtColor(cv2.warpAffine(D["frames"][k], M[k], (w, h)), cv2.COLOR_BGR2GRAY).astype(np.float32) for k in range(n)]; d = lambda q: np.array([float((np.abs(b(q[k]) - b(q[k - 1])) * m).sum()) for k in range(1, n)])
    return a, i, (d(g), d(s), np.array([hp(x) for x in g]) / np.array([hp(x) for x in s]))
if __name__ == "__main__":
    q = sys.argv.index("--"); A = [x.split("=") for x in sys.argv[1:q]]; I = sys.argv[q + 1:]
    with ProcessPoolExecutor(5) as ex: R = {(a, i): v for a, i, v in ex.map(one, [(a, r, i) for a, r in A for i in I]) if v}
    for a, _ in A:
        G = []; X = []; J = []; T = []
        for i in I:
            if (a, i) not in R: continue
            g, s, h = R[a, i]; ref = np.median(R[A[0][0], i][0]); e = (g - s) / ref; k = np.arange(1, len(g) + 1) % 16 == 0; dh = np.abs(np.diff(h)); G.append(e[k].mean() - e[~k].mean()); X.append(np.sort(e)[-3:].mean()); J.append(dh[k].mean() - dh[~k].mean()); T.append(np.isin(np.argsort(-e)[:3] + 1, np.arange(16, 99, 16)).mean())
        print(f"{a:6} clips {len(G)} border gap {np.mean(G):+.2f} {np.round(G, 2)} | 3 biggest jumps {np.mean(X):.2f} {np.round(X, 2)} | sharpness gap {np.mean(J):+.3f} | biggest on border {np.mean(T):.2f}")

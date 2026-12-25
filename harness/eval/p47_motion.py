"""Is the made mouth softer when the head moves?  p47_motion.py RUNPREFIX ID...   (CPU)
Per frame: head speed (px of 512 per frame, from the aligned-face matrices) and fine+medium detail of the lower face, made and real. Prints Spearman links and detail (made / real) on the still and the moving third of the frames."""
import sys; sys.path.insert(0, "C:/Users/anaim/ai-research-for-video-/harness/product/seam")
from concurrent.futures import ProcessPoolExecutor
import cv2, numpy as np
import p32_render as p
from lab import load
def one(a):
    r, i = a; cv2.setNumThreads(1); D = load(p.DUMP, i); z = np.load(p.W + f"runs/{r}{i}/raw.npz"); F, M = z["faces"], z["mats"]; n = min(len(D["res"]), len(F)); M = M[:n]; h, w = F.shape[1:3]; m = cv2.resize(p.REGION, (w, h)); m[:int(h * .53)] = 0; m = m > .5; u = w / 512
    hp = lambda g: np.abs(cv2.GaussianBlur(g, (0, 0), .8 * u) - cv2.GaussianBlur(g, (0, 0), 3 * u))[m].mean(); C = np.array([cv2.invertAffineTransform(x) @ [w / 2, h * .7, 1] for x in M]); s = np.array([np.linalg.norm(x[0, :2]) for x in M]) * 512 / w; v = np.r_[0, np.linalg.norm(np.diff(C, axis=0), axis=1)] * s; v = np.maximum(v, np.r_[v[1:], 0])
    A = np.array([hp(cv2.cvtColor(F[k], cv2.COLOR_RGB2GRAY).astype(np.float32)) for k in range(n)]); B = np.array([hp(cv2.cvtColor(cv2.warpAffine(D["frames"][k], M[k], (w, h)), cv2.COLOR_BGR2GRAY).astype(np.float32)) for k in range(n)])
    rk = lambda x: np.argsort(np.argsort(x)); c = lambda x, y: np.corrcoef(rk(x), rk(y))[0, 1]; lo, hi = v <= np.percentile(v, 33), v >= np.percentile(v, 67)
    return i, np.median(v), np.percentile(v, 95), c(v, A), c(v, B), A[lo].mean() / B[lo].mean(), A[hi].mean() / B[hi].mean(), B[hi].mean() / B[lo].mean(), A[hi].mean() / A[lo].mean()
if __name__ == "__main__":
    r, *I = sys.argv[1:]; print("id | speed median, p95 | link speed-detail made, real | made/real still, moving | moving/still real, made")
    with ProcessPoolExecutor(3) as ex: R = list(ex.map(one, [(r, i) for i in I]))
    for i, *x in R: print(f"{i:20}", " ".join(f"{q:6.2f}" for q in x))
    print("MEAN".ljust(20), " ".join(f"{q:6.2f}" for q in np.mean([x[1:] for x in R], 0)))

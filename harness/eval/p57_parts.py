"""P57 read-out (doc 62): how far do runs of the owner's clip lie from the 20-pass 16-bit run?  p57_parts.py BASE RUN...  (CPU, aligned 512 crop, area below the nose)
diff = mean |run - base|, grey levels; lips = same near the mouth only; fine, medium = detail against the footage; jump = mean change of the medium detail from frame to frame, against the footage; dips = share of frames whose medium detail is under 0.6 of the footage"""
import sys; sys.path.insert(0, "C:/Users/anaim/ai-research-for-video-/harness/product/seam")
from concurrent.futures import ProcessPoolExecutor
import cv2, numpy as np
import p32_render as p
W = p.W; N = 363
def prep(r):
    cv2.setNumThreads(1); q = np.load(W + f"runs/{r}/raw.npz") if r != "footage" else np.load(W + f"runs/{sys.argv[1]}/raw.npz"); F, M = q["faces"], q["mats"]; h, w = F.shape[1:3]
    if r == "footage": c = cv2.VideoCapture(W + "long/me_me45a_in.mp4"); G = [cv2.cvtColor(cv2.warpAffine(c.read()[1], M[k], (w, h)), 6) for k in range(N)]
    else: G = [cv2.cvtColor(F[k], 7) for k in range(N)]
    return r, np.array([cv2.resize(g, (512, 512), interpolation=cv2.INTER_AREA) if w != 512 else g for g in G]), np.array([m[:, :2] @ np.eye(2) for m in M[:N]])
if __name__ == "__main__":
    A = sys.argv[1:]
    with ProcessPoolExecutor(4) as ex: X = {r: g for r, g, _ in ex.map(prep, A + ["footage"])}
    reg = cv2.resize(p.REGION, (512, 512)) > .5; reg[:270] = False; q = np.load(W + f"runs/{A[0]}/raw.npz"); s = 512 / q["faces"].shape[2]; L = np.load(p.DUMP + "/me45.npz")["real_lm"][:N].astype(float); mouth = []
    for k in range(N): l = (L[k] @ q["mats"][k][:, :2].T + q["mats"][k][:, 2]) * s; m = np.zeros((512, 512), np.uint8); cv2.fillConvexPoly(m, cv2.convexHull(l[48:68].astype(np.int32)), 1); mouth.append(cv2.dilate(m, np.ones((25, 25), np.uint8)) > 0)
    b = lambda g, a, c: np.abs(cv2.GaussianBlur(g, (0, 0), a) - cv2.GaussianBlur(g, (0, 0), c)); T = {r: np.array([[b(g.astype(np.float32), .8, 1.6)[reg].mean(), b(g.astype(np.float32), 1.6, 4)[reg].mean()] for g in x]) for r, x in X.items()}; f = T["footage"]
    for r in A:
        d = np.abs(X[r].astype(np.int16) - X[A[0]]); y = T[r] / f; print(f"{r:16s} diff {d[:, reg].mean():.2f} lips {np.mean([d[k][mouth[k]].mean() for k in range(N)]):.2f} fine {y[:, 0].mean():.3f} medium {y[:, 1].mean():.3f} jump {np.abs(np.diff(T[r][:, 1])).mean() / np.abs(np.diff(f[:, 1])).mean():.3f} dips {(y[:, 1] < .6).mean():.3f}")

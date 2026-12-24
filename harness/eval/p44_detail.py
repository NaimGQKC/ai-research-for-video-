"""P44 ruler: real texture or just noise?  p44_detail.py ARM=RUNPREFIX... -- ID...   (CPU; first arm = base)
All in the aligned face at the model's own size (512), lower part of the repainted region, share of the person's own real footage (1.00 = like real).
fine / medium  size of two detail bands (blur 0.8-1.6 and 1.6-4.0 px; in footage pixels where the footage is coarser than the crop)
skin           the same fine band on chin and cheek skin only (without the lips' neighbourhood)
boil           how much the fine detail changes from frame to frame after following the movement (optical flow); noise that crawls raises it
stuck          share of fine detail that stays at the same place of the picture while the skin moves (only frames that move); film-grain-on-glass raises it
gloss          brightest 2 % of the lip area minus its median, against real; unreliable, the made lip outline comes from MuseTalk"""
import os, sys; sys.path.insert(0, "C:/Users/anaim/ai-research-for-video-/harness/product/seam")
from concurrent.futures import ProcessPoolExecutor
import cv2, numpy as np
import p32_render as p
from lab import load
def one(j):
    a, r, i = j; f = p.W + f"runs/{r}{i}/raw.npz"
    if not os.path.exists(f): return a, i, None
    cv2.setNumThreads(1); D = load(p.DUMP, i); z = np.load(f); F, M = z["faces"], z["mats"]; n = len(D["res"]); h, w = F.shape[1:3]; T = np.diag([512 / w, 512 / h]); m = cv2.resize(p.REGION, (512, 512)) > .5; m[:270] = False; O = {}
    band = lambda g, a, b: cv2.GaussianBlur(g, (0, 0), a) - cv2.GaussianBlur(g, (0, 0), b); s_ = max(1., float(np.median([np.linalg.norm(x[0, :2]) for x in M])) * 512 / w); yy, xx = np.mgrid[:512, :512].astype(np.float32)
    for who in ("made", "real"):
        G = [cv2.cvtColor(cv2.resize(F[k], (512, 512), interpolation=cv2.INTER_LANCZOS4), cv2.COLOR_RGB2GRAY).astype(np.float32) if who == "made" else cv2.cvtColor(cv2.resize(cv2.warpAffine(D["frames"][k], M[k], (w, h)), (512, 512), interpolation=cv2.INTER_LANCZOS4), cv2.COLOR_BGR2GRAY).astype(np.float32) for k in range(n)]; R = []
        P = None
        for k in range(1, n):
            L = (D["glm" if who == "made" and "glm" in D else "real_lm"][k].astype(float) @ M[k][:, :2].T + M[k][:, 2]) @ T; lips = np.zeros((512, 512), np.uint8); cv2.fillConvexPoly(lips, cv2.convexHull(L[48:68].astype(np.int32)), 1); near = cv2.dilate(lips, np.ones((41, 41), np.uint8)) > 0; skin = m & ~near; q = band(G[k], .8 * s_, 1.6 * s_); q0 = band(G[k - 1], .8 * s_, 1.6 * s_) if P is None else P; P = q
            u = lambda x: cv2.GaussianBlur(x, (0, 0), 1).clip(0, 255).astype(np.uint8); fl = cv2.calcOpticalFlowFarneback(u(G[k]), u(G[k - 1]), None, .5, 4, 21, 3, 7, 1.5, 0); w0 = cv2.remap(q0, xx + fl[..., 0], yy + fl[..., 1], cv2.INTER_LINEAR); mv = skin & (np.linalg.norm(fl, axis=2) > 1.5); s = np.abs(q)[skin].mean()
            R.append([np.abs(q)[m].mean(), np.abs(band(G[k], 1.6 * s_, 4. * s_))[m].mean(), s, np.abs(q - w0)[skin].mean() / s, (q * q0)[mv].mean() / (q * q)[mv].mean() if mv.sum() > 2000 else np.nan, np.percentile(G[k][lips > 0], 98) - np.median(G[k][lips > 0])])
        O[who] = np.nanmedian(R, 0)
    a_, b_ = O["made"], O["real"]; return a, i, np.r_[a_[:4] / b_[:4], a_[4] - b_[4], a_[5] / b_[5]]
if __name__ == "__main__":
    q = sys.argv.index("--"); A = [x.split("=") for x in sys.argv[1:q]]; I = sys.argv[q + 1:]; K = ("fine", "medium", "skin", "boil", "stuck", "gloss")
    with ProcessPoolExecutor(5) as ex: R = {(a, i): v for a, i, v in ex.map(one, [(a, r, i) for a, r in A for i in I]) if v is not None}
    for i in I:
        for a, _ in A:
            if (a, i) in R: print(f"{i:20s} {a:8s}", " ".join(f"{k} {v:+.2f}" if k == "stuck" else f"{k} {v:.2f}" for k, v in zip(K, R[a, i])))
    J = [i for i in I if all((a, i) in R for a, _ in A)]
    for a, _ in A: print(f"MEAN of {len(J)} {a:8s}", " ".join(f"{k} {v:+.3f}" for k, v in zip(K, np.nanmean([R[a, i] for i in J], 0)))) if J else None

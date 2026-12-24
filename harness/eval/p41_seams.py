"""P41 look-back: where in a LatentSync clip do sudden changes happen?  p41_seams.py OUT.npz ID...  (CPU)
Per frame step k-1 -> k, in the face-aligned crop: mean absolute change of the lower-face region for the made face and for the real face (its natural amount), and a sharpness value per frame."""
import json, os, sys; sys.path.insert(0, "C:/Users/anaim/ai-research-for-video-/harness/product/seam")
from concurrent.futures import ProcessPoolExecutor
import cv2, numpy as np
import p32_render as p
from lab import load
C = {c["name"]: c for c in json.load(open(p.W + "p31/p40.json"))}
def one(i):
    cv2.setNumThreads(1); D = load(p.DUMP, i); n = len(D["res"]); out = {}
    for a, r in (("ls", "p38_ls_"), ("far", "p40_far_")):
        z = np.load(p.W + f"runs/{r}{i}/raw.npz"); F, M = z["faces"], z["mats"]; h, w = F.shape[1:3]; m = cv2.resize(p.REGION, (w, h)); m[:int(h * .5)] = 0; m = m / m.sum()
        g = [cv2.cvtColor(F[k], cv2.COLOR_RGB2GRAY).astype(np.float32) for k in range(n)]; s = [cv2.cvtColor(cv2.warpAffine(D["frames"][k], M[k], (w, h)), cv2.COLOR_BGR2GRAY).astype(np.float32) for k in range(n)]
        b = lambda x: cv2.GaussianBlur(x, (0, 0), w / 200)
        hp = lambda x: float((np.abs(x - cv2.GaussianBlur(x, (0, 0), w / 100)) * m).sum())
        d = lambda q: np.array([0] + [float((np.abs(b(q[k]) - b(q[k - 1])) * m).sum()) for k in range(1, n)])
        out[a] = dict(made=d(g), real=d(s), sharp=np.array([hp(x) for x in g]), sharp_real=np.array([hp(x) for x in s]), ref=np.array(C[r + i]["ref_map"][:n]))
    return i, out
if __name__ == "__main__":
    with ProcessPoolExecutor(6) as ex: R = dict(ex.map(one, sys.argv[2:]))
    np.save(sys.argv[1], R, allow_pickle=True)
    for a in ("ls", "far"):
        E = {k: [] for k in ("seam", "other", "refjump", "refsame")}; S = {k: [] for k in E}; rk = []
        for i, o in R.items():
            q = o[a]; n = len(q["made"]); ex = q["made"] - q["real"]; e = ex[1:] / np.median(q["made"][1:]); sh = np.abs(np.diff(q["sharp"] / q["sharp_real"])); J = np.abs(np.diff(q["ref"])) > 3
            for k in range(1, n):
                t = "seam" if k % 16 == 0 else "other"; E[t].append(e[k - 1]); S[t].append(sh[k - 1])
                if t == "other": u = "refjump" if J[k - 1] else "refsame"; E[u].append(e[k - 1]); S[u].append(sh[k - 1])
            rk += [k % 16 == 0 for k in 1 + np.argsort(-e)[:3]]
        print(a, *[f"{t}: n={len(E[t])} extra change {np.mean(E[t]):+.2f} (p90 {np.quantile(E[t], .9):+.2f}) sharp jump {np.mean(S[t]):.3f}" for t in E], sep="\n  "); print(f"  top-3 jumps of each clip that sit on a seam: {np.mean(rk):.2f} (chance {4/75:.2f})")

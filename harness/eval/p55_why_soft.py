"""P55 diagnostic (doc 60): what goes with softness, frame by frame?  p55_why_soft.py RUNPREFIX LIST.json... -- ID...   (CPU)
Per frame, skin around the mouth in the aligned 512 crop: detail made/real (bands 0.8-1.6 and 1.6-4 px) against
pose = distance in px between this frame's and its example frame's nose, eye and upper-jaw points (mouth left out); exam = the example's own detail; speed = movement of the same points since the last frame; blur = this frame's own detail in the footage.
Prints the rank correlation within each clip, then the median per person."""
import json, sys; sys.path.insert(0, "C:/Users/anaim/ai-research-for-video-/harness/product/seam")
from concurrent.futures import ProcessPoolExecutor
import cv2, numpy as np
import p32_render as p
from lab import load
IDX = np.r_[0:5, 12:17, 27:48]
rank = lambda v: np.argsort(np.argsort(v)).astype(float)
def partial(y, x, z):   # rank correlation of y and x with the columns of z taken out
    Z = np.column_stack([np.ones(len(y))] + [rank(c) for c in z]); f = lambda v: rank(v) - Z @ np.linalg.lstsq(Z, rank(v), rcond=None)[0]; return np.corrcoef(f(y), f(x))[0, 1]
def one(j):
    run, i, rm = j; cv2.setNumThreads(1); D = load(p.DUMP, i); z = np.load(p.W + f"runs/{run}{i}/raw.npz"); F, M = z["faces"], z["mats"]; n = min(len(D["res"]), len(F)); h, w = F.shape[1:3]; T = np.diag([512 / w, 512 / h]); reg = cv2.resize(p.REGION, (512, 512)) > .5; reg[:270] = False
    s = max(1., float(np.median([np.linalg.norm(x[0, :2]) for x in M])) * 512 / w); L = np.array([(D["real_lm"][k].astype(float) @ M[k][:, :2].T + M[k][:, 2]) @ T for k in range(n)]); A = []
    def det(g, k):
        lips = np.zeros((512, 512), np.uint8); cv2.fillConvexPoly(lips, cv2.convexHull(L[k][48:68].astype(np.int32)), 1); q = reg & ~(cv2.dilate(lips, np.ones((41, 41), np.uint8)) > 0); g = g.astype(np.float32); b = lambda a, c: np.abs(cv2.GaussianBlur(g, (0, 0), a * s) - cv2.GaussianBlur(g, (0, 0), c * s))[q].mean(); return b(.8, 1.6), b(1.6, 4)
    R = np.array([det(cv2.cvtColor(cv2.resize(cv2.warpAffine(D["frames"][k], M[k], (w, h)), (512, 512), interpolation=cv2.INTER_LANCZOS4), 6), k) for k in range(n)]); G = np.array([det(cv2.cvtColor(cv2.resize(F[k], (512, 512), interpolation=cv2.INTER_LANCZOS4), 7), k) for k in range(n)])
    r = np.minimum(np.array(rm[:n]), n - 1); P = L[:, IDX]; pose = np.sqrt(((P - P[r]) ** 2).sum(2).mean(1)); sp = np.r_[0, np.sqrt((np.diff(P, axis=0) ** 2).sum(2).mean(1))]; out = {}
    for b, nm in enumerate(("fine", "medium")):
        y = G[:, b] / R[:, b]; ex = R[r, b]; own = R[:, b]; out[nm] = [y.mean(), partial(y, pose, [own, ex]), partial(y, ex, [own, pose]), partial(y, sp, [own, ex, pose]), partial(G[:, b], ex, [pose, own])]
    q = np.quantile(pose, [.33, .67]); y = G[:, 1] / R[:, 1]; return i, out, pose.mean(), y[pose <= q[0]].mean(), y[pose >= q[1]].mean()
if __name__ == "__main__":
    q = sys.argv.index("--"); run = sys.argv[1]; J = {x["name"]: x["ref_map"] for f in sys.argv[2:q] for x in json.load(open(p.W + "p31/" + f))}; I = sys.argv[q + 1:]
    with ProcessPoolExecutor(5) as ex: O = list(ex.map(one, [(run, i, J[run + i]) for i in I]))
    print("rank correlation inside each clip, others held fixed: detail ratio with pose | example detail | speed"); per = {}
    for i, o, d, near, away in O:
        print(f"{i:22s} pose {d:5.1f} px  fine {o['fine'][0]:.2f}: {o['fine'][1]:+.2f} {o['fine'][2]:+.2f} {o['fine'][3]:+.2f}   medium {o['medium'][0]:.2f}: {o['medium'][1]:+.2f} {o['medium'][2]:+.2f} {o['medium'][3]:+.2f}   medium near/far pose {near:.2f}/{away:.2f}"); per.setdefault(i.rsplit("_", 1)[0], []).append([*o["fine"][1:4], *o["medium"][1:4], away - near])
    for k, v in per.items(): print("PERSON", k, np.round(np.median(v, 0), 2))
    print("ALL people", np.round(np.mean([np.median(v, 0) for v in per.values()], 0), 2), "(pose, example, speed for fine; same for medium; medium far-near)")

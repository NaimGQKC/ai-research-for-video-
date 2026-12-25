"""P54 extra measures (doc 59, amendment 1): closed share, distance of opening to footage, worst border offset, skin colour.
p54_extra.py OUTDIR BASE=RUNPREFIX NEW=RUNPREFIX -- ID...   after score_p44.sh wrote OUTDIR (same arm names).  CPU."""
import csv, glob, os, re, sys; sys.path[:0] = ["C:/Users/anaim/ai-research-for-video-/harness/eval", "C:/Users/anaim/ai-research-for-video-/harness/product/seam"]
from concurrent.futures import ProcessPoolExecutor
import cv2, numpy as np
import p32_render as p
from lab import load
from p41_practice import one
W = "C:/Users/anaim/ai-video-work/"
def colour(j):
    i, rb, rn = j; cv2.setNumThreads(1); D = load(p.DUMP, i); b, n = (np.load(W + f"runs/{r}_{i}/raw.npz") for r in (rb, rn)); B, N, M = b["faces"], n["faces"], b["mats"]; assert np.array_equal(M, n["mats"]) and B.shape == N.shape, i
    h, w = B.shape[1:3]; K = range(0, len(D["res"]), 2); m = cv2.resize(p.REGION, (w, h)); m /= m.sum(); y = slice(int(h * .45), int(h * .60)); X = [slice(int(w * a), int(w * c)) for a, c in ((.27, .33), (.67, .73))]; d, eb, en = [], [], []
    for k in K:
        s = cv2.warpAffine(D["frames"][k], M[k], (w, h))[:, :, ::-1].astype(np.float32); f, g = B[k].astype(np.float32), N[k].astype(np.float32); d.append(((g - f) * m[..., None]).sum((0, 1)))
        eb.append([(f - s)[y, x].mean((0, 1)) for x in X]); en.append([(g - s)[y, x].mean((0, 1)) for x in X])
    return i, np.mean(d, 0), np.abs(np.mean(eb, 0)).mean(), np.abs(np.mean(en, 0)).mean()
if __name__ == "__main__":
    q = sys.argv.index("--"); O = W + sys.argv[1]; (b, rb), (n, rn) = [x.split("=") for x in sys.argv[2:q]]; I = sys.argv[q + 1:]; who = [re.sub(r"_\d+$", "", i.replace("n38_", "")) for i in I]; P = sorted(set(who)); pm = lambda v: np.array([np.mean([x for x, w in zip(v, who) if w == a], 0) for a in P])
    L = {(r["arm"], r["id"]): r for f in glob.glob(O + "/lips_*.csv") for r in csv.DictReader(open(f))}; g = lambda a, k: np.array([float(L[a, i][k]) for i in I])
    v = lambda ok: "inside" if ok else "OUTSIDE"
    d = pm(g(n, "closed") - g(b, "closed")); print(f"closed share   footage {g('source', 'closed').mean():.3f} {b} {g(b, 'closed').mean():.3f} {n} {g(n, 'closed').mean():.3f} diff {d.mean():+.3f} limit -0.03 -> {v(d.mean() >= -.03)} | " + " ".join(f"{a} {x:+.3f}" for a, x in zip(P, d)))
    s = g("source", "open_p90"); d = pm(np.abs(g(n, "open_p90") - s) - np.abs(g(b, "open_p90") - s)); print(f"opening off by {b} {np.abs(g(b, 'open_p90') - s).mean():.3f} {n} {np.abs(g(n, 'open_p90') - s).mean():.3f} (footage {s.mean():.3f}) diff {d.mean():+.3f} limit +0.01 -> {v(d.mean() <= .01)} | " + " ".join(f"{a} {x:+.3f}" for a, x in zip(P, d)))
    with ProcessPoolExecutor(4) as ex: R = {(a, i): x for a, i, x in ex.map(one, [(a, r + "_", i) for a, r in ((b, rb), (n, rn)) for i in I])}; C = list(ex.map(colour, [(i, rb, rn) for i in I]))
    def off(a):
        A = []
        for i in I: x, y, _ = R[a, i]; e = (x - y) / np.median(R[b, i][0]); k = np.arange(1, len(x) + 1) % 16; A.append([e[k == o].mean() - e[k != o].mean() for o in range(16)])
        return pm(np.array(A)).mean(0)
    B, N = off(b), off(n); wb, wn = B[[0, 4, 8, 12]].max(), N[[0, 4, 8, 12]].max(); print(f"worst border   {b} {wb:+.3f} {n} {wn:+.3f} diff {wn - wb:+.3f} limit +0.10 -> {v(wn - wb <= .1)}\n  all 16 {b}: {np.round(B, 2)}\n  all 16 {n}: {np.round(N, 2)}")
    S, eb, en = pm([c[1] for c in C]), pm([c[2] for c in C]), pm([c[3] for c in C]); bad = [a for a, x, y, z in zip(P, S, eb, en) if np.abs(x).max() > 1.5 and z > y]
    for a, x, y, z in zip(P, S, eb, en): print(f"skin {a:11s} shift RGB {np.round(x, 2)} | off the footage by {y:.2f} -> {z:.2f}")
    print("skin colour ->", v(not bad), bad)

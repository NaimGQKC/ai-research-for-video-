"""P43: do the biggest jumps come back with another random start?  p43_luck.py RUNPREFIX1 RUNPREFIX2 ID...   (CPU; doc 51 with amendment 1)"""
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from p41_practice import one
W = "C:/Users/anaim/ai-video-work/runs/"
def top3(e):   # three biggest, at least 3 frames apart
    out = []
    for k in np.argsort(-e):
        if all(abs(k - q) >= 3 for q in out): out.append(int(k))
        if len(out) == 3: return out
near = lambda e, k: e[max(0, k - 2):k + 3].max()
size = lambda a, b: [near(b, k) / a[k] for k in top3(a)]                                   # how big the other version is at a's jumps, as a share of the jump
count = lambda a, b: [min(abs(k - q) for q in top3(b)) <= 2 for k in top3(a)]
if __name__ == "__main__":
    r1, r2, *I = sys.argv[1:]; per = lambda i: i[4:-2]
    with ProcessPoolExecutor(5) as ex: Z = {(a, i): v for a, i, v in ex.map(one, [(a, r, i) for a, r in (("s1", r1), ("s2", r2)) for i in I])}
    R = {}
    for i in I:
        A = [np.load(W + r + i + "/raw.npz")["mats"] for r in (r1, r2)]; same = A[0].shape == A[1].shape and abs(A[0] - A[1]).max() < 1e-3
        ref = np.median(Z["s1", i][0]); g = [Z[a, i][0] / ref for a in ("s1", "s2")]; s = Z["s1", i][1] / ref; a, b = g[0] - s, g[1] - s; both = lambda f, x, y: f(x, y) + f(y, x); ch = [[], []]
        for q in range(1, len(s)):   # chance: slide one made curve, keep the real one in place
            c = np.roll(g[1], q) - s; ch[0].append(np.median(both(size, a, c))); ch[1].append(np.mean(both(count, a, c)))
        b3 = [np.mean([x[k] for k in top3(x)]) for x in (a, b)]; R[i] = (np.median(both(size, a, b)), np.mean(ch[0]), np.mean(both(count, a, b)), np.mean(ch[1]), np.corrcoef(*g)[0, 1], np.mean(b3), min(b3))
        print(f"{i:22s} size {R[i][0]:.2f} (chance {R[i][1]:.2f}) return {R[i][2]:.2f} ({R[i][3]:.2f}) corr made {R[i][4]:+.2f} | jumps {sorted(k + 1 for k in top3(a))} / {sorted(k + 1 for k in top3(b))} size {b3[0]:.2f} / {b3[1]:.2f} same alignment {same}")
    P = sorted({per(i) for i in I}); rg = np.random.default_rng(0); D = {p: np.array([R[i] for i in I if per(i) == p]) for p in P}; m = np.mean([R[i] for i in I], 0); B = [np.concatenate([D[p][rg.integers(0, len(D[p]), len(D[p]))] for p in rg.choice(P, len(P))])[:, :2].mean(0) for _ in range(4000)]; left = lambda q: (q[0] - q[1]) / (1 - q[1]); B = [left(q) for q in B]; v = left(m); lo, hi = np.percentile(B, [2.5, 97.5])
    print(f"{len(I)} clips {len(P)} people | LEFT {v:.2f} [{lo:.2f}, {hi:.2f}] (size {m[0]:.2f}, chance {m[1]:.2f}) | return {m[2]:.2f} chance {m[3]:.2f} | corr made {m[4]:+.2f} | 3 biggest: mean of two {m[5]:.2f}, better of two {m[6]:.2f} |", "LUCK" if v <= .35 and hi < .65 else "NOT LUCK" if v >= .65 and lo > .35 else "MIXED")

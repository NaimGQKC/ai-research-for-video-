"""P43 sanity: did the seed change the picture, and are the 'jumps' bigger than the person's own fast mouth movement?  p43_check.py ID...   (CPU)"""
import json, sys
from concurrent.futures import ProcessPoolExecutor
import cv2, numpy as np
from p41_practice import one, p
W = p.W; A = {"far": "p40_open_", "ls": "p40_ls_", "shift": "p41_shift_", "s2": "p43_s2_"}
def pix(i):
    a, b = [np.load(W + f"runs/{r}{i}/raw.npz")["faces"].astype(np.int16) for r in (A["shift"], A["s2"])]; h, w = a.shape[1:3]; m = cv2.resize(p.REGION, (w, h)) > .5; d = np.abs(a - b)[:, m]; mv = np.abs(np.diff(a, axis=0))[:, m]
    return i, d.mean(), np.percentile(d, 99), mv.mean()
if __name__ == "__main__":
    I = sys.argv[1:]
    with ProcessPoolExecutor(4) as ex: Q = list(ex.map(pix, I)); Z = {(a, i): v for a, i, v in ex.map(one, [(a, A[a], i) for a in ("shift", "s2") for i in I])}
    for q in Q: print(f"{q[0]:22s} seed difference in mouth area: mean {q[1]:.2f} 99% {q[2]:.0f} | frame-to-frame movement {q[3]:.2f}  (of 255)")
    X = []
    for i in I:
        g, s, _ = Z["shift", i]; r = np.median(g); t = lambda e: np.sort(e)[-3:].mean(); null = np.mean([t((g - np.roll(s, q)) / r) for q in range(len(s))]); X.append((t(g / r), t(s / r), np.median(s) / r, t((g - s) / r), null, np.corrcoef(g, s)[0, 1])); print(f"{i:22s} made top3 {X[-1][0]:.2f} real top3 {X[-1][1]:.2f} real median {X[-1][2]:.2f} | jump score {X[-1][3]:.2f}, same with real footage slid {null:.2f} | corr made/real {X[-1][5]:+.2f}")
    print("mean", np.round(np.mean(X, 0), 2))

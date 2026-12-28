"""P78 (doc 83), step 1: takes every second drawn mouth away and rebuilds it from its two neighbours.   p78_half.py FROM_PREFIX TO_PREFIX ID...   (CPU, 5 at once)   writes runs/TO+ID/raw.npz"""
import os, shutil, sys, time
from concurrent.futures import ProcessPoolExecutor
import cv2, numpy as np
RUNS = "C:/Users/anaim/ai-video-work/runs/"
def between(a, b, dis):   # the picture half way between two aligned faces
    g = [cv2.cvtColor(x, cv2.COLOR_RGB2GRAY) for x in (a, b)]; h, w = g[0].shape; yy, xx = np.mgrid[:h, :w].astype(np.float32); f, r = dis.calc(g[0], g[1], None), dis.calc(g[1], g[0], None)
    m = lambda x, v: cv2.remap(x, xx - v[..., 0] / 2, yy - v[..., 1] / 2, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    return ((m(a, f) + m(b, r)) / 2).round().clip(0, 255).astype(np.uint8)
def one(j):
    src, dst, i = j; cv2.setNumThreads(1); z = dict(np.load(f"{RUNS}{src}{i}/raw.npz")); F = z["faces"].copy(); dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); t = time.time(); K = range(1, len(F) - 1, 2)
    for k in K: F[k] = between(F[k - 1], F[k + 1], dis)
    d = np.abs(F[1:-1:2].astype(int) - z["faces"][1:-1:2]).mean(); z["faces"] = F; o = f"{RUNS}{dst}{i}"; os.makedirs(o, exist_ok=True); np.savez(o + "/raw.npz", **z); shutil.copy(f"{RUNS}{src}{i}/run.json", o); return i, len(F), len(K), d, (time.time() - t) / len(K)
if __name__ == "__main__":
    with ProcessPoolExecutor(5) as ex:
        for i, n, k, d, s in ex.map(one, [(sys.argv[1], sys.argv[2], i) for i in sys.argv[3:]]): print(i, n, "frames,", k, "rebuilt, mean change %.2f of 255, %.3f s each" % (d, s), flush=True)

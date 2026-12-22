"""P27 tuning (CPU): corner-leftover share and corner sharpness per arm on saved clips.  python tune.py DUMPDIR OUT.csv ID [ID ...]"""
import os, sys, csv
import cv2, numpy as np
R = os.path.dirname(os.path.abspath(__file__)); sys.path += [R, os.path.join(R, "..", "..", "eval", "faults")]
from lab import load, paste
from paste_core import corner_polys, hull
import orphan

def sharp(img, rlm, s):
    m = np.zeros(img.shape[:2], np.float32)
    for e in corner_polys(rlm, s, 10): m = np.maximum(m, hull(e, img.shape, 1))
    ys, xs = np.nonzero(m); g = cv2.cvtColor(img[ys.min():ys.max() + 1, xs.min():xs.max() + 1], cv2.COLOR_BGR2GRAY)
    return float(cv2.Laplacian(g, cv2.CV_64F)[m[ys.min():ys.max() + 1, xs.min():xs.max() + 1] > 0].var())

def main():
    ARMS = ("s7", "k6", "k10", "blur"); rows = []
    for i in sys.argv[3:]:
        D = load(sys.argv[1], i); v = {a: [] for a in ARMS}; sh = {a: [] for a in ARMS}
        for k in range(len(D["res"])):
            bw = D["boxes"][k][2] - D["boxes"][k][0]; rl = D["real_lm"][k]; o = D["frames"][k]; so = sharp(o, rl, bw / 256.0) + 1e-9
            for a in ARMS:
                c = paste(D, k, a); v[a].append(orphan.excess(c, o, rl, bw)); sh[a].append(sharp(c, rl, bw / 256.0) / so)
        for a in ARMS: rows.append([i, a, round(float((np.array(v[a]) > 10).mean()), 4), round(float(np.mean(v[a])), 2), round(float(np.median(sh[a])), 3)])
        print(i, "  ".join(f"{a} {(np.array(v[a]) > 10).mean() * 100:5.1f}% sharp {np.median(sh[a]):.2f}" for a in ARMS), flush=True)
    with open(sys.argv[2], "w", newline="") as f:
        w = csv.writer(f); w.writerow(["id", "arm", "flagged_share", "mean_excess", "corner_sharpness_vs_original"]); w.writerows(rows)
    print("MEAN", "  ".join(f"{a} {np.mean([r[2] for r in rows if r[1] == a]) * 100:5.1f}%" for a in ARMS))


if __name__ == "__main__":
    main()

"""How far is the colour and sharpness of the drawn lips from the person's own lips? (CPU, saved clips)   python lip_colour.py DUMPDIR OUT.csv ID..."""
import os, sys, csv
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lab import load, paste
def lips_mask(p, shape):
    """Lip skin only: outer contour minus the mouth opening, one pixel in from each edge."""
    m = np.zeros(shape[:2], np.uint8); cv2.fillPoly(m, [np.round(p[48:60]).astype(np.int32)], 1); e = max(1, int(np.ptp(p[48:60, 0]) * 0.02)); k = np.ones((2 * e + 1,) * 2, np.uint8)
    inner = np.zeros_like(m); cv2.fillPoly(inner, [np.round(p[60:68]).astype(np.int32)], 1); return cv2.erode(m, k) & ~cv2.dilate(inner, k) & 1
def stats(img, p):
    x1, y1 = np.maximum(p[48:60].min(0).astype(int) - 8, 0); x2, y2 = p[48:60].max(0).astype(int) + 8; c = img[y1:y2, x1:x2]; m = lips_mask(p - [x1, y1], c.shape) > 0
    if m.sum() < 60: return None
    lab = cv2.cvtColor(c.astype(np.float32) / 255, cv2.COLOR_BGR2LAB)[m]; g = cv2.cvtColor(c, cv2.COLOR_BGR2GRAY)
    return np.r_[lab.mean(0), lab[:, 0].std(), cv2.Laplacian(g, cv2.CV_64F)[m].var()]
if __name__ == "__main__":
    rows = []
    for i in sys.argv[3:]:
        D = load(sys.argv[1], i); a, b = [], []
        for k in range(0, len(D["res"]), 3):
            r, g = stats(D["frames"][k], D["real_lm"][k].astype(float)), stats(paste(D, k, "s7"), D["glm"][k])
            if r is not None and g is not None: a.append(r); b.append(g)
        a, b = np.median(a, 0), np.median(b, 0); d = b - a
        rows.append([i] + [round(float(v), 2) for v in (*a[:3], *d[:3], np.linalg.norm(d[:3]), b[3] / a[3], b[4] / a[4])]); print(rows[-1], flush=True)
    with open(sys.argv[2], "w", newline="") as f: w = csv.writer(f); w.writerow("id real_L real_a real_b dL da db dE contrast_ratio sharpness_ratio".split()); w.writerows(rows)

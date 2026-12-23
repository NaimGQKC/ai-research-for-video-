"""P32 lip numbers from the final videos, same ruler for every arm (MediaPipe lips).  python p32_lips.py VIDDIR OUT.csv ID...   (syncnet env)
corr_source: similarity of the mouth opening to the ORIGINAL footage (best lag within 3 frames); flicker: mean frame-to-frame change of lip lightness (CIELAB L)."""
import csv, os, sys
import cv2, numpy as np, mediapipe as mp
OUT = [61, 146, 91, 181, 84, 17, 314, 405, 321, 375, 291, 409, 270, 269, 267, 0, 37, 39, 40, 185]; INN = [78, 95, 88, 178, 87, 14, 317, 402, 318, 324, 308, 415, 310, 311, 312, 13, 82, 81, 80, 191]
def measure(v):
    fm = mp.solutions.face_mesh.FaceMesh(static_image_mode=False, max_num_faces=1, min_detection_confidence=.5, min_tracking_confidence=.5); c = cv2.VideoCapture(v); g, L = [], []
    while True:
        ok, f = c.read()
        if not ok: return np.array(g), np.array(L)
        h, w = f.shape[:2]; r = fm.process(cv2.cvtColor(f, cv2.COLOR_BGR2RGB))
        if not r.multi_face_landmarks: g.append(np.nan); L.append(np.nan); continue
        p = np.array([[q.x * w, q.y * h] for q in r.multi_face_landmarks[0].landmark]); g.append(np.linalg.norm(p[13] - p[14]) / max(np.linalg.norm(p[61] - p[291]), 1e-6))
        m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [p[OUT].astype(np.int32)], 1); cv2.fillPoly(m, [p[INN].astype(np.int32)], 0); l = cv2.cvtColor(f.astype(np.float32) / 255, cv2.COLOR_BGR2LAB)[..., 0]; L.append(np.median(l[m > 0]) if m.any() else np.nan)
def corr(a, b):
    best = np.nan
    for k in range(-3, 4):
        x, y = (a[k:], b[:len(b) - k]) if k >= 0 else (a[:k], b[-k:]); m = ~np.isnan(x) & ~np.isnan(y)
        if m.sum() > 20 and x[m].std() > 0 and y[m].std() > 0: best = np.nanmax([best, np.corrcoef(x[m], y[m])[0, 1]])
    return best
d, out = sys.argv[1:3]; rows = []
for i in sys.argv[3:]:
    M = {a: measure(f"{d}/{a}_{i}.mp4") for a in os.environ.get("ARMS", "source,pk,ls").split(",")}; s = M["source"][0]
    for a, (g, L) in M.items(): n = min(len(g), len(s)); rows.append([i, a, len(g), int(np.isnan(g).sum()), round(float(corr(g[:n], s[:n])), 3), round(float(np.nanpercentile(g, 90)), 3), round(float(np.nanmean(g < .05)), 3), round(float(np.nanmean(np.abs(np.diff(L)))), 3)])
with open(out, "w", newline="") as f: w = csv.writer(f); w.writerow("id arm frames no_face corr_source open_p90 closed flicker".split()); w.writerows(rows)

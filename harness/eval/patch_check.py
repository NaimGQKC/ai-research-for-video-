import cv2, numpy as np, sys
def frames(p, n=80):
    c = cv2.VideoCapture(p); out = []
    while len(out) < n:
        ok, f = c.read()
        if not ok: break
        out.append(f)
    return out
R = {"eyes(control)": (400,560,150,190), "mouth": (430,540,235,300), "chin": (430,540,300,360)}
def sharp(f, b): x0,x1,y0,y1 = b; g = cv2.cvtColor(f[y0:y1,x0:x1], cv2.COLOR_BGR2GRAY); return cv2.Laplacian(g, cv2.CV_64F).var()
def color(f, b): x0,x1,y0,y1 = b; return f[y0:y1,x0:x1].reshape(-1,3).mean(0)
src = frames("testset/face.mp4")
for name, path in [("MuseTalk","runs/mt15_s02_en/v15/face_s02_en.mp4"),("LatentSync","runs/ls15_s02_en/out.mp4")]:
    g = frames(path); n = min(len(g), len(src)); print(name, "frames", n, g[0].shape[:2])
    for k, b in R.items():
        s = np.mean([sharp(g[i], b) / max(sharp(src[i], b), 1e-6) for i in range(n)])
        d = np.mean([color(g[i], b) - color(src[i], b) for i in range(n)], 0)
        print(f"  {k:14s} sharpness vs real: {s:.2f}x   colour shift (B,G,R): {d.round(1)}")

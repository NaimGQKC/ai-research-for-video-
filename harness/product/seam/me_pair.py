"""Blind A/B of one person's own clip: face close-up side by side.  me_pair.py OUT.mp4 SEED DUMPID FROM TO NAME1=FILE1 NAME2=FILE2 [SECONDS]   key next to it (KEY_..., private)"""
import os, random, sys
import cv2, numpy as np
import p32_render as p
out, seed, i, a, b, *arms = sys.argv[1:8]; a, b = int(a), int(b); arms = [x.split("=", 1) for x in arms]; random.Random(int(seed)).shuffle(arms); n = min(b - a, int(float(sys.argv[8]) * 25)) if len(sys.argv) > 8 else b - a
lm = np.load(f"{p.DUMP}/{i}.npz")["real_lm"][a:b].astype(float); k = np.exp(-.5 * (np.arange(-30, 31) / 12) ** 2); k /= k.sum(); s = lambda x: np.convolve(np.pad(x, 30, "edge"), k, "valid"); cx, cy = s(lm[:, 27:68, 0].mean(1)), s(lm[:, 30:68, 1].mean(1)); W0 = int(np.median(lm[:, :17, 0].max(1) - lm[:, :17, 0].min(1)) * 1.15); H0 = int(W0 * 1.15); C = [cv2.VideoCapture(f) for _, f in arms]
def frames():
    for j in range(n):
        P = []
        for q, c in enumerate(C):
            f = cv2.copyMakeBorder(c.read()[1], 500, 500, 500, 500, cv2.BORDER_REPLICATE); x, y = int(cx[j] + 500 - W0 / 2), int(cy[j] + 500 - H0 * .5); t = cv2.resize(f[y:y + H0, x:x + W0], (800, 920), interpolation=cv2.INTER_CUBIC); cv2.putText(t, "AB"[q], (16, 56), 0, 1.8, (0, 0, 0), 7); cv2.putText(t, "AB"[q], (16, 56), 0, 1.8, (255, 255, 255), 3); P.append(t)
        yield np.hstack([P[0], np.zeros((920, 8, 3), np.uint8), P[1]])
p.write(out, frames(), (1608, 920), arms[0][1], 17); open(os.path.join(os.path.dirname(out), "KEY_" + os.path.basename(out)[:-4] + ".csv"), "w").write(",".join(x[0] for x in arms)); print("PAIR", n, round(os.path.getsize(out) / 2 ** 20, 1), "MiB")

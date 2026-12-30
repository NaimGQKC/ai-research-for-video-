"""Finds leftovers nobody looked for: places in the whole drawn area that stand out from the filmed picture in the same spot on most people (dots, lines, edges).
Run it after ANY change to the drawing, on several people:   python whole_face.py CLIPS_DIR NAME,NAME,... PREFIX [PREFIX ...]
CLIPS_DIR/NAME.mp4 = the filmed clip; runs/PREFIXNAME/raw.npz = the drawing.  Strength above 5 = look at it.  (30 Dec: the chin fix had left a white dot on each cheek, strength 63; found by chance.)"""
import sys, cv2, numpy as np
import os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/product"); import tv_paths
D, names, prefixes = sys.argv[1] + "/", sys.argv[2].split(","), sys.argv[3:]; fine = lambda x: np.abs(x - cv2.GaussianBlur(x, (0, 0), 4)); bad = False
for p in prefixes:
    S = []
    for n in names:
        z = np.load(tv_paths.WORK + f"runs/{p}{n}/raw.npz"); F, M = z["faces"], z["mats"]; H, W = F.shape[1:3]; v = cv2.VideoCapture(D + n + ".mp4"); a = []
        for k in range(len(F)):
            ok, f = v.read()
            if not ok: break
            if k % 5: continue
            b = cv2.cvtColor(cv2.warpAffine(f, M[k], (W, H), flags=cv2.INTER_CUBIC), cv2.COLOR_BGR2GRAY).astype(np.float32); d = cv2.cvtColor(np.ascontiguousarray(F[k]), cv2.COLOR_RGB2GRAY).astype(np.float32); a.append(fine(d) - fine(b))
        S.append(np.mean(a, 0))
    m = np.median(S, 0); m[:5] = m[-5:] = 0; m[:, :5] = m[:, -5:] = 0; out = []
    for _ in range(4): y, x = np.unravel_index(m.argmax(), m.shape); out.append((int(x), int(y), round(float(m[y, x]), 1))); m[max(0, y - 15):y + 15, max(0, x - 15):x + 15] = 0
    bad |= out[0][2] > 5; print("RESULT", p, "LOOK" if out[0][2] > 5 else "clean", "(x, y, strength):", out)
sys.exit(bad)

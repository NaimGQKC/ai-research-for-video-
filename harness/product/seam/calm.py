"""Calm cheeks (CPU): on the outer cheeks keep the person's REAL skin and take from the model only its smooth shading, evened out over time.
Known trick from photo retouching (frequency separation) plus plain temporal smoothing.  Around the mouth and chin nothing changes.
   out = original + mask * [ (1 - C) * (made - original) + C * smooth_in_time(low(made - original)) ]
   calm.py CONFIG.json RUN OUT.mp4 [DUMPID FROM TO]     DUMPID: use the real face outline as in face_only"""
import json, sys
import cv2, numpy as np
import p32_render as p
def cheek(h, w):   # 1 on the cheeks, 0 around mouth, chin and jaw; aligned-face coordinates
    yy, xx = np.mgrid[:h, :w].astype(np.float32); yy /= h; xx /= w; r = np.sqrt(((xx - .5) / .24) ** 2 + ((yy - .66) / .17) ** 2); st = lambda t: (lambda q: q * q * (3 - 2 * q))(np.clip(t, 0, 1)); return st((r - 1) / .35) * st((.76 - yy) / .10)
def calm(src, F, M, lm=None, sig_t=3.0, blur=.022, only_shade=False):
    n = min(len(src), len(F)); h, w = F.shape[1:3]; q = 4; S = (w // q, h // q); D = []
    for k in range(n):
        d = F[k][:, :, ::-1].astype(np.float32) - cv2.warpAffine(src[k], M[k], (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32); D.append(cv2.GaussianBlur(cv2.resize(d, S, interpolation=cv2.INTER_AREA), (0, 0), blur * w / q))
    D = np.stack(D); D = np.pad(D, ((9, 9), (0, 0), (0, 0), (0, 0)), "edge"); g = np.exp(-.5 * (np.arange(-9, 10) / sig_t) ** 2).astype(np.float32); g /= g.sum(); T = sum(g[j] * D[j:j + n] for j in range(19)); D0 = D[9:9 + n]; C = cheek(h, w); out = []
    for k in range(n):
        ori = src[k]; H, W0 = ori.shape[:2]; inv = cv2.invertAffineTransform(M[k]); wp = lambda x, fl=cv2.INTER_LINEAR: cv2.warpAffine(x, inv, (W0, H), flags=fl)
        m = wp(cv2.resize(p.REGION, (w, h))); a = max(3, int((m.sum() ** .5) // 12) * 2 + 1); m = cv2.GaussianBlur(m, (a, a), 0); m = (m * p.face_only(lm[k], m.shape) if lm is not None else m)[..., None]; c = wp(C)[..., None]; o = ori.astype(np.float32); made = wp(F[k].astype(np.float32), cv2.INTER_LANCZOS4)[:, :, ::-1] - o
        t = wp(cv2.resize(T[k], (w, h), interpolation=cv2.INTER_LINEAR))
        if only_shade: t = made + t - wp(cv2.resize(D0[k], (w, h), interpolation=cv2.INTER_LINEAR))
        out.append((o + m * ((1 - c) * made + c * t)).clip(0, 255).astype(np.uint8))
    return out
def crisp(src, F, M, level=.9, top=(2.0, 1.6)):
    """Bring the made mouth up to `level` of the sharpness of the person's own footage: two detail bands of the brightness are raised by a gain that follows the clip slowly (never lowered, at most `top`).  Adds no new content."""
    n = min(len(src), len(F)); h, w = F.shape[1:3]; u = w / 420; bl = lambda g, s: cv2.GaussianBlur(g, (0, 0), s * u); E = (1 - cheek(h, w)) * cv2.GaussianBlur((cv2.resize(p.REGION, (w, h)) > .9).astype(np.float32), (0, 0), 6 * u); y0, y1, x0, x1 = [int(q) for q in (.60 * h, .74 * h, .30 * w, .70 * w)]; A = np.zeros((2, n, 2)); B = []
    bands = lambda y: (y - bl(y, 1.1), bl(y, 1.1) - bl(y, 2.4))
    for k in range(n):
        y = cv2.cvtColor(F[k], cv2.COLOR_RGB2GRAY).astype(np.float32); r = cv2.cvtColor(cv2.warpAffine(src[k], M[k], (w, h), flags=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY).astype(np.float32); b = bands(y); B.append(b)
        for i, q in enumerate((bands(r), b)): A[i, k] = [np.quantile(abs(d[y0:y1, x0:x1]), .9) for d in q]
    goal = np.median(A[0], 0) * level; g = np.pad(A[1], ((12, 12), (0, 0)), "edge"); t = np.exp(-.5 * (np.arange(-12, 13) / 4) ** 2); t /= t.sum(); s = np.stack([np.convolve(g[:, j], t, "valid") for j in (0, 1)], 1); gain = np.clip(goal / s, 1, top); print("CRISP gain fine %.2f mid %.2f" % tuple(np.median(gain, 0)))
    return np.stack([(F[k] + (E * sum((gain[k, j] - 1) * B[k][j] for j in (0, 1)))[..., None]).clip(0, 255).astype(np.uint8) for k in range(n)])
if __name__ == "__main__":
    cfg = {c["name"]: c for c in json.load(open(sys.argv[1]))}[sys.argv[2]]; z = np.load(p.W + f"runs/{sys.argv[2]}/raw.npz"); F, M = z["faces"], z["mats"]; cap = cv2.VideoCapture(cfg["video"]); n = min(len(F), int(cap.get(7))); src = [cap.read()[1] for _ in range(n)]
    lm = np.load(f"{p.DUMP}/{sys.argv[4]}.npz")["real_lm"][int(sys.argv[5]):int(sys.argv[6])] if len(sys.argv) > 6 else None
    F = crisp(src, F, M) if '--crisp' in sys.argv else F; V = calm(src, F, M, lm); p.write(sys.argv[3], V, src[0].shape[1::-1], cfg["audio"], 15); print("CALM", n, len(V))

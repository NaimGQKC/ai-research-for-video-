"""Pasting the drawn faces into the footage, the same steps as render_ls in seam/p32_render.py, but only on the part of each picture that the face covers and several pictures at a time (doc 87, F)."""
from concurrent.futures import ThreadPoolExecutor
import cv2, numpy as np


def paste(frames, F, M, lm, region, face_only, workers=6):
    def one(j):
        ori, f, a, l = j; h, w = ori.shape[:2]; inv = cv2.invertAffineTransform(a); fh, fw = f.shape[:2]
        m = cv2.warpAffine(cv2.resize(region, (fw, fh)), inv, (w, h)); k = max(3, int((m.sum() ** 0.5) // 12) * 2 + 1); ys, xs = np.where(m > 0)
        y0, y1, x0, x1 = max(ys.min() - k, 0), min(ys.max() + k + 1, h), max(xs.min() - k, 0), min(xs.max() + k + 1, w); mv = inv.copy(); mv[:, 2] -= (x0, y0)
        g = cv2.warpAffine(f.astype(np.float32), mv, (x1 - x0, y1 - y0), flags=cv2.INTER_LANCZOS4)[:, :, ::-1]
        c = cv2.GaussianBlur(m, (k, k), 0) if min(y0, x0) == 0 or y1 == h or x1 == w else None   # near the border of the picture the blur mirrors: whole picture then
        c = c[y0:y1, x0:x1] if c is not None else cv2.GaussianBlur(m[y0:y1, x0:x1], (k, k), 0)
        c = (c * face_only(l, (h, w))[y0:y1, x0:x1])[..., None]; out = ori.copy(); out[y0:y1, x0:x1] = (c * g + (1 - c) * ori[y0:y1, x0:x1]).clip(0, 255).astype(np.uint8); return out
    with ThreadPoolExecutor(workers) as ex: return list(ex.map(one, zip(frames, F, M, lm)))

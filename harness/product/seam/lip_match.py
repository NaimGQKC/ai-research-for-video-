"""P29: shift the drawn lips to the person's own lip colour. One constant per clip (no flicker), only inside the drawn lips, not the mouth opening.
Lightness is scaled (keeps the dark mouth line dark), the two colour axes are shifted."""
import cv2, numpy as np
from lip_colour import stats

def clip_shift(real_frames, real_pts, comp_frames, gen_pts):
    """-> (lightness factor, a shift, b shift) from clip medians."""
    a = [stats(f, p.astype(float)) for f, p in zip(real_frames, real_pts)]; b = [stats(f, p) for f, p in zip(comp_frames, gen_pts)]
    a = np.median([v for v in a if v is not None], 0); b = np.median([v for v in b if v is not None], 0)
    return float(np.clip(a[0] / b[0], 0.8, 1.7)), float(np.clip(a[1] - b[1], -10, 10)), float(np.clip(a[2] - b[2], -10, 10))

def apply(img, glm, s, shift, strength=1.0):
    p = glm[48:68]; pad = int(8 * s); x1, y1 = np.maximum(p.min(0).astype(int) - pad, 0); x2, y2 = p.max(0).astype(int) + pad
    m = np.zeros((y2 - y1, x2 - x1), np.uint8); q = lambda v: [np.round((v - [x1, y1]) * 16).astype(np.int32)]
    cv2.fillPoly(m, q(p[:12]), 255, cv2.LINE_AA, 4); cv2.fillPoly(m, q(p[12:]), 0, cv2.LINE_AA, 4)
    m = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 1.6 * s)[..., None] * strength
    c = img[y1:y2, x1:x2]; lab = cv2.cvtColor(c.astype(np.float32) / 255, cv2.COLOR_BGR2LAB); t = lab.copy()
    t[..., 0] = np.minimum(t[..., 0] * shift[0], 100); t[..., 1] += shift[1]; t[..., 2] += shift[2]
    out = img.copy(); out[y1:y2, x1:x2] = np.clip(cv2.cvtColor(lab * (1 - m) + t * m, cv2.COLOR_LAB2BGR) * 255 + 0.5, 0, 255).astype(np.uint8); return out

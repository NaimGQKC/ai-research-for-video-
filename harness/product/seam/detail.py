"""P30 (development): give the drawn mouth back some fine detail, after the colour fix. (CPU)
sharp: two-band sharpening of the drawn mouth (sigma 1 and 2 px of the 256-px face scale), limited so edges do not ring; same gain for a whole clip.
grain: fine noise of the same strength as on the person's own chin/cheek skin, new in every frame, so the pasted area is not cleaner than the skin around it."""
import cv2, numpy as np
def region(shape, glm, s):
    m = np.zeros(shape[:2], np.float32); cv2.fillConvexPoly(m, cv2.convexHull(glm[48:68].astype(np.int32)), 1.0); return cv2.GaussianBlur(cv2.dilate(m, np.ones((int(7 * s) | 1,) * 2, np.uint8)), (0, 0), 2.5 * s)
def hp(img, s): g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32); return g - cv2.GaussianBlur(g, (0, 0), 0.7 * s)
def skin_grain(frame, lm, s):
    """Robust size of the fine texture on both cheeks beside the mouth."""
    h = hp(frame, s); v = []
    for a, b in ((48, 4), (54, 12)):
        c = lm[a] * 0.5 + lm[b] * 0.5; r = int(8 * s); x, y = int(c[0]), int(c[1]); p = h[max(0, y - r):y + r, max(0, x - r):x + r]
        if p.size > 50: v.append(1.4826 * np.median(np.abs(p - np.median(p))))
    return float(np.mean(v)) if v else 0.0
def apply(img, glm, s, gain=0.0, grain=0.0, seed=0, limit=18):
    p = glm[48:68]; pad = int(16 * s); x1, y1 = np.maximum(p.min(0).astype(int) - pad, 0); x2, y2 = p.max(0).astype(int) + pad
    c = img[y1:y2, x1:x2].astype(np.float32); m = region(c.shape, glm - np.array([x1, y1]), s)[..., None]; Y = cv2.cvtColor(c / 255, cv2.COLOR_BGR2GRAY) * 255; add = np.zeros_like(Y)
    if gain: b1, b2 = cv2.GaussianBlur(Y, (0, 0), 1.0 * s), cv2.GaussianBlur(Y, (0, 0), 2.2 * s); add += limit * np.tanh(gain * ((Y - b1) + 0.6 * (b1 - b2)) / limit)
    if grain:
        n = np.random.default_rng(seed).standard_normal(Y.shape).astype(np.float32); n = cv2.GaussianBlur(n, (0, 0), max(0.4, 0.45 * s)); add += n / (n.std() + 1e-6) * grain
    out = img.copy(); out[y1:y2, x1:x2] = np.clip(c + add[..., None] * m + 0.5, 0, 255).astype(np.uint8); return out

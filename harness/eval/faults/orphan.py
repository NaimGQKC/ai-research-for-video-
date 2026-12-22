"""Fault finder, check 1: a leftover dark dot beside a mouth corner ("hole").

Walk outward from each mouth corner. A normal mouth line is dark, then fades into skin. An orphaned piece of the old corner
is dark, then skin, then dark again. The score is that second rise in darkness (L units of CIELAB), larger corner of the two.
Needs only the frame and the 68 face points of the ORIGINAL footage."""
import cv2, numpy as np


def profile(frame, rlm, side, s):
    """Darkness along the outward line from one corner (side = 48 or 54), one value per pixel."""
    mouth = rlm[48:68].astype(np.float64); corner = rlm[side].astype(np.float64)
    u = corner - mouth.mean(0); u /= max(np.linalg.norm(u), 1e-6); v = np.array([-u[1], u[0]])
    t = np.arange(-12 * s, 24 * s); w = np.arange(-7 * s, 7 * s + 1)
    P = corner[None, None] + t[None, :, None] * u[None, None] + w[:, None, None] * v[None, None]
    P = P.astype(np.float32)
    x1, y1 = np.maximum(P.reshape(-1, 2).min(0).astype(int) - 2, 0); x2, y2 = P.reshape(-1, 2).max(0).astype(int) + 3
    L = cv2.cvtColor(frame[y1:y2, x1:x2], cv2.COLOR_BGR2LAB)[..., 0].astype(np.float32)
    q = cv2.remap(L, P[..., 0] - x1, P[..., 1] - y1, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    dark = np.percentile(q, 8, axis=0); skin = np.percentile(q, 60)
    d = np.maximum(skin - dark, 0)
    return np.convolve(np.pad(d, 1, mode="edge"), [0.25, 0.5, 0.25], mode="valid")


def rebound(d):
    """Largest rise in darkness after a lighter stretch, moving outward."""
    return float((d - np.minimum.accumulate(d)).max())


def score(frame, rlm, box_width):
    s = box_width / 256.0
    return max(rebound(profile(frame, rlm, side, s)) for side in (48, 54))


def excess(comp, orig, rlm, box_width):
    """How much MORE rebound the composite has than the original frame, per corner, larger one. Above about 10 = a visible leftover."""
    s = box_width / 256.0
    return max(rebound(profile(comp, rlm, side, s)) - rebound(profile(orig, rlm, side, s)) for side in (48, 54))

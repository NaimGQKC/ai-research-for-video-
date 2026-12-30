"""Take the small shimmer out of drawn faces without slowing the lips.  Each picture is averaged with the one before and after, moved onto it along the optical flow
(how each point moved), and only where the moved neighbour nearly agrees: a redrawn moustache hair or freckle that blinks gets averaged, lips opening or closing do not.
A known video clean-up trick (motion-compensated temporal filtering).  Nothing is specific to a person or a face part.  In the app for 2 passes or fewer (lips.py paste)."""
import cv2, numpy as np


def steady(F, strength=.5, agree=14.0):
    """F: drawn faces (n, H, W, 3).  strength: most weight each neighbour can have next to the picture itself.  agree: grey-level difference at which a neighbour stops counting."""
    F = np.ascontiguousarray(F); n, H, W = F.shape[:3]; G = [cv2.cvtColor(np.ascontiguousarray(f), cv2.COLOR_BGR2GRAY) for f in F]
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); gy, gx = np.mgrid[0:H, 0:W].astype(np.float32); out = F.copy()
    for i in range(n):
        acc = F[i].astype(np.float32); tot = np.ones((H, W), np.float32)
        for j in (i - 1, i + 1):
            if not 0 <= j < n: continue
            fl = dis.calc(G[i], G[j], None); w_ = cv2.remap(F[j], gx + fl[..., 0], gy + fl[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
            d = cv2.GaussianBlur(np.abs(w_ - F[i]).mean(2), (0, 0), 3); w = strength * np.exp(-(d / agree) ** 2); acc += w[..., None] * w_; tot += w
        out[i] = np.clip(acc / tot[..., None] + .5, 0, 255).astype(np.uint8)
    return out

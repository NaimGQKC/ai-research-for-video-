"""Paste and warp functions copied unchanged from tight_batch_v3.py (no model imports), for offline tests. g68 must be passed in."""
import cv2, numpy as np
from occluder_mask import put_back
def hull(lm, shape, grow):
    m = np.zeros(shape[:2], np.float32); cv2.fillConvexPoly(m, cv2.convexHull(lm.astype(np.int32)), 1.0); return cv2.dilate(m, np.ones((grow, grow), np.uint8))
def region_pts(rlm, region):   # P19: extra generated area on top of the tight mouth mask (68-point layout: jaw 0-16, nose 27-35, mouth 48-67)
    if region == "j": return [rlm[[4, 5, 6, 7, 8, 9, 10, 11, 12, 48, 54, 57]]]
    if region == "c": return [rlm[[1, 2, 3, 4, 5, 48, 31]], rlm[[11, 12, 13, 14, 15, 54, 35]]]
    return []
def jaw_disp(rlm, g68, s):   # per-frame displacement of jaw / lower-lip points: real minus generated, nose bias removed, clamped
    J = list(range(4, 13)) + [55, 56, 57, 58, 59]; rl = rlm.astype(np.float64); gl = g68.astype(np.float64)
    disp = rl[J] - gl[J]; disp = disp - (rl[27:36] - gl[27:36]).mean(0)
    n = np.linalg.norm(disp, axis=1, keepdims=True); return disp * np.minimum(1.0, 18 * s / np.maximum(n, 1e-6))
def smooth_seq(D):   # centred 3-frame filter (no lag), edges repeated
    D = np.asarray(D); P = np.concatenate([D[:1], D, D[-1:]]); return 0.25 * P[:-2] + 0.5 * P[1:-1] + 0.25 * P[2:]
def jaw_warp(ori, rlm, disp, s, pin=False, hold=None):   # P21: move the REAL chin/jaw pixels towards the generated jaw; output point (real - disp) takes its pixel from the real point
    J = list(range(4, 13)) + [55, 56, 57, 58, 59]; rl = rlm.astype(np.float64); gl = rl.copy(); gl[J] = rl[J] - disp
    anchors = np.concatenate([rl[[0, 1, 2, 14, 15, 16]], rl[27:36], rl[36:48], rl[[6, 8, 10]] + np.array([0, 70 * s]), rl[[2, 14]] + np.array([0, 90 * s])])
    if pin: anchors = np.concatenate([anchors, rl[48:55]])   # v2: hold the upper lip and mouth corners still (audit I3)
    P = np.concatenate([gl[J], anchors]); V = np.concatenate([disp, np.zeros((len(anchors), 2))])
    def U(r2): return 0.5 * r2 * np.log(r2 + 1e-9)
    sc = 100.0 * s; Q = P / sc; m = len(Q)
    K = U(((Q[:, None] - Q[None]) ** 2).sum(-1)) + 1e-2 * np.eye(m); A = np.hstack([np.ones((m, 1)), Q])
    coef = np.linalg.solve(np.block([[K, A], [A.T, np.zeros((3, 3))]]), np.vstack([V, np.zeros((3, 2))]))
    x1, y1 = np.maximum((rl[J].min(0) - 60 * s).astype(int), 0); x2, y2 = np.minimum((rl[J].max(0) + 60 * s).astype(int), [ori.shape[1] - 1, ori.shape[0] - 1])
    gx, gy = np.meshgrid(np.arange(x1, x2, 4), np.arange(y1, y2, 4)); G = np.stack([gx.ravel(), gy.ravel()], 1) / sc
    F = U(((G[:, None] - Q[None]) ** 2).sum(-1)) @ coef[:m] + np.hstack([np.ones((len(G), 1)), G]) @ coef[m:]
    F = cv2.resize(F.reshape(gy.shape + (2,)).astype(np.float32), (x2 - x1, y2 - y1), interpolation=cv2.INTER_LINEAR)
    e = int(20 * s) + 1; w = np.zeros((y2 - y1 + 2 * e, x2 - x1 + 2 * e), np.float32)
    w[0 if y1 <= 0 else 2 * e: w.shape[0] if y2 >= ori.shape[0] - 1 else -2 * e, 0 if x1 <= 0 else 2 * e: w.shape[1] if x2 >= ori.shape[1] - 1 else -2 * e] = 1
    w = cv2.GaussianBlur(w, (0, 0), e / 2.0)[e:-e, e:-e]
    face = np.zeros((y2 - y1, x2 - x1), np.float32); cv2.fillConvexPoly(face, cv2.convexHull((rl[list(range(0, 17)) + [27, 31, 35]] - [x1, y1]).astype(np.int32)), 1.0)
    face = cv2.GaussianBlur(cv2.dilate(face, np.ones((int(30 * s) | 1,) * 2, np.uint8)), (0, 0), 8 * s); w = (w * face)
    if hold is not None: w = w * (1 - hold[y1:y2, x1:x2])   # v3: fade the warp out around an occluder (microphone)
    w = w[..., None]
    xx, yy = np.meshgrid(np.arange(x1, x2, dtype=np.float32), np.arange(y1, y2, dtype=np.float32)); F = F * w
    out = ori.copy(); out[y1:y2, x1:x2] = cv2.remap(ori, xx + F[..., 0], yy + F[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT); return out
def corner_polys(rlm, s, k):   # P27: small area reaching k px (256-px face scale) outward from each real mouth corner
    m = rlm[48:68].astype(np.float64); c = m.mean(0); out = []
    for side in (48, 54):
        p = rlm[side].astype(np.float64); u = (p - c) / max(np.linalg.norm(p - c), 1e-6); v = np.array([-u[1], u[0]])
        out.append(np.array([p - 4 * s * u + 5 * s * v, p + k * s * u + 3 * s * v, p + k * s * u - 3 * s * v, p - 4 * s * u - 5 * s * v]))
    return out
def tight(ori, res, box, rlm, margin, region=None, g68=None, disp=None, occ=None, hold=None, corner=0):
    src = ori
    x1, y1, x2, y2 = box; bw, bh = x2 - x1, y2 - y1; s = bw / 256.0
    g = cv2.resize(res.astype(np.uint8), (bw, bh)); out = ori.copy()
    glm = g68[48:68]
    if region in ("w", "x", "e", "u", "s", "p"):
        ori = jaw_warp(ori, rlm, disp, s, region in ("u", "s", "p"), hold if region == "p" else None); out = ori.copy(); rlm = rlm.astype(np.float64); rlm[list(range(4, 13)) + [55, 56, 57, 58, 59]] -= disp
    shp = ori.shape; grow = max(3, int(margin * s) | 1); k = max(3, int(31 * s) | 1); k2 = max(3, int(13 * s) | 1)
    extra = region_pts(rlm, region); pts = np.concatenate([glm, rlm[48:68]] + extra); pad = grow + k + int(2.5 * s * 5) + 12
    RX1 = max(0, int(pts[:, 0].min()) - pad); RY1 = max(0, int(pts[:, 1].min()) - pad); RX2 = min(shp[1], int(pts[:, 0].max()) + pad); RY2 = min(shp[0], int(pts[:, 1].max()) + pad)
    sh = np.array([RX1, RY1]); rshape = (RY2 - RY1, RX2 - RX1, 3)
    hm = np.maximum(hull(glm - sh, rshape, grow), hull(rlm[48:68] - sh, rshape, grow))
    for e in extra: hm = np.maximum(hm, hull(e - sh, rshape, grow))
    X1, Y1, X2, Y2 = max(RX1, x1), max(RY1, y1), min(RX2, x2), min(RY2, y2)
    full = ori[RY1:RY2, RX1:RX2].astype(np.float32); gf = full.copy(); gf[Y1 - RY1:Y2 - RY1, X1 - RX1:X2 - RX1] = g[Y1 - y1:Y2 - y1, X1 - x1:X2 - x1]
    core = hm > .5; ring = (cv2.dilate(core.astype(np.uint8), np.ones((k, k), np.uint8)) - cv2.dilate(core.astype(np.uint8), np.ones((k2, k2), np.uint8))) > 0
    if ring.sum() > 50: gf = gf + np.clip(full[ring].mean(0) - gf[ring].mean(0), -25, 25)
    if corner:   # after the colour match, so that the correction is computed as before and only the corners change
        for e in corner_polys(rlm, s, corner): hm = np.maximum(hm, hull(e - sh, rshape, 1))
    m = cv2.GaussianBlur(hm, (0, 0), 2.5 * s)[..., None]
    out[RY1:RY2, RX1:RX2] = np.clip(m * gf + (1 - m) * full, 0, 255).astype(np.uint8)
    if region == "p" and occ is not None: out = put_back(src, out, occ)   # v3: restore the microphone pixels after the mouth paste
    return out

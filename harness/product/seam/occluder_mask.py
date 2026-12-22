"""J2: find things in front of the face that must not be moved by the jaw warp (headset mic ball and boom wire). OpenCV + numpy only, no models.
occluder_mask(frame_bgr, lm68, prior=None) -> float32 HxW in [0, 1]; 1 = keep the original pixel.
build_prior(frames_bgr, lms68) -> clip-level prior (use it: it is far steadier than single frames), or a prior with no blobs.
hold_weight(mask, lm68) -> fade the warp's flow out around the occluder; put_back(ori, out, mask) after the mouth paste (docs/research/lit/J2_occluder_protection.md).
Works only for DARK occluders (black foam mic). It does NOT handle hands, collars, pale or skin-coloured mics, or glasses."""
import cv2, numpy as np

S, CW, CH = 256.0, 384, 384                       # canonical head frame: face width (jaw point 0 to 16) = 256 px on a 384x384 canvas
RIG = list(range(27, 48))                         # nose and eyes: move with the skull, not with speech
LEVELS = (0.045, 0.08, 0.13, 0.20)                # "black" thresholds as a fraction of cheek lightness (several, so one of them separates mic from beard)
AREA = (350, 5200)                                # canonical px: mic ball size range
NEAR_MOUTH = 0.44 * S                             # a mic ball sits this close to the mouth centre; further out = hair, ear, neck shadow
OPEN = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))

def _el(r): return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))

def _ref_from(lm):
    """Canonical position of one landmark set: eye line level, face width S, nose tip at (192, 110)."""
    lm = lm.astype(np.float64); d = lm[42:48].mean(0) - lm[36:42].mean(0); a = -np.arctan2(d[1], d[0]); sc = S / max(np.linalg.norm(lm[16] - lm[0]), 1.0)
    R = sc * np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
    return (lm - lm[30]) @ R.T + np.array([192.0, 110.0])

def _canon(frame, lm, ref=None):
    """-> (lab canonical image, landmarks in canonical, frame->canonical 2x3 matrix)."""
    lm = np.asarray(lm, np.float32); ref = (_ref_from(lm) if ref is None else ref).astype(np.float32)
    M, _ = cv2.estimateAffinePartial2D(lm[RIG], ref[RIG], method=cv2.LMEDS)
    img = cv2.warpAffine(frame, M, (CW, CH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return cv2.cvtColor(img, cv2.COLOR_BGR2LAB), lm @ M[:, :2].T + M[:, 2], M

def _skin_L(lab, cl):
    vals = []
    for a, b in ((2, 31), (14, 35)):                                # cheek patches between jaw edge and nostril
        x, y = np.clip(((cl[a] + cl[b]) / 2).astype(int), 8, [CW - 9, CH - 9]); vals.append(lab[y - 8:y + 9, x - 8:x + 9, 0].ravel())
    return float(np.median(np.concatenate(vals)))

def _black(lab, thr):   # dark and colourless (mouth interior and lip shadow are reddish, so partly rejected here)
    return ((lab[..., 0] < thr) & (np.hypot(lab[..., 1].astype(np.float32) - 128, lab[..., 2].astype(np.float32) - 128) < 16)).astype(np.uint8)

def _zones(cl):
    face = np.zeros((CH, CW), np.uint8); cv2.fillConvexPoly(face, cv2.convexHull(cl[list(range(17)) + [27, 30]].astype(np.int32)), 1)
    mouth = np.zeros((CH, CW), np.uint8); cv2.fillConvexPoly(mouth, cv2.convexHull(cl[60:68].astype(np.int32)), 1)
    return cv2.dilate(face, _el(38)), cv2.dilate(mouth, _el(4))

def _blobs(lab, cl, skin):
    """Solid, convex, roughly elliptical black blobs below the nose bridge, near the face, not the mouth opening."""
    face, mouth = _zones(cl); L = lab[..., 0]; found = []
    for lev in LEVELS:
        op = cv2.morphologyEx(_black(lab, lev * skin), cv2.MORPH_OPEN, OPEN)     # opening drops beard hairs, the boom wire and thin bridges
        n, cc, st, cen = cv2.connectedComponentsWithStats(op)
        for i in range(1, n):
            x, y, w, h, area = st[i]
            if not AREA[0] <= area <= AREA[1] or x <= 1 or y <= 1 or x + w >= CW - 1 or y + h >= CH - 1: continue
            cx, cy = cen[i]
            if cy < cl[29][1] or not face[int(cy), int(cx)] or np.hypot(*(cen[i] - cl[48:68].mean(0))) > NEAR_MOUTH: continue
            comp = (cc == i).astype(np.uint8)
            if (comp & mouth).sum() > 0.3 * area: continue
            cnt = max(cv2.findContours(comp, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea)
            solidity = cv2.contourArea(cnt) / max(cv2.contourArea(cv2.convexHull(cnt)), 1.0)
            if solidity < 0.90 or len(cnt) < 5: continue
            (_, _), (d1, d2), _ = cv2.fitEllipse(cnt)
            if min(d1, d2) <= 0 or max(d1, d2) / min(d1, d2) > 2.0 or area / (np.pi * d1 * d2 / 4) < 0.86: continue
            ring = (cv2.dilate(comp, _el(7)) - cv2.dilate(comp, _el(2))) > 0
            contrast = float(np.percentile(L[ring], 60) - np.median(L[comp > 0]))
            if contrast < 0.09 * skin: continue                                   # a mic ball is darker than most of what surrounds it
            found.append({"mask": comp, "c": np.array([cx, cy]), "area": int(area), "score": solidity * min(contrast / skin, 0.5)})
    keep = []
    for b in sorted(found, key=lambda b: -b["score"]):                            # same blob found at several levels: keep the best one
        if all(np.linalg.norm(b["c"] - k["c"]) > 25 for k in keep): keep.append(b)
    return keep

def _yaw(cl): return float((cl[30][0] - (cl[0][0] + cl[16][0]) / 2) / S)          # head turn proxy: nose tip against jaw middle

def _shift(img, dx, dy, flags=cv2.INTER_NEAREST):
    return cv2.warpAffine(img, np.float32([[1, 0, dx], [0, 1, dy]]), (CW, CH), flags=flags)

def build_prior(frames, lms, min_frac=0.25, max_frames=40):
    """frames, lms: the whole clip (or any sequence). A blob must show up at the same head position in >= min_frac of the sampled frames.
    The mic is bolted to the head; lips, shadows and beard patches change shape with speech and pose."""
    idx = np.unique(np.linspace(0, len(frames) - 1, min(max_frames, len(frames))).astype(int))
    ref = _ref_from(np.asarray(lms[idx[0]])); data = []; clusters = []
    for i in idx:
        lab, cl, _ = _canon(frames[i], lms[i], ref); skin = _skin_L(lab, cl); data.append((lab, cl, skin))
        for b in _blobs(lab, cl, skin):
            b["frame"] = len(data) - 1; b["yaw"] = _yaw(cl)
            near = [c for c in clusters if np.linalg.norm(c[0]["c"] - b["c"]) < 30]
            (near[0].append(b) if near else clusters.append([b]))
    prior = {"ref": ref, "blobs": [], "wire": np.zeros((CH, CW), np.uint8), "n_frames": len(idx)}
    for c in clusters:
        frac = len({b["frame"] for b in c}) / len(idx)
        if frac < min_frac: continue
        cen = np.median([b["c"] for b in c], 0); area = np.median([b["area"] for b in c])
        rep = min(c, key=lambda b: abs(b["area"] - area) / area + np.linalg.norm(b["c"] - cen) / 30)
        ya = np.array([b["yaw"] for b in c]); P = np.array([b["c"] for b in c])
        fit = np.array([np.polyfit(ya, P[:, k], 1) for k in (0, 1)]) if len(c) >= 6 and ya.std() > 0.02 else None
        tpl = _shift(rep["mask"], *(cen - rep["c"]))
        prior["blobs"].append({"mask": tpl, "c": cen, "fit": fit, "yaw_range": (float(ya.min()), float(ya.max())), "frac": float(frac)})
    for blob in prior["blobs"]:                                                   # boom wire: thin dark line touching the ball, seen in a ball-aligned median
        stack = []
        for lab, cl, skin in data:
            d = _place(blob, lab, cl, skin)[1]; stack.append(cv2.warpAffine(lab, np.float32([[1, 0, -d[0]], [0, 1, -d[1]]]), (CW, CH), borderMode=cv2.BORDER_REPLICATE))
        med = np.median(np.stack(stack), 0).astype(np.uint8); skin = float(np.median([d[2] for d in data]))
        line = ((cv2.morphologyEx(med[..., 0], cv2.MORPH_BLACKHAT, _el(5)) > 0.14 * skin) & (med[..., 0] < 0.45 * skin)).astype(np.uint8)
        ball = cv2.dilate(blob["mask"], _el(3)); line[ball > 0] = 1
        n, cc = cv2.connectedComponents(cv2.morphologyEx(line, cv2.MORPH_CLOSE, _el(2)))
        cl0 = data[0][1]; face, mouth = _zones(cl0)
        for i in range(1, n):
            comp = cc == i
            if not (comp & (blob["mask"] > 0)).any(): continue
            wire = (comp & (ball == 0) & (face > 0) & (mouth == 0)).astype(np.uint8)
            wire[:int(cl0[29][1]) - 30] = 0
            if wire.sum() < 1800: prior["wire"] |= wire                           # more than this is beard or hair, not a wire: drop it
    return prior

def _place(blob, lab, cl, skin):
    """Find the prior ball in this frame. Expected position from head turn, then a small template search. -> (mask, offset from prior centre, score)."""
    exp = blob["c"].copy()
    if blob["fit"] is not None:
        y = np.clip(_yaw(cl), *blob["yaw_range"]); exp = np.array([np.polyval(blob["fit"][k], y) for k in (0, 1)])
    x, y, w, h = cv2.boundingRect(blob["mask"]); pad, srch = 9, 18
    tpl = np.pad(blob["mask"][y:y + h, x:x + w], pad).astype(np.float32)
    e = np.round(exp - blob["c"]).astype(int); x0, y0 = x - pad + e[0] - srch, y - pad + e[1] - srch
    yy, xx = np.mgrid[-srch:srch + 1, -srch:srch + 1]; score, best = -1.0, (srch, srch)
    sx, sy = max(x0, 0), max(y0, 0); ex, ey = min(x0 + tpl.shape[1] + 2 * srch, CW), min(y0 + tpl.shape[0] + 2 * srch, CH)
    for lev in LEVELS[1:]:                                                        # the ball's blackness differs between videos: take the best level
        big = np.zeros((tpl.shape[0] + 2 * srch, tpl.shape[1] + 2 * srch), np.float32)
        if ex > sx and ey > sy: big[sy - y0:ey - y0, sx - x0:ex - x0] = _black(lab, lev * skin)[sy:ey, sx:ex]
        res = np.nan_to_num(cv2.matchTemplate(big, tpl, cv2.TM_CCOEFF_NORMED), nan=0.0, posinf=0.0, neginf=0.0)
        _, _, _, pk = cv2.minMaxLoc((res - 0.004 * np.hypot(xx, yy)).astype(np.float32))
        if res[pk[1], pk[0]] > score: score, best = float(res[pk[1], pk[0]]), pk
    d = e + (np.array(best) - srch if score > 0.45 else 0)   # weak match (ball against black beard): trust the prediction
    return _shift(blob["mask"], d[0], d[1]), d.astype(np.float64), score

def _own_outline(lab, skin, m):
    """Black solid regions of THIS frame that mostly coincide with the placed template (not merged with beard or hair)."""
    extra = np.zeros_like(m); area = max(int(m.sum()), 1); near = cv2.dilate(m, _el(6))
    for lev in LEVELS:
        n, cc, st, _ = cv2.connectedComponentsWithStats(cv2.morphologyEx(_black(lab, lev * skin), cv2.MORPH_OPEN, _el(3)))
        for i in range(1, n):
            comp = cc == i; a = int(st[i, 4]); inside = int((comp & (near > 0)).sum())
            if 0.4 * area < a < 1.35 * area and inside > 0.93 * a and (comp & (m > 0)).sum() > 0.6 * area: extra |= comp.astype(np.uint8)
    return extra

def occluder_mask(frame, lm68, prior=None, grow=3, soft=2.0):
    """frame: BGR uint8. lm68: 68x2 landmarks of THIS frame. grow / soft: safety dilation and outer feather, canonical px."""
    lab, cl, M = _canon(frame, lm68, None if prior is None else prior["ref"]); skin = _skin_L(lab, cl)
    out = np.zeros((CH, CW), np.uint8)
    if prior is None:                                                             # single frame: blobs only (less reliable, no wire)
        for b in _blobs(lab, cl, skin): out |= b["mask"]
    else:
        L = lab[..., 0]
        for blob in prior["blobs"]:
            m, d, score = _place(blob, lab, cl, skin)
            if score > 0.45:
                m = (m & cv2.dilate(_black(lab, LEVELS[-1] * skin), _el(1))) | cv2.erode(m, _el(3)) | (cv2.dilate(m, _el(4)) & _black(lab, 0.13 * skin))
                m |= _own_outline(lab, skin, m)                                   # where the ball stands alone in this frame, use its real outline
            out |= m.astype(np.uint8)
            if prior["wire"].any():
                near = cv2.dilate(_shift(prior["wire"], d[0], d[1]), _el(6))
                thin = (cv2.morphologyEx(L, cv2.MORPH_BLACKHAT, _el(5)) > 0.12 * skin) & (L < 0.45 * skin)
                out |= (near & thin.astype(np.uint8))
    H, W = frame.shape[:2]
    if not out.any(): return np.zeros((H, W), np.float32)
    core = cv2.dilate(out, _el(grow)).astype(np.float32)
    core = np.maximum(core, cv2.GaussianBlur(cv2.dilate(core, _el(int(soft))), (0, 0), soft))   # feather outwards only; inside stays 1
    return np.clip(cv2.warpAffine(core, M, (W, H), flags=cv2.WARP_INVERSE_MAP | cv2.INTER_LINEAR), 0, 1).astype(np.float32)

def _roi(mask, pad):
    ys, xs = np.nonzero(mask > 0.02)
    return (max(xs.min() - pad, 0), max(ys.min() - pad, 0), min(xs.max() + pad + 1, mask.shape[1]), min(ys.max() + pad + 1, mask.shape[0]))

def hold_weight(mask, lm68, near=0.04, far=0.16):
    """How much to CANCEL the warp at each pixel: 1 = no movement, 0 = full movement. Multiply the warp's flow by (1 - this).
    Full hold within `near` face widths of the occluder and of the line from the mic ball to the ear (the boom), fading to none at `far`.
    A smooth fade bends a wire a little; a hard cut-out breaks it in two. `near` must exceed the largest jaw movement (else a ghost edge)."""
    H, W = mask.shape[:2]; hold = np.zeros((H, W), np.float32)
    if not (mask > 0.5).any(): return hold
    lm = np.asarray(lm68, np.float64); fw = np.linalg.norm(lm[16] - lm[0]); q = 4        # work at quarter size
    small = (cv2.resize(mask, (W // q, H // q), interpolation=cv2.INTER_AREA) > 0.25).astype(np.uint8)
    n, cc, st, cen = cv2.connectedComponentsWithStats(small)
    for i in range(1, n):                                                                 # boom: each ball to the nearer ear-level jaw point
        if st[i, 4] * q * q < (0.08 * fw) ** 2: continue
        ear = min((lm[1], lm[15]), key=lambda e: np.linalg.norm(e / q - cen[i])) / q
        cv2.line(small, tuple(int(v) for v in cen[i]), tuple(int(v) for v in ear), 1, max(int(0.04 * fw / q), 1))
    d = cv2.distanceTransform(1 - small, cv2.DIST_L2, 5) * q / fw
    t = np.clip((far - d) / (far - near), 0, 1).astype(np.float32)
    return np.maximum(cv2.resize(t * t * (3 - 2 * t), (W, H), interpolation=cv2.INTER_LINEAR), mask)

def put_back(ori, out, mask):
    """Original pixels of ori wherever mask is set. Call again after the mouth paste, so the paste cannot cover or smear the occluder."""
    if not (mask > 0.02).any(): return out
    x1, y1, x2, y2 = _roi(mask, 2); res = out.copy(); m = mask[y1:y2, x1:x2, None]
    res[y1:y2, x1:x2] = np.clip(m * ori[y1:y2, x1:x2] + (1 - m) * out[y1:y2, x1:x2] + 0.5, 0, 255).astype(np.uint8)
    return res

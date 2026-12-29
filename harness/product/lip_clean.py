"""Clean-up of faces drawn in few passes, with plain picture processing (no model draws anything).  Lips are found with MediaPipe's face mesh (Apache-2.0).
hold_colour: each lip keeps the middle colour of the 9 pictures around it (doc 103: fixed the one-pass lip that switched colour; typical jump 1.8 to 0.3).
soften: the lips slightly blurred (the owner's idea: less crisp may read as less twitchy).  Not yet in the app."""
import cv2, numpy as np, mediapipe as mp

UPPER = [61, 185, 40, 39, 37, 0, 267, 269, 270, 409, 291, 308, 415, 310, 311, 312, 13, 82, 81, 80, 191, 78]
LOWER = [291, 375, 321, 405, 314, 17, 84, 181, 91, 146, 61, 78, 95, 88, 178, 87, 14, 317, 402, 318, 324, 308]


def lip_masks(F):
    """F: drawn faces (n, H, W, 3), BGR.  Returns for each picture {name: mask}."""
    fm = mp.solutions.face_mesh.FaceMesh(static_image_mode=False, max_num_faces=1, refine_landmarks=False, min_detection_confidence=.3); out = []; last = None; H, W = F.shape[1:3]
    for f in F:
        r = fm.process(cv2.copyMakeBorder(f, 120, 120, 120, 120, cv2.BORDER_REPLICATE)[..., ::-1].copy())
        if r.multi_face_landmarks: last = np.array([(q.x * (W + 240) - 120, q.y * (H + 240) - 120) for q in r.multi_face_landmarks[0].landmark])
        m = {}
        for k, ids in (("upper", UPPER), ("lower", LOWER)):
            z = np.zeros((H, W), np.uint8)
            if last is not None: cv2.fillPoly(z, [np.round(last[ids]).astype(np.int32)], 1)
            m[k] = z > 0
        out.append(m)
    return out


def hold_colour(F, masks=None):
    F = np.ascontiguousarray(F); masks = masks or lip_masks(F); lab = [cv2.cvtColor(f.astype(np.float32) / 255, cv2.COLOR_BGR2LAB) for f in F]; out = [l.copy() for l in lab]
    for k in ("upper", "lower"):
        v = np.array([l[m[k]].mean(0) if m[k].sum() > 150 else [np.nan] * 3 for l, m in zip(lab, masks)])
        for i, m in enumerate(masks):
            near = v[max(0, i - 4):i + 5]; near = near[~np.isnan(near[:, 0])]
            if np.isnan(v[i]).any() or not len(near): continue
            soft = cv2.GaussianBlur(cv2.dilate(m[k].astype(np.float32), np.ones((5, 5), np.uint8)), (0, 0), 3)[..., None]; out[i] += soft * np.clip(np.median(near, 0) - v[i], -15, 15).astype(np.float32)
    return np.stack([(np.clip(cv2.cvtColor(l, cv2.COLOR_LAB2BGR), 0, 1) * 255).round().astype(np.uint8) for l in out])


def soften(F, sigma=1.4, masks=None):
    F = np.ascontiguousarray(F); masks = masks or lip_masks(F); out = F.copy()
    for i, (f, m) in enumerate(zip(F, masks)):
        a = cv2.GaussianBlur(cv2.dilate((m["upper"] | m["lower"]).astype(np.float32), np.ones((13, 13), np.uint8)), (0, 0), 5)[..., None]; out[i] = (f * (1 - a) + cv2.GaussianBlur(f, (0, 0), sigma) * a + .5).astype(np.uint8)
    return out

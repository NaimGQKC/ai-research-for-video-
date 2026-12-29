"""Put the fine grain of the filmed skin (stubble, pores, freckles) back onto the drawn chin.  The drawing keeps its own colours and shapes; only the finest layer below the
lower lip is taken from the footage, warped smoothly onto the drawn shape.  Nothing is specific to a person: it uses whatever grain that footage has.  Not yet in the app."""
import cv2, numpy as np, mediapipe as mp

LIP_LOW = [61, 146, 91, 181, 84, 17, 314, 405, 321, 375, 291]; JAW = [288, 397, 365, 379, 378, 400, 377, 152, 148, 176, 149, 150, 136, 172, 58]


def restore(F, frames, M, gain=1.1):
    """F: drawn faces (n, H, W, 3), BGR.  frames: the filmed pictures, BGR.  M: each face's affine from picture to face.  Returns new faces, the area changed per face, faces found."""
    H, W = F.shape[1:3]; fm = mp.solutions.face_mesh.FaceMesh(static_image_mode=False, max_num_faces=1, refine_landmarks=False, min_detection_confidence=.3)
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); gy, gx = np.mgrid[0:H, 0:W].astype(np.float32)
    fine = lambda g: g - cv2.GaussianBlur(g, (0, 0), 1.6); out = F.copy(); masks = []; found = 0; last = None
    for i, d in enumerate(F):
        r = fm.process(cv2.copyMakeBorder(d, 120, 120, 120, 120, cv2.BORDER_REPLICATE)[..., ::-1].copy())
        if r.multi_face_landmarks: last = np.array([(q.x * (W + 240) - 120, q.y * (H + 240) - 120) for q in r.multi_face_landmarks[0].landmark]); found += 1
        if last is None: masks.append(np.zeros((H, W), np.float32)); continue
        m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.round(np.vstack([last[LIP_LOW] + (0, H * .018), last[JAW] + (0, H * .014)])).astype(np.int32)], 255)
        m = cv2.GaussianBlur(cv2.erode(m, np.ones((5, 5), np.uint8)), (0, 0), 5).astype(np.float32) / 255; masks.append(m)
        o = cv2.warpAffine(frames[min(i, len(frames) - 1)], M[i], (W, H), flags=cv2.INTER_CUBIC)
        gd, go = cv2.cvtColor(d, cv2.COLOR_BGR2GRAY), cv2.cvtColor(o, cv2.COLOR_BGR2GRAY)
        fl = cv2.GaussianBlur(dis.calc(cv2.GaussianBlur(gd, (0, 0), 2), cv2.GaussianBlur(go, (0, 0), 2), None), (0, 0), 9)
        w = cv2.remap(go, gx + fl[..., 0], gy + fl[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
        add = np.clip(gain * fine(w), -24, 16) - fine(gd.astype(np.float32))   # clipped: a mismatched edge must not print a second outline
        out[i] = np.clip(d + (m * add)[..., None], 0, 255).astype(np.uint8)
    return out, masks, found

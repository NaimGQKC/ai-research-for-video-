"""When the voice is silent the drawing often holds the mouth open and fidgets.  In each quiet stretch, give the faces the nearest well-closed drawn mouth of the same clip,
eased in and out.  Works on the aligned faces, so the head keeps moving.  Nothing is specific to a person or language.  Not yet in the app."""
import cv2, numpy as np, mediapipe as mp

LIPS = [61, 185, 40, 39, 37, 0, 267, 269, 270, 409, 291, 375, 321, 405, 314, 17, 84, 181, 91, 146]


def marks(F):
    fm = mp.solutions.face_mesh.FaceMesh(static_image_mode=False, max_num_faces=1, min_detection_confidence=.3); out = []; H, W = F.shape[1:3]
    for f in F:
        r = fm.process(cv2.copyMakeBorder(f, 120, 120, 120, 120, cv2.BORDER_REPLICATE)[..., ::-1].copy())
        out.append(np.array([(q.x * (W + 240) - 120, q.y * (H + 240) - 120) for q in r.multi_face_landmarks[0].landmark]) if r.multi_face_landmarks else out[-1])
    return np.stack(out)


def quiet_stretches(x, sr, n, fps=25, least=.24, db=-40):
    """Picture numbers [i, j) where the voice stays under `db` for at least `least` seconds."""
    w = int(sr * .04); q = np.array([20 * np.log10(np.sqrt((x[max(int(i / fps * sr) - w, 0):int((i + 1) / fps * sr) + w] ** 2).mean() + 1e-12) + 1e-9) < db if int(i / fps * sr) - w < len(x) else True for i in range(n)])
    e = np.flatnonzero(np.diff(np.r_[0, q.astype(int), 0])); return [(a, b) for a, b in zip(e[::2], e[1::2]) if b - a >= least * fps]


def rest(F, x, sr, ease=4):
    """F: drawn faces (n, H, W, 3), BGR.  x: the voice, mono, at sr.  Returns new faces and the stretches that were changed."""
    P = marks(F); n, H, W = len(F), F.shape[1], F.shape[2]; eye = np.linalg.norm(P[:, 33] - P[:, 263], axis=1); opn = np.linalg.norm(P[:, 13] - P[:, 14], axis=1) / eye
    closed = np.flatnonzero(opn <= max(np.quantile(opn, .08), opn.min() + .005)); runs = quiet_stretches(x, sr, n); out = F.copy()
    for a, b in runs:
        k = int(closed[np.argmin(np.abs(closed - (a + b) / 2))]); src = F[k]
        for i in range(max(a, 0), min(b, n)):
            move = cv2.estimateAffinePartial2D(P[k][[33, 263, 2, 234, 454]].astype(np.float32), P[i][[33, 263, 2, 234, 454]].astype(np.float32))[0]   # by points that the mouth does not move
            warped = cv2.warpAffine(src, move, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
            m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.round(P[i][LIPS]).astype(np.int32)], 255); cv2.fillPoly(m, [np.round(cv2.transform(P[k][LIPS][None], move)[0]).astype(np.int32)], 255)
            r = max(3, int(.045 * W)) | 1; m = cv2.GaussianBlur(cv2.dilate(m, np.ones((r, r), np.uint8)), (0, 0), r / 2).astype(np.float32) / 255
            ring = (m > .02) & (m < .3); warped = np.clip(warped.astype(np.float32) + (F[i][ring].astype(np.float32).mean(0) - warped[ring].astype(np.float32).mean(0)), 0, 255)   # same light as this picture
            t = min(1.0, (i - a + 1) / ease if a else 1.0, (b - i) / ease if b < n else 1.0); m = (m * t)[..., None]; out[i] = (m * warped + (1 - m) * F[i]).astype(np.uint8)
    return out, runs

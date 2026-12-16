"""Does the mouth 'hover' / move erratically relative to the rest of the face?
For each video: MediaPipe FaceMesh landmarks per frame; express the mouth in a face-fixed frame built from the two outer eye corners
(origin = eye midpoint, x along the eye line, unit = eye distance), so head movement and zoom cancel.
Metrics (lower = steadier, compare against REAL speakers):
  mouth_y_accel   RMS second difference of the mouth-centre vertical position   (jerkiness of up/down motion)
  mouth_x_accel   same for horizontal position                                    (sideways wobble)
  width_accel     RMS second difference of mouth width (corner to corner)        (pulsing of mouth size)
  mouth_width     mean mouth width / eye distance                                 (too narrow = pursed mouth)
  nose_mouth      mean nose-tip to mouth-centre distance / eye distance, and its accel (mouth floating up/down vs nose)
Usage: python mouth_stability.py out.csv label=path.mp4 ...
"""
import sys, csv, numpy as np, cv2
import mediapipe as mp

R_EYE, L_EYE, NOSE = 33, 263, 4
M_UP, M_LO, M_L, M_R = 13, 14, 61, 291


def series(path):
    fm = mp.solutions.face_mesh.FaceMesh(static_image_mode=False, max_num_faces=1, refine_landmarks=False,
                                         min_detection_confidence=0.5, min_tracking_confidence=0.5)
    cap = cv2.VideoCapture(path); rows = []
    while True:
        ok, f = cap.read()
        if not ok: break
        r = fm.process(cv2.cvtColor(f, cv2.COLOR_BGR2RGB))
        if not r.multi_face_landmarks: rows.append(None); continue
        h, w = f.shape[:2]; P = np.array([[l.x * w, l.y * h] for l in r.multi_face_landmarks[0].landmark])
        o = (P[R_EYE] + P[L_EYE]) / 2; ex = P[L_EYE] - P[R_EYE]; d = np.linalg.norm(ex); ux = ex / d; uy = np.array([-ux[1], ux[0]])
        loc = lambda p: np.array([np.dot(p - o, ux), np.dot(p - o, uy)]) / d
        mc = loc((P[M_UP] + P[M_LO]) / 2); ml, mr = loc(P[M_L]), loc(P[M_R]); nz = loc(P[NOSE])
        rows.append([mc[0], mc[1], np.linalg.norm(mr - ml), np.linalg.norm(mc - nz)])
    return np.array([r for r in rows if r is not None]), len(rows)


def accel(x): return float(np.sqrt(np.mean(np.diff(x, 2) ** 2)))


def metrics(path):
    S, n = series(path)
    if len(S) < 20: return None
    return dict(frames=n, tracked=len(S), mouth_y_accel=accel(S[:, 1]), mouth_x_accel=accel(S[:, 0]), width_accel=accel(S[:, 2]),
                mouth_width=float(S[:, 2].mean()), nose_mouth=float(S[:, 3].mean()), nose_mouth_accel=accel(S[:, 3]))


if __name__ == "__main__":
    out = sys.argv[1]; rows = []
    for a in sys.argv[2:]:
        label, path = a.split("=", 1); m = metrics(path)
        if m: rows.append(dict(run=label, **m)); print("OK", label, {k: round(v, 4) for k, v in m.items()}, flush=True)
        else: print("SKIP", label, flush=True)
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

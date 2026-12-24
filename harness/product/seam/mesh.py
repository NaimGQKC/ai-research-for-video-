"""Face points for P45 (CPU, syncnet env): MediaPipe mesh on the made and on the real aligned faces of a run.  mesh.py RUN VIDEO [RUN VIDEO ...]  -> runs/RUN/mesh.npz (made, real: frames x 468 x 2, aligned-face pixels)"""
import sys
import cv2, numpy as np, mediapipe as mp
W = "C:/Users/anaim/ai-video-work/runs/"; PAD = 90
def points(frames):   # frames BGR; a border is added because the crop is tight
    fm = mp.solutions.face_mesh.FaceMesh(static_image_mode=False, max_num_faces=1, refine_landmarks=False, min_detection_confidence=.4, min_tracking_confidence=.4); out = []
    for f in frames:
        g = cv2.copyMakeBorder(f, PAD, PAD, PAD, PAD, cv2.BORDER_REPLICATE); r = fm.process(cv2.cvtColor(g, cv2.COLOR_BGR2RGB)); h, w = g.shape[:2]
        out.append(np.array([[q.x * w - PAD, q.y * h - PAD] for q in r.multi_face_landmarks[0].landmark], np.float32) if r.multi_face_landmarks else np.full((468, 2), np.nan, np.float32))
    return np.stack(out)
for run, vid in zip(sys.argv[1::2], sys.argv[2::2]):
    z = np.load(W + run + "/raw.npz"); F, M = z["faces"], z["mats"]; h, w = F.shape[1:3]; c = cv2.VideoCapture(vid); S = []
    while len(S) < len(F):
        ok, f = c.read()
        if not ok: break
        S.append(f)
    n = len(S); a = points([f[:, :, ::-1].copy() for f in F[:n]]); b = points([cv2.warpAffine(S[k], M[k], (w, h), borderMode=cv2.BORDER_REPLICATE) for k in range(n)]); np.savez(W + run + "/mesh.npz", made=a, real=b); print("MESH", run, n, "missing", int(np.isnan(a[:, 0, 0]).sum()), int(np.isnan(b[:, 0, 0]).sum()), flush=True)

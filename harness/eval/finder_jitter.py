"""How steadily does each face finder place the cut around the face?  Same pictures, InsightFace (the old one; research use only) against product/face_free.py
(the replacement since 27 December).  The cut is made as LatentSync makes it (two brow centres and the nose, rounded, lightly smoothed over time).
Jitter: back-and-forth movement of the spot where the mouth lands, per cent of the eye distance.  python finder_jitter.py  (latentsync16, from ai-video-work/LatentSync16)"""
import json, os, sys, cv2, numpy as np
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/product"; sys.path[:0] = [os.getcwd(), R]
import face_free
from latentsync.utils.face_detector import FaceDetector as Old
from latentsync.utils.affine_transform import AlignRestore
W = "C:/Users/anaim/ai-video-work/"; C = {c["name"]: c for f in ("p38", "p38b") for c in json.load(open(W + f"p31/{f}.json"))}
CLIPS = [(n[len("p38_ls_"):], c["video"]) for n, c in C.items() if n.startswith("p38_ls_n38_") and os.path.exists(W + "runs/p40_far_" + n[7:] + "/raw.npz")]
CLIPS += [("four_" + n, W + f"pairs/faces/{n}.mp4") for n in ("es_jordi", "es_jesus", "es_marta", "en_omar")]
AR = AlignRestore(resolution=512, device="cpu"); old = Old(device="cuda"); out = {}


def path(det, frames):
    bias = None; P = []; S = []
    for im in frames:
        _, lm = det(im)
        if lm is None: return None
        pts = np.round([lm[[43, 48, 49, 51, 50]].mean(0), lm[101:106].mean(0), lm[[74, 77, 83, 86]].mean(0)])
        M, bias = AR.transformation_from_points(pts, AR.face_template, True, bias); inv = cv2.invertAffineTransform(np.asarray(M, np.float64)); t = np.asarray(AR.face_template, np.float64)
        spot = t[2] + (t[2] - (t[0] + t[1]) / 2) * .9   # below the nose, where the mouth is
        P.append(inv[:, :2] @ spot + inv[:, 2]); S.append(np.linalg.norm(inv[:, 0]) * np.linalg.norm(t[1] - t[0]))
    return np.array(P), np.array(S)


for name, video in CLIPS:
    c = cv2.VideoCapture(video); F = []
    while True:
        ok, im = c.read()
        if not ok: break
        F.append(im[..., ::-1].copy())
    a, b = path(old, F), path(face_free.FaceDetector(), F)
    if a is None or b is None: print("RESULT", name, "face not found by", "the old one" if a is None else "the new one", flush=True); continue
    eye = a[1].mean() * 1.0; j = lambda P: 100 * np.linalg.norm(P[2:] - 2 * P[1:-1] + P[:-2], axis=1).mean() / eye; off = 100 * np.linalg.norm(a[0] - b[0], axis=1); out[name] = (j(a[0]), j(b[0]))
    print(f"RESULT {name:28s} jitter old {out[name][0]:.2f}  new {out[name][1]:.2f}   places differ by {off.mean() / eye:.1f} % of eye distance, sizes by {100 * (b[1].mean() / a[1].mean() - 1):+.1f} %", flush=True)
A = np.array(list(out.values())); print(f"RESULT all {len(A)} clips: jitter old {A[:, 0].mean():.2f}, new {A[:, 1].mean():.2f}; new is shakier in {int((A[:, 1] > A[:, 0]).sum())} of {len(A)}")

"""Face finder for LatentSync without InsightFace (its models may not be used commercially).  Google's face mesh, inside the mediapipe package (Apache 2.0); processor only, nothing is downloaded.
Same call as latentsync.utils.face_detector.FaceDetector: RGB frame -> (box, 106 points); only the points LatentSync reads are filled: both eyebrows and four nose points.  One object per video: the mesh follows the face from frame to frame.
Use: LS_FACE=free for profile_latentsync.py, or install() before latentsync is imported.  Test: docs/research/71-free-face-finder.md"""
import sys, types
import numpy as np
# the same places on the face as LatentSync's points, picked by hand from the two published point maps; the outermost brow point was left out after a look at 6 practice videos (doc 71)
BROW_A = [63, 105, 66, 107, 46, 53, 52, 65, 55]          # the person's right eyebrow (left in the picture), upper and lower edge, without the outermost upper point
BROW_B = [293, 334, 296, 336, 276, 283, 282, 295, 285]
NOSE = [5, 4, 129, 358]                                      # lower bridge, tip, both nostril wings
class FaceDetector:
    def __init__(s, device=None, refine=False, static=False): s.k = dict(static_image_mode=static, max_num_faces=1, refine_landmarks=refine, min_detection_confidence=.5, min_tracking_confidence=.5); s.mesh = s.det = s.one = None; s.shape = None
    def _run(s, mesh, im):
        r = mesh.process(im).multi_face_landmarks; h, w = im.shape[:2]
        return np.array([(p.x * w, p.y * h) for p in r[0].landmark], np.float64) if r else None
    def points(s, im):   # RGB -> (468 or 478, 2) or None
        import mediapipe as mp
        im = np.ascontiguousarray(im)
        if s.mesh is None or s.shape != im.shape: s.mesh = mp.solutions.face_mesh.FaceMesh(**s.k); s.shape = im.shape
        P = s._run(s.mesh, im)
        if P is None:   # small or far face: find it with the long-range finder, then look at an enlarged cut-out
            if s.det is None: s.det = mp.solutions.face_detection.FaceDetection(model_selection=1, min_detection_confidence=.5); s.one = mp.solutions.face_mesh.FaceMesh(**{**s.k, "static_image_mode": True})
            D = s.det.process(im).detections
            if not D: return None
            h, w = im.shape[:2]; b = max((d.location_data.relative_bounding_box for d in D), key=lambda b: b.width * b.height); c = np.array([(b.xmin + b.width / 2) * w, (b.ymin + b.height / 2) * h]); r = max(b.width * w, b.height * h)
            x0, y0 = np.maximum(c - r, 0).astype(int); x1, y1 = (min(w, int(c[0] + r)), min(h, int(c[1] + r))); P = s._run(s.one, np.ascontiguousarray(im[y0:y1, x0:x1]))
            if P is not None: P = P + (x0, y0)
        return P
    def __call__(s, im, threshold=None):
        P = s.points(im)
        if P is None: return None, None
        L = np.zeros((106, 2)); L[[43, 48, 49, 51, 50]] = P[BROW_A].mean(0); L[101:106] = P[BROW_B].mean(0); L[[74, 77, 83, 86]] = P[NOSE].mean(0)
        return (*np.maximum(P.min(0), 0).astype(int), *P.max(0).astype(int)), L
def install():   # LatentSync then never sees InsightFace
    m = types.ModuleType("latentsync.utils.face_detector"); m.FaceDetector = FaceDetector; sys.modules["latentsync.utils.face_detector"] = m

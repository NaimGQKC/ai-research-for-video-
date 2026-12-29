"""Once per person: read their footage (25 pictures a second) and store the face points the video program needs.  syncnet python, processor only.   person.py VIDEO NAME
Free for commercial use: only MediaPipe (Apache 2.0), no DWPose, no S3FD, no InsightFace.  Writes seam/dump/NAME.npz with the same names as before (real_lm, video, fps, start)."""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import tv_paths
import os, sys, cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); from landmarks_mp import LandmarksMP
v, name = sys.argv[1:3]; c = cv2.VideoCapture(v); fps = c.get(5); assert abs(fps - 25) < .01, f"needs 25 pictures a second, has {fps}"; L, miss = [], 0
with LandmarksMP() as det:
    while True:
        ok, f = c.read()
        if not ok: break
        p = det(f)
        if p is None: miss += 1; p = L[-1] if L else None
        L.append(p)
first = next(p for p in L if p is not None); L = np.array([first if p is None else p for p in L]); out = f"{tv_paths.WORK}seam/dump/{name}.npz"
assert miss <= .02 * len(L), f"no face in {miss} of {len(L)} pictures"
np.savez(out, real_lm=L.round().astype(np.int32), start=0, fps=25.0, video=v); print(name, "pictures", len(L), "without a face", miss)

"""P59 (CPU): one fixed colour correction for the cheeks of a clip.  steady.py RUN VIDEO TO   map = mean over the clip of blurred(made - footage) in the aligned face, cheeks only; subtracted from every frame, so it adds no movement."""
import os, sys
import cv2, numpy as np
from calm import cheek
W = "C:/Users/anaim/ai-video-work/runs/"
run, vid, to = sys.argv[1:]; z = np.load(W + run + "/raw.npz"); F, M = z["faces"], z["mats"]; h, w = F.shape[1:3]; q = 4; c = cv2.VideoCapture(vid); D = []
for k in range(len(F)):
    ok, s = c.read()
    if not ok: break
    d = F[k][:, :, ::-1].astype(np.float32) - cv2.warpAffine(s, M[k], (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); D.append(cv2.resize(d, (w // q, h // q), interpolation=cv2.INTER_AREA))
D = np.stack(D); C = cheek(h // q, w // q)[..., None]; s = .03 * w / q; bl = lambda x: cv2.GaussianBlur(x, (0, 0), s); T = bl(np.median(D, 0) * C) / (bl(np.repeat(C, 3, 2)) + 1e-3) * C   # median: a passing shadow or hand does not count
lo = np.stack([cv2.GaussianBlur(d, (0, 0), s) for d in D]); m = C[..., 0] > .5; print("slow difference on the cheeks, B G R: fixed part", T[m].mean(0).round(2), " size of fixed part", np.abs(T[m]).mean().round(2), " size of all", np.abs(lo[:, m]).mean().round(2), " left after", np.abs((lo - T)[:, m]).mean().round(2))
T = cv2.resize(T, (w, h), interpolation=cv2.INTER_CUBIC)[:, :, ::-1]; G = np.stack([(f - T).clip(0, 255).round().astype(np.uint8) for f in F]); os.makedirs(W + to, exist_ok=True); np.savez(W + to + "/raw.npz", faces=G, mats=M); print("STEADY", to, len(D))

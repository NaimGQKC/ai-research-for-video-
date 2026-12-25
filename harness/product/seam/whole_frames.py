"""Whole finished frames side by side, to catch faults outside the face.  whole_frames.py OUTDIR ARM1=RUNPREFIX ARM2=RUNPREFIX ID...
Per clip one sheet: footage / ARM1 / ARM2 in three frames (widest mouth, and the two frames where ARM1 and ARM2 differ most), both arms pasted inside the face outline.  Prints the mean change ARM2-ARM1 outside the outline."""
import os, sys, cv2, numpy as np
import p32_render as p
from lab import load
out = sys.argv[1]; arms = [a.split("=") for a in sys.argv[2:4]]; os.makedirs(out, exist_ok=True)
for i in sys.argv[4:]:
    D = load(p.DUMP, i); A, B = (p.render_ls(D, i, r, face=True) for _, r in arms); lm = np.asarray(D["real_lm"]); n = min(len(A), len(B), len(D["frames"]))
    gap = np.linalg.norm(lm[:n, 62] - lm[:n, 66], axis=1); d = np.array([np.abs(A[k].astype(np.int16) - B[k]).mean() for k in range(n)]); first = int(gap.argmax()); K = [first] + [int(k) for k in np.argsort(-d) if abs(k - first) > 8][:1]
    K += [int(k) for k in np.argsort(-d) if min(abs(k - q) for q in K) > 8][:1]
    o = [np.abs(A[k].astype(np.float32) - B[k])[p.face_only(lm[k], A[k].shape) < .01].mean() for k in K]
    h, w = A[0].shape[:2]; W2 = 620; H2 = int(h * W2 / w); rows = []
    for k in K:
        c = [cv2.resize(x, (W2, H2), interpolation=cv2.INTER_AREA) for x in (D["frames"][k], A[k], B[k])]
        for x, t in zip(c, ("footage", arms[0][0], arms[1][0])): cv2.putText(x, f"{t} {k}", (8, 26), 0, .8, (0, 0, 0), 4); cv2.putText(x, f"{t} {k}", (8, 26), 0, .8, (255, 255, 255), 2)
        rows.append(np.hstack(c))
    cv2.imwrite(f"{out}/{i}.jpg", np.vstack(rows), [1, 90]); print("LOOK", i, K, "outside the outline", np.round(o, 3), flush=True)

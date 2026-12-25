"""P59 check: total shading movement on the cheeks, aligned faces: mean change per frame of the blurred brightness.  p59_move.py VIDEO RUN...  frames 192-392"""
import sys; sys.path.insert(0, "C:/Users/anaim/ai-research-for-video-/harness/product/seam")
import cv2, numpy as np
from calm import cheek
W = "C:/Users/anaim/ai-video-work/runs/"; vid, *RUN = sys.argv[1:]; c = cv2.VideoCapture(vid); S = [c.read()[1] for _ in range(392)][192:]
def mv(G):
    h, w = G[0].shape; m = cheek(h, w) > .5; L = [cv2.GaussianBlur(g.astype(np.float32), (0, 0), .02 * w)[m] for g in G]; return np.mean([np.abs(a - b).mean() for a, b in zip(L[1:], L[:-1])])
for r in RUN:
    z = np.load(W + r + "/raw.npz"); F, M = z["faces"][192:392], z["mats"][192:392]; h, w = F.shape[1:3]
    if r == RUN[0]: print("footage", round(mv([cv2.cvtColor(cv2.warpAffine(s, m, (w, h), borderMode=cv2.BORDER_REPLICATE), 6) for s, m in zip(S, M)]), 3))
    print(r, round(mv([cv2.cvtColor(f, 7) for f in F]), 3))

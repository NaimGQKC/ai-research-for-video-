"""P59 look: slow colour and shading on the cheeks against the footage, final frames (doc 62). p59_colour.py RUN...  me45b frames 192-392, every 4th. Lab units; patch detail 8-24 px = blotches"""
import sys; sys.path.insert(0, "C:/Users/anaim/ai-research-for-video-/harness/product/seam")
import cv2, numpy as np
import p32_render as p
W = p.W; K = list(range(192, 392, 4)); L = np.load(p.DUMP + "/me45.npz")["real_lm"][363:].astype(np.float32); c = cv2.VideoCapture(W + "long/me_me45b_in.mp4"); S = [c.read()[1] for _ in range(392)]; S = [S[k] for k in K]; load = np.load
def pt(l): f = np.linalg.norm(l[16] - l[0]); return f, dict(left_cheek=(l[3] + l[31]) / 2, right_cheek=(l[13] + l[35]) / 2, chin=(l[8] + l[57]) / 2)
def go(F):
    o = []
    for f, k in zip(F, K):
        x = cv2.cvtColor(f.astype(np.float32) / 255, cv2.COLOR_BGR2LAB); s, q = pt(L[k]); r = []
        for n in q: z = np.zeros(f.shape[:2], np.uint8); cv2.circle(z, tuple(int(v) for v in q[n]), int(s * .07), 1, -1); r.append(x[z > 0].mean(0))
        o.append(r)
    return np.array(o)
R = go(S)
for r in sys.argv[1:]:
    q = load(W + f"runs/{r}/raw.npz"); X, M = q["faces"][K], q["mats"][K]; np.load = lambda *_, **__: {"faces": X, "mats": M}
    V = p.render_ls(dict(frames=[s.copy() for s in S], res=np.zeros(len(K)), real_lm=L[K]), "x", "x", face=True); np.load = load; d = go(V) - R
    for j, n in enumerate(("left_cheek", "right_cheek", "chin")): print(f"{r:11s} {n:11s} minus footage L {d[:, j, 0].mean():+.2f} red {d[:, j, 1].mean():+.2f} yellow {d[:, j, 2].mean():+.2f}   frame-to-frame wobble, std of L {d[:, j, 0].std():.2f} red {d[:, j, 1].std():.2f}")

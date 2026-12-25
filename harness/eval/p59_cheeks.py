"""P59 look: detail per face part against the footage, final frames of the owner's clip (doc 62). p59_cheeks.py OUT.jpg RUN...   frames 192-392 of me45b, every 8th"""
import sys; sys.path.insert(0, "C:/Users/anaim/ai-research-for-video-/harness/product/seam")
import cv2, numpy as np
import p32_render as p
W = p.W; out, *RUN = sys.argv[1:]; K = list(range(192, 392, 8)); L = np.load(p.DUMP + "/me45.npz")["real_lm"][363:].astype(np.float32); c = cv2.VideoCapture(W + "long/me_me45b_in.mp4"); S = [c.read()[1] for _ in range(392)]; S = [S[k] for k in K]
b = lambda g, a, d: np.abs(cv2.GaussianBlur(g, (0, 0), a) - cv2.GaussianBlur(g, (0, 0), d))
def parts(l, sh):
    f = np.linalg.norm(l[16] - l[0]); m = {}
    for n, q in dict(left_cheek=(l[3] + l[31]) / 2, right_cheek=(l[13] + l[35]) / 2, chin=(l[8] + l[57]) / 2, forehead=(l[21] + l[22]) / 2 - [0, f * .12]).items():
        z = np.zeros(sh, np.uint8); cv2.circle(z, tuple(int(v) for v in q), int(f * .07), 1, -1); m[n] = z > 0
    return m
def D(F): return {n: np.array([[b(cv2.cvtColor(f, 6).astype(np.float32), *s)[parts(L[k], f.shape[:2])[n]].mean() for s in ((.8, 1.6), (1.6, 4))] for f, k in zip(F, K)]) for n in ("left_cheek", "right_cheek", "chin", "forehead")}
R = D(S); V = {}; load = np.load
for r in RUN:
    q = load(W + f"runs/{r}/raw.npz"); X, M = q["faces"][K], q["mats"][K]; np.load = lambda *_, **__: {"faces": X, "mats": M}
    V[r] = p.render_ls(dict(frames=[s.copy() for s in S], res=np.zeros(len(K)), real_lm=L[K]), "x", "x", face=True); np.load = load; y = D(V[r]); print(f"{r:12s}", {n: (y[n] / R[n]).mean(0).round(2).tolist() for n in y}, "fine, medium against footage")
def cut(f, l): x0, x1, y0, y1 = int(l[0, 0]) - 10, int(l[16, 0]) + 10, int(l[28, 1]), int(l[8, 1]) + 30; return cv2.resize(f[max(0, y0):y1, max(0, x0):x1], (520, 440), interpolation=cv2.INTER_CUBIC)
J = (3, 12, 20); cv2.imwrite(out, np.vstack([np.hstack([cut(F[j], L[K[j]]) for j in J]) for F in [S] + [V[r] for r in RUN[-1:]]]), [1, 95])

"""P37: is fine detail around the lips lost more when the head moves?  Per frame: head speed (nose + eye landmarks, face widths per second) against detail left (share of the real frame's)."""
import csv, cv2, numpy as np
W = "C:/Users/anaim/ai-video-work/"; i = "long_omar"; z = np.load(W + f"seam/dump/{i}.npz"); L, G, B = z["real_lm"].astype(float), z["glm"].astype(float), z["boxes"]; n = len(L); C = {"real": cv2.VideoCapture(W + f"long/cut_{i}.mp4"), "draft": cv2.VideoCapture(W + f"p34/draft_{i}.mp4"), "mix": cv2.VideoCapture(W + f"long/{i}.mp4")}
c = L[:, 27:48].mean(1); wd = np.median(B[:, 2] - B[:, 0]); s = wd / 256; c = np.stack([np.convolve(np.pad(c[:, a], 2, mode="edge"), np.ones(5) / 5, "valid") for a in (0, 1)], 1); sp = np.r_[0, np.linalg.norm(np.diff(c, axis=0), axis=1)] * 25 / wd
def hp(f): g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32); return np.abs(cv2.GaussianBlur(g, (0, 0), .8 * s) - cv2.GaussianBlur(g, (0, 0), 2.5 * s))
R = []
for k in range(n):
    f = {a: v.read()[1] for a, v in C.items()}; p = np.concatenate([L[k, 2:15], L[k, 27:36]]); x1, y1 = np.maximum(p.min(0).astype(int) - 10, 0); x2, y2 = p.max(0).astype(int) + 10; m = np.zeros((y2 - y1, x2 - x1), np.uint8); lips = m.copy()
    cv2.fillPoly(m, [(np.concatenate([L[k, 31:36], L[k, [54, 11, 10, 9, 8, 7, 6, 5, 48]]]) - [x1, y1]).astype(np.int32)], 1); [cv2.fillConvexPoly(lips, cv2.convexHull((q[k, 48:68] - [x1, y1]).astype(np.int32)), 1) for q in (L, G)]; m = m[:min(y2, 720) - y1] > 0; lips = cv2.dilate(lips, np.ones((int(9 * s),) * 2, np.uint8))[:m.shape[0]]; m &= lips == 0
    h = {a: hp(v[y1:y2, x1:x2]) for a, v in f.items()}; R.append([k, sp[k], h["real"][m].mean(), h["draft"][m].mean() / h["real"][m].mean(), h["mix"][m].mean() / h["real"][m].mean()])
R = np.array(R); csv.writer(open("results/round3/p37_motion.csv", "w", newline="")).writerows([["frame", "speed", "real_detail", "draft_share", "mix_share"], *[[int(r[0]), *[round(float(x), 4) for x in r[1:]]] for r in R]])
q = np.quantile(R[:, 1], [.25, .5, .75, .9]); print("speed quartiles", q.round(3)); e = [-1, *q, 9]
for a, b in zip(e, e[1:]): m = (R[:, 1] > a) & (R[:, 1] <= b); print(f"speed {a:.2f}-{b:.2f} n={m.sum()} real detail {R[m, 2].mean():.2f} draft {R[m, 3].mean():.2f} mix {R[m, 4].mean():.2f} mix detail left {(R[m, 2] * R[m, 4]).mean():.2f}")
rk = lambda x: x.argsort().argsort(); print("rank correlation speed vs mix share", round(np.corrcoef(rk(R[:, 1]), rk(R[:, 4]))[0, 1], 2), "draft", round(np.corrcoef(rk(R[:, 1]), rk(R[:, 3]))[0, 1], 2))
b = [R[t:t + 187, 4].mean().round(2) for t in range(0, n - 60, 187)]; print("mix share over time", b)

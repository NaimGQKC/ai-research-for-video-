"""P7a: REPLACE the generated mouth with a real mouth (sequence-chosen, colour-matched), instead of adding detail on top.
Union mask (generated mouth + aligned donor mouth, dilated, feathered) so no generated lip peeks out and no lip is doubled.
CPU only (dwpose on CPU). Uses cached P6 generated mouths. Arms: base | sharp (standing baseline) | replA (donor change cost 0.65) | replH (cost 1.5, longer holds).
python replace_eval.py DATA.npz P6_PREFIX OUT_DIR FULL16K.wav   (run from the MuseTalk folder, musetalk env)"""
import csv, os, random, subprocess, sys
import cv2, numpy as np
from mmpose.apis import inference_topdown, init_model
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from split import FPS, HELD_OUT
data, p6, out, wav = sys.argv[1:5]
FFMPEG = os.path.join(os.path.dirname(sys.executable), "Library", "bin", "ffmpeg.exe")
LAM = {"replA": 0.65, "replH": 1.5}; K = 24
d = np.load(data); idx, is_test = d["idx"], d["is_test"]; crops_all = d["crops"]
test = np.where(is_test)[0]; bright = ~is_test & (crops_all.mean((1, 2, 3)) > 40); pool_ids = np.where(bright)[0]; N = len(pool_ids)
crops = crops_all[test]
gens = np.load(p6 + "_gens.npz")["g"]; pool_pts = np.load(p6 + "_fullpool.npz")["pts"]
lang = np.array(["en" if HELD_OUT["en_speech"][0] <= idx[i] / FPS < HELD_OUT["en_speech"][1] else "es" for i in test])
dw = init_model("./musetalk/utils/dwpose/rtmpose-l_8xb32-270e_coco-ubody-wholebody-384x288.py", "./models/dwpose/dw-ll_ucoco_384.pth", device="cpu")
def keypoints(c): return inference_topdown(dw, c)[0].pred_instances.keypoints[0][23:91].astype(np.float32)
def feature(p):
    eye = np.linalg.norm(p[36] - p[45]); gap = np.mean([np.linalg.norm(p[a] - p[b]) for a, b in ((61, 67), (62, 66), (63, 65))])
    return np.array([gap / eye, np.linalg.norm(p[48] - p[54]) / eye], np.float32)
cp = p6 + "_genpts.npz"
if os.path.exists(cp): gpts = np.load(cp)["p"]
else: gpts = np.stack([keypoints(g) for g in gens]); np.savez(cp, p=gpts)
print("gen keypoints ready", flush=True)
pool_feat = np.stack([feature(p) for p in pool_pts]); mean, sd = pool_feat.mean(0), pool_feat.std(0)
has_pred = np.zeros(N, bool); has_pred[1:] = idx[pool_ids[1:]] == idx[pool_ids[:-1]] + 1
W = np.array([.10, .20, .40, .20, .10], np.float32)
def window(F, brk):
    Z = (F - mean) / sd; T = len(Z); o_ = np.zeros((T, 10), np.float32)
    for t in range(T):
        parts = []
        for o in range(-2, 3):
            u = min(max(t + o, 0), T - 1)
            if o < 0:
                while u < t and brk[u + 1:t + 1].any(): u += 1
            else:
                while u > t and brk[t + 1:u + 1].any(): u -= 1
            parts.append(Z[u] * np.sqrt(W[o + 2]))
        o_[t] = np.concatenate(parts)
    return o_
pool_win = window(pool_feat, ~has_pred); D = pool_win.shape[1]
def viterbi(Q, lam):
    prior, total, hist = None, None, []
    for q in Q:
        diff = pool_win - q; cost = np.einsum("ij,ij->i", diff, diff) / D; near = np.argpartition(cost, K - 1)[:K]
        if prior is None: ids = np.unique(near); score = cost[ids]; back = np.zeros(len(ids), int)
        else:
            succ = prior[np.argsort(total, kind="stable")[:K]] + 1; succ = succ[succ < N]; succ = succ[has_pred[succ]]
            ids = np.unique(np.concatenate([near, succ])); cont = (prior[:, None] + 1 == ids[None, :]) & has_pred[ids][None, :]
            trans = total[:, None] + (~cont) * lam; back = trans.argmin(0); score = cost[ids] + trans[back, np.arange(len(ids))]
        hist.append((ids, back)); prior, total = ids, score
    j = int(np.argmin(total)); path = []
    for ids, back in reversed(hist): path.append(int(ids[j])); j = int(back[j])
    return np.array(path[::-1])
feats = np.stack([feature(p) for p in gpts]); picks = {n: np.zeros(len(gens), int) for n in LAM}
for code in ("en", "es"):
    sel = np.where(lang == code)[0]; Q = window(feats[sel], np.zeros(len(sel), bool))
    for n, lam in LAM.items(): picks[n][sel] = viterbi(Q, lam)
def jumps(pk):
    return float(sum(1 for t in range(1, len(pk)) if lang[t] == lang[t - 1] and not (pk[t] == pk[t - 1] + 1 and has_pred[pk[t]])) / (len(pk) / FPS))
def hull(p, shape, grow):
    m = np.zeros(shape[:2], np.float32); cv2.fillConvexPoly(m, cv2.convexHull(p[48:68].astype(np.int32)), 1.0)
    return cv2.dilate(m, np.ones((grow, grow), np.uint8))
def warp(cand, pc, pg):
    cg, cc = pg[48:68].mean(0), pc[48:68].mean(0); k = np.linalg.norm(pg[48] - pg[54]) / max(np.linalg.norm(pc[48] - pc[54]), 1e-6)
    M = np.array([[k, 0, cg[0] - k * cc[0]], [0, k, cg[1] - k * cc[1]]], np.float32)
    img = cv2.warpAffine(cand, M, (cand.shape[1], cand.shape[0]), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    pts = (pc @ M[:, :2].T + M[:, 2]).astype(np.float32); return img, pts
def replace(g, pg, j):
    donor, dp = warp(crops_all[pool_ids[j]], pool_pts[j], pg)
    m = np.maximum(hull(pg, g.shape, 15), hull(dp, g.shape, 15)); m = cv2.GaussianBlur(m, (0, 0), 4)[..., None]
    core = (m[..., 0] > 0.5)
    dd = donor.astype(np.float32)
    if core.sum() > 50: dd = dd + np.clip((g.astype(np.float32)[core].mean(0) - dd[core].mean(0)), -25, 25)     # match average colour
    return np.clip(m * dd + (1 - m) * g.astype(np.float32), 0, 255).astype(np.uint8)
def fine(x): f = x.astype(np.float32); return f - cv2.GaussianBlur(f, (0, 0), 3)
rx = (gpts[:, 48:68, 0].max(1) - gpts[:, 48:68, 0].min(1)).mean() * .7; ry = (gpts[:, 48:68, 1].max(1) - gpts[:, 48:68, 1].min(1)).mean() * .9 + 10
mm = np.zeros(gens.shape[1:3], np.float32); cv2.ellipse(mm, (int(gpts[:, 48:68, 0].mean()), int(gpts[:, 48:68, 1].mean())), (int(rx), int(ry)), 0, 0, 360, 1, -1); mm = cv2.GaussianBlur(mm, (0, 0), 6)[..., None]
det = np.stack([fine(g) for g in gens]); dt = det.copy()
for t in range(1, len(det) - 1):
    if lang[t - 1] == lang[t] == lang[t + 1]: dt[t] = .25 * det[t - 1] + .5 * det[t] + .25 * det[t + 1]
arms = {"base": gens, "sharp": np.clip(gens.astype(np.float32) + .7 * mm[None] * dt, 0, 255).astype(np.uint8)}
for n in LAM: arms[n] = np.stack([replace(g, p, j) for g, p, j in zip(gens, gpts, picks[n])])
def flick(x, m):
    return float(np.mean([np.abs(x[t].astype(np.float32) - x[t - 1].astype(np.float32))[m[..., 0] > .5].mean() for t in range(1, len(x)) if lang[t] == lang[t - 1]]))
fr = flick(crops, mm)
real_open = np.array([feature(keypoints(c))[0] for c in crops])
rows = []
for n, x in arms.items():
    op = np.array([feature(keypoints(c))[0] for c in x])
    rows.append(dict(arm=n, flicker_vs_real=round(flick(x, mm) / fr, 3), mouth_corr=round(float(np.corrcoef(op, real_open)[0, 1]), 3), jumps_per_s=round(jumps(picks[n]), 2) if n in picks else 0))
    print(rows[-1], flush=True)
os.makedirs(out, exist_ok=True)
csv.DictWriter(open(os.path.join(out, "scores.csv"), "w", newline=""), fieldnames=list(rows[0])).writerows([]); 
w_ = csv.DictWriter(open(os.path.join(out, "scores.csv"), "w", newline=""), fieldnames=list(rows[0])); w_.writeheader(); w_.writerows(rows)
random.seed(9); starts = [s for s in range(0, len(test) - 2 * FPS, 2 * FPS) if lang[s] == lang[s + 2 * FPS - 1]]; random.shuffle(starts)
jobs = [("base", "replA", s) for s in starts[:3]] + [("base", "replH", s) for s in starts[3:6]] + [("sharp", "replA", s) for s in starts[6:8]] + [("sharp", "replH", s) for s in starts[8:10]]
key = []
for n, (x, y, s) in enumerate(jobs):
    pair = (x, y) if n % 2 == 0 else (y, x)
    fr_ = [np.concatenate([cv2.resize(arms[pair[0]][i], (512, 512), interpolation=cv2.INTER_CUBIC), cv2.resize(arms[pair[1]][i], (512, 512), interpolation=cv2.INTER_CUBIC)], axis=1) for i in range(s, s + 2 * FPS)]
    o = os.path.join(out, f"pair{n + 1:02d}.mp4")
    p = subprocess.Popen([FFMPEG, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1024x512", "-r", "25", "-i", "-", "-ss", f"{idx[test[s]] / FPS:.3f}", "-t", "2", "-i", wav, "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", o], stdin=subprocess.PIPE)
    for f in fr_: p.stdin.write(f.tobytes())
    p.stdin.close(); p.wait(); key.append((f"pair{n + 1:02d}.mp4", pair[0], pair[1]))
csv.writer(open(os.path.join(out, "KEY_private.csv"), "w", newline="")).writerows([("file", "left", "right")] + key)
np.savez(os.path.join(out, "frames_for_check.npz"), base=arms["base"][:200], replA=arms["replA"][:200], replH=arms["replH"][:200])
print("done", flush=True)

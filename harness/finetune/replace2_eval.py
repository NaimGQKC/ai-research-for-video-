"""P7b: real-mouth REPLACEMENT, made precise and smooth. CPU only (dwpose on CPU). Cached P6 generated mouths.
Changes vs P7a (owner: halo of diffusion around the mouth; shape jumps / twitching):
  r1 = same donor choice as P7a, but TIGHT mask pasted onto the REAL sharp frame (not onto MuseTalk's soft crop), skin colour matched from the ring around the mouth
  r2 = r1 + smoother donor choice: target trajectory smoothed, and a donor change costs more when the old donor's next frame and the new donor look different (appearance-aware)
  r3 = r2 + 3-frame cross-fade at every donor change
Also measures shape jerk: size of frame-to-frame changes of lip opening and mouth width (second difference), relative to real footage.
python replace2_eval.py DATA.npz P6_PREFIX OUT_DIR FULL16K.wav   (MuseTalk folder, musetalk env)   QUICK=1 for a 2x40 frame smoke test"""
import csv, os, random, subprocess, sys
import cv2, numpy as np
from mmpose.apis import inference_topdown, init_model
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from split import FPS, HELD_OUT
data, p6, out, wav = sys.argv[1:5]
QUICK = os.environ.get("QUICK") == "1"
FFMPEG = os.path.join(os.path.dirname(sys.executable), "Library", "bin", "ffmpeg.exe")
K = 24
d = np.load(data); idx, is_test = d["idx"], d["is_test"]; crops_all = d["crops"]
test = np.where(is_test)[0]; bright = ~is_test & (crops_all.mean((1, 2, 3)) > 40); pool_ids = np.where(bright)[0]; N = len(pool_ids)
crops = crops_all[test]
gens = np.load(p6 + "_gens.npz")["g"]; gens_w = np.load(p6 + "_gens_wrong.npz")["g"]
pool_pts = np.load(p6 + "_fullpool.npz")["pts"]; gpts = np.load(p6 + "_genpts.npz")["p"]
lang = np.array(["en" if HELD_OUT["en_speech"][0] <= idx[i] / FPS < HELD_OUT["en_speech"][1] else "es" for i in test])
if QUICK:
    sel = np.concatenate([np.where(lang == "en")[0][:40], np.where(lang == "es")[0][:40]])
    test, crops, gens, gens_w, gpts, lang = test[sel], crops[sel], gens[sel], gens_w[sel], gpts[sel], lang[sel]
dw = init_model("./musetalk/utils/dwpose/rtmpose-l_8xb32-270e_coco-ubody-wholebody-384x288.py", "./models/dwpose/dw-ll_ucoco_384.pth", device=os.environ.get("DWDEV", "cuda:0"))
def keypoints(c): return inference_topdown(dw, c)[0].pred_instances.keypoints[0][23:91].astype(np.float32)
def feature(p):
    eye = np.linalg.norm(p[36] - p[45]); gap = np.mean([np.linalg.norm(p[a] - p[b]) for a, b in ((61, 67), (62, 66), (63, 65))])
    return np.array([gap / eye, np.linalg.norm(p[48] - p[54]) / eye], np.float32)
rp = p6 + ("_realpts_q.npz" if QUICK else "_realpts.npz")
if os.path.exists(rp): rpts = np.load(rp)["p"]
else: rpts = np.stack([keypoints(c) for c in crops]); np.savez(rp, p=rpts)
real_open = np.array([feature(p)[0] for p in rpts]); real_w = np.array([feature(p)[1] for p in rpts])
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
# appearance thumbnails of every pool mouth (24x12 grey, normalised), for the appearance-aware donor change cost
def thumb(img, p):
    cx, cy = p[48:68].mean(0); w = max(np.linalg.norm(p[48] - p[54]), 4.0) * 0.75
    M = np.array([[12 / w, 0, 12 - cx * 12 / w], [0, 12 / w, 6 - cy * 12 / w]], np.float32)
    t = cv2.warpAffine(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), M, (24, 12), flags=cv2.INTER_AREA).astype(np.float32).ravel()
    return (t - t.mean()) / (t.std() + 1e-3)
TH = np.stack([thumb(crops_all[i], p) for i, p in zip(pool_ids, pool_pts)])
def viterbi(Q, lam0, lam1):
    prior, total, hist = None, None, []
    for q in Q:
        diff = pool_win - q; cost = np.einsum("ij,ij->i", diff, diff) / D; near = np.argpartition(cost, K - 1)[:K]
        if prior is None: ids = np.unique(near); score = cost[ids]; back = np.zeros(len(ids), int)
        else:
            succ = prior[np.argsort(total, kind="stable")[:K]] + 1; succ = succ[succ < N]; succ = succ[has_pred[succ]]
            ids = np.unique(np.concatenate([near, succ])); cont = (prior[:, None] + 1 == ids[None, :]) & has_pred[ids][None, :]
            nxt = TH[np.minimum(prior + 1, N - 1)]; dist = ((nxt[:, None, :] - TH[ids][None, :, :]) ** 2).mean(2)   # 0..~2
            trans = total[:, None] + (~cont) * (lam0 + lam1 * dist); back = trans.argmin(0); score = cost[ids] + trans[back, np.arange(len(ids))]
        hist.append((ids, back)); prior, total = ids, score
    j = int(np.argmin(total)); path = []
    for ids, back in reversed(hist): path.append(int(ids[j])); j = int(back[j])
    return np.array(path[::-1])
def smooth_feats(F):
    out = F.copy(); k = np.exp(-0.5 * (np.arange(-4, 5) / 1.5) ** 2); k /= k.sum()
    for code in ("en", "es"):
        s = np.where(lang == code)[0]
        for c in range(F.shape[1]):
            out[s, c] = np.convolve(np.pad(F[s, c], 4, mode="edge"), k, mode="valid")
    return out
def picks_for(feats, lam0, lam1, smooth):
    f = smooth_feats(feats) if smooth else feats; pk = np.zeros(len(f), int)
    for code in ("en", "es"):
        s = np.where(lang == code)[0]; pk[s] = viterbi(window(f[s], np.zeros(len(s), bool)), lam0, lam1)
    return pk
def jumps(pk):
    return float(sum(1 for t in range(1, len(pk)) if lang[t] == lang[t - 1] and not (pk[t] == pk[t - 1] + 1 and has_pred[pk[t]])) / (len(pk) / FPS))
def hull(p, shape, grow):
    m = np.zeros(shape[:2], np.float32); cv2.fillConvexPoly(m, cv2.convexHull(p[48:68].astype(np.int32)), 1.0)
    return cv2.dilate(m, np.ones((grow, grow), np.uint8))
def warp(cand, pc, pg):
    cg, cc = pg[48:68].mean(0), pc[48:68].mean(0); k = np.linalg.norm(pg[48] - pg[54]) / max(np.linalg.norm(pc[48] - pc[54]), 1e-6)
    M = np.array([[k, 0, cg[0] - k * cc[0]], [0, k, cg[1] - k * cc[1]]], np.float32)
    return cv2.warpAffine(cand, M, (cand.shape[1], cand.shape[0]), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT), (pc @ M[:, :2].T + M[:, 2]).astype(np.float32)
def old_replace(g, pg, j):                                   # P7a (for comparison)
    donor, dp = warp(crops_all[pool_ids[j]], pool_pts[j], pg)
    m = cv2.GaussianBlur(np.maximum(hull(pg, g.shape, 15), hull(dp, g.shape, 15)), (0, 0), 4)[..., None]; core = m[..., 0] > .5
    dd = donor.astype(np.float32)
    if core.sum() > 50: dd = dd + np.clip(g.astype(np.float32)[core].mean(0) - dd[core].mean(0), -25, 25)
    return np.clip(m * dd + (1 - m) * g.astype(np.float32), 0, 255).astype(np.uint8)
def tight_replace(real, pg, preal, picks, t):
    """picks: list of (pool index, weight) donors for this frame (cross-fade). Mouth pasted onto the REAL frame."""
    donors, dps = [], []
    for j, w in picks:
        dn, dp = warp(crops_all[pool_ids[j]], pool_pts[j], pg); donors.append((dn.astype(np.float32), w)); dps.append(dp)
    hm = np.maximum(np.maximum(hull(pg, real.shape, 9), (MM_FIXED > .5).astype(np.float32)), hull(dps[0], real.shape, 9))   # fixed-size area instead of the real mouth's own outline (no leak)
    m = cv2.GaussianBlur(hm, (0, 0), 2.5)[..., None]
    ring = (cv2.dilate(hm, np.ones((31, 31), np.uint8)) - cv2.dilate(hm, np.ones((13, 13), np.uint8))) > .5
    rf = real.astype(np.float32); mix = sum(w * dn for dn, w in donors)
    if ring.sum() > 50: mix = mix + np.clip(rf[ring].mean(0) - mix[ring].mean(0), -25, 25)           # match the skin around the mouth
    return np.clip(m * mix + (1 - m) * rf, 0, 255).astype(np.uint8)
def build(gs, gp, pk, fade):
    out = []
    for t in range(len(gs)):
        picks = [(pk[t], 1.0)]
        if fade:
            c = 0                                             # frames since the last donor change inside this shot
            while t - c - 1 >= 0 and lang[t - c - 1] == lang[t] and pk[t - c] == pk[t - c - 1] + 1 and has_pred[pk[t - c]]: c += 1
            if c < 3 and t - c - 1 >= 0 and lang[t - c - 1] == lang[t]:
                old = pk[t - c - 1] + c + 1
                if old < N and all(has_pred[pk[t - c - 1] + s] for s in range(1, c + 2) if pk[t - c - 1] + s < N) and pk[t - c - 1] + c + 1 < N:
                    w = (c + 1) / 4.0; picks = [(pk[t], w), (old, 1 - w)]
        out.append(tight_replace(crops[t], gp[t], rpts[t], picks, t))
    return np.stack(out)
def fine(x): f = x.astype(np.float32); return f - cv2.GaussianBlur(f, (0, 0), 3)
def sharpen(gs, gp):
    rx = (gp[:, 48:68, 0].max(1) - gp[:, 48:68, 0].min(1)).mean() * .7; ry = (gp[:, 48:68, 1].max(1) - gp[:, 48:68, 1].min(1)).mean() * .9 + 10
    mm = np.zeros(gs.shape[1:3], np.float32); cv2.ellipse(mm, (int(gp[:, 48:68, 0].mean()), int(gp[:, 48:68, 1].mean())), (int(rx), int(ry)), 0, 0, 360, 1, -1); mm = cv2.GaussianBlur(mm, (0, 0), 6)[..., None]
    det = np.stack([fine(g) for g in gs]); dt = det.copy()
    for t in range(1, len(det) - 1):
        if lang[t - 1] == lang[t] == lang[t + 1]: dt[t] = .25 * det[t - 1] + .5 * det[t] + .25 * det[t + 1]
    return np.clip(gs.astype(np.float32) + .7 * mm[None] * dt, 0, 255).astype(np.uint8), mm
feats = np.stack([feature(p) for p in gpts])
pkA = picks_for(feats, 0.65, 0.0, False)               # P7a choice
pkB = picks_for(feats, 0.30, 0.5, True)                # smoother, appearance-aware (fixed beforehand, not tuned)
sharp, mm = sharpen(gens, gpts); MM_FIXED = mm[..., 0]
arms = {"base": gens, "sharp": sharp, "P7a": np.stack([old_replace(g, p, j) for g, p, j in zip(gens, gpts, pkA)]),
        "r1": build(gens, gpts, pkA, False), "r2": build(gens, gpts, pkB, False), "r3": build(gens, gpts, pkB, True)}
picks_of = {"P7a": pkA, "r1": pkA, "r2": pkB, "r3": pkB}
def flick(x):
    return float(np.mean([np.abs(x[t].astype(np.float32) - x[t - 1].astype(np.float32))[mm[..., 0] > .5].mean() for t in range(1, len(x)) if lang[t] == lang[t - 1]]))
def jerk(v):
    s = [np.abs(v[t + 1] - 2 * v[t] + v[t - 1]) for t in range(1, len(v) - 1) if lang[t - 1] == lang[t] == lang[t + 1]]
    return float(np.mean(s))
def contour(p_):
    P = p_[:, 48:68]; c = P.mean(1, keepdims=True); w = np.linalg.norm(p_[:, 48] - p_[:, 54], axis=1)[:, None, None]; return (P - c) / np.maximum(w, 1e-3)
def jerk_c(p_):
    C = contour(p_)
    return float(np.mean([np.abs(C[t + 1] - 2 * C[t] + C[t - 1]).mean() for t in range(1, len(C) - 1) if lang[t - 1] == lang[t] == lang[t + 1]]))
fr, jo, jw, jc = flick(crops), jerk(real_open), jerk(real_w), jerk_c(rpts)
rows = []; kp = {"base": gpts}
for n, x in arms.items():
    p_ = kp.get(n) if n in kp else np.stack([keypoints(c) for c in x]); kp[n] = p_
    op = np.array([feature(p)[0] for p in p_]); wd = np.array([feature(p)[1] for p in p_])
    rows.append(dict(arm=n, flicker_vs_real=round(flick(x) / fr, 3), mouth_corr=round(float(np.corrcoef(op, real_open)[0, 1]), 3), jerk_open_vs_real=round(jerk(op) / jo, 3),
                     jerk_width_vs_real=round(jerk(wd) / jw, 3), jerk_contour_vs_real=round(jerk_c(p_) / jc, 3), jumps_per_s=round(jumps(picks_of[n]), 2) if n in picks_of else 0)); print(rows[-1], flush=True)
# wrong-audio check for r3 (mouth must not follow the real mouth)
gpw = np.stack([keypoints(g) for g in gens_w]); fw = np.stack([feature(p) for p in gpw]); pkw = picks_for(fw, 0.30, 0.5, True)
r3w = build(gens_w, gpw, pkw, True); opw = np.array([feature(keypoints(c))[0] for c in r3w])
rows.append(dict(arm="r3+wrongaudio", flicker_vs_real=round(flick(r3w) / fr, 3), mouth_corr=round(float(np.corrcoef(opw, real_open)[0, 1]), 3), jerk_open_vs_real=0, jerk_width_vs_real=0, jerk_contour_vs_real=0, jumps_per_s=round(jumps(pkw), 2))); print(rows[-1], flush=True)
os.makedirs(out, exist_ok=True)
w_ = csv.DictWriter(open(os.path.join(out, "scores.csv"), "w", newline=""), fieldnames=list(rows[0])); w_.writeheader(); w_.writerows(rows)
np.savez(os.path.join(out, "frames_for_check.npz"), **{k: v[:200] for k, v in arms.items()})
random.seed(10); starts = [s for s in range(0, len(test) - 2 * FPS, 2 * FPS) if lang[s] == lang[s + 2 * FPS - 1]]; random.shuffle(starts)
jobs = [("sharp", "r3", s) for s in starts[:4]] + [("sharp", "r2", s) for s in starts[4:6]] + [("sharp", "r1", s) for s in starts[6:8]]
key = []
for n, (x, y, s) in enumerate(jobs):
    pair = (x, y) if n % 2 == 0 else (y, x)
    fr_ = [np.concatenate([cv2.resize(arms[pair[0]][i], (512, 512), interpolation=cv2.INTER_CUBIC), cv2.resize(arms[pair[1]][i], (512, 512), interpolation=cv2.INTER_CUBIC)], axis=1) for i in range(s, s + 2 * FPS)]
    o = os.path.join(out, f"pair{n + 1:02d}.mp4")
    p = subprocess.Popen([FFMPEG, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1024x512", "-r", "25", "-i", "-", "-ss", f"{idx[test[s]] / FPS:.3f}", "-t", "2", "-i", wav, "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", o], stdin=subprocess.PIPE)
    for f in fr_: p.stdin.write(f.tobytes())
    p.stdin.close(); p.wait(); key.append((f"pair{n + 1:02d}.mp4", pair[0], pair[1]))
csv.writer(open(os.path.join(out, "KEY_private.csv"), "w", newline="")).writerows([("file", "left", "right")] + key)
print("done", flush=True)

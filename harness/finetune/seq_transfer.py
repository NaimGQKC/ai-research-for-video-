"""P6: does choosing a SEQUENCE of real mouths (continuity cost) beat choosing the nearest real mouth frame by frame?
Same real-mouth detail transfer as P5 (transfer_eval.py), same untrained MuseTalk, same held-out 750 frames, but:
  - the donor pool is EVERY bright training frame (not every 4th), so "next donor frame" is a true continuation,
  - donors are matched on a 5-frame window of (lip gap, mouth width) so movement direction counts,
  - arms: base | unsharp2 (control) | greedyW (nearest window, no continuity) | seqA (Viterbi, cut cost 0.65) | seqB (cut cost 2.0, exploratory)
  - metrics: donor jumps per second, mouth-detail flicker, sharpness, mouth_corr, open_range; same on wrong audio.
Cut costs are fixed before running (taken from a published-style default, not tuned on these frames).
Usage (from the MuseTalk folder, musetalk env): python seq_transfer.py DATA.npz OUT_PREFIX FULL16K.wav
"""
import csv
import os
import random
import subprocess
import sys

import cv2
import numpy as np
import torch
from mmpose.apis import inference_topdown, init_model

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import DEV, load_unet, load_vae, positional  # noqa: E402
from split import FPS, HELD_OUT  # noqa: E402

data, prefix, wav16k = sys.argv[1], sys.argv[2], sys.argv[3]
FFMPEG = os.path.join(os.path.dirname(sys.executable), "Library", "bin", "ffmpeg.exe")
LAMBDA = {"seqA": 0.65, "seqB": 2.0}
K = 24
d = np.load(data)
idx, lat, mlat, audio, crops, is_test = (d[k] for k in ("idx", "lat", "mlat", "audio", "crops", "is_test"))
test = np.where(is_test)[0]
bright = ~is_test & (crops.mean((1, 2, 3)) > 40)
pool_ids = np.where(bright)[0]                         # every bright training frame
N = len(pool_ids)
lang = np.array(["en" if HELD_OUT["en_speech"][0] <= idx[i] / FPS < HELD_OUT["en_speech"][1] else "es" for i in test])
# ONE fixed reference picture per language clip (P5 used a random one per frame, which made the mouth area jitter in the eye clips)
_rr = np.random.default_rng(11).choice(np.where(bright)[0], size=2)
refs = np.where(lang == "en", _rr[0], _rr[1])
wrong = np.empty_like(test)
for code in ("en", "es"):
    where = np.where(lang == code)[0]
    wrong[where] = test[np.roll(where, 4 * FPS)]

dw = init_model("./musetalk/utils/dwpose/rtmpose-l_8xb32-270e_coco-ubody-wholebody-384x288.py",
                "./models/dwpose/dw-ll_ucoco_384.pth", device=DEV)


def keypoints(crop):
    return inference_topdown(dw, crop)[0].pred_instances.keypoints[0][23:91].astype(np.float32)


def feature(p):
    eye = np.linalg.norm(p[36] - p[45])
    gap = np.mean([np.linalg.norm(p[a] - p[b]) for a, b in ((61, 67), (62, 66), (63, 65))])
    return np.array([gap / eye, np.linalg.norm(p[48] - p[54]) / eye], np.float32)


def sharp(crop):
    return cv2.Laplacian(cv2.cvtColor(crop[140:236, 56:200], cv2.COLOR_BGR2GRAY), cv2.CV_64F).var()


# ---- pool keypoints for every pool frame (cached)
cache = prefix + "_fullpool.npz"
if os.path.exists(cache):
    pool_pts = np.load(cache)["pts"]
else:
    pool_pts = np.stack([keypoints(crops[i]) for i in pool_ids])
    np.savez(cache, pts=pool_pts)
pool_feat = np.stack([feature(p) for p in pool_pts])
print("pool", N, flush=True)
# a pool frame "has a predecessor" if the previous pool frame is the previous video frame
has_pred = np.zeros(N, bool)
has_pred[1:] = idx[pool_ids[1:]] == idx[pool_ids[:-1]] + 1
mean, sd = pool_feat.mean(0), pool_feat.std(0)
W = np.array([.10, .20, .40, .20, .10], np.float32)


def window(F, starts_mask=None):
    """5-frame window of normalised features; never crosses a break (has_pred False / shot start)."""
    Z = (F - mean) / sd
    T = len(Z)
    out = np.zeros((T, 5 * Z.shape[1]), np.float32)
    brk = np.zeros(T, bool) if starts_mask is None else starts_mask
    for t in range(T):
        parts = []
        for o in range(-2, 3):
            u = min(max(t + o, 0), T - 1)
            # clamp at breaks
            if o < 0:
                while u < t and brk[u + 1 : t + 1].any():
                    u += 1
            else:
                while u > t and brk[t + 1 : u + 1].any():
                    u -= 1
            parts.append(Z[u] * np.sqrt(W[o + 2]))
        out[t] = np.concatenate(parts)
    return out


pool_brk = ~has_pred
pool_win = window(pool_feat, pool_brk)
D = pool_win.shape[1]

vae = load_vae(torch.float16)


def decode(z):
    img = vae.decode(z.half() / vae.config.scaling_factor).sample.float()
    out = ((img / 2 + 0.5).clamp(0, 1) * 255).round().permute(0, 2, 3, 1).cpu().numpy().astype(np.uint8)
    return np.ascontiguousarray(out[..., ::-1])


def generate(source):
    unet = load_unet("./models/musetalkV15/unet.pth", torch.float16).eval()
    out = []
    with torch.no_grad():
        for s in range(0, len(test), 8):
            ids, rf, au = test[s:s + 8], refs[s:s + 8], source[s:s + 8]
            inp = torch.from_numpy(np.concatenate([mlat[ids], lat[rf]], axis=1)).to(DEV).half()
            cond = positional(torch.from_numpy(audio[au]).to(DEV).float()).half()
            out.append(decode(unet(inp, torch.tensor([0], device=DEV), encoder_hidden_states=cond).sample))
    del unet
    torch.cuda.empty_cache()
    return np.concatenate(out)


def mouth_mask(p, shape):
    hull = cv2.convexHull(p[48:68].astype(np.int32))
    m = np.zeros(shape[:2], np.float32)
    cv2.fillConvexPoly(m, hull, 1.0)
    m = cv2.GaussianBlur(cv2.dilate(m, np.ones((15, 15), np.uint8)), (0, 0), 5)
    return m[..., None]


def aligned(cand, pc, pg):
    cg, cc = pg[48:68].mean(0), pc[48:68].mean(0)
    k = np.linalg.norm(pg[48] - pg[54]) / max(np.linalg.norm(pc[48] - pc[54]), 1e-6)
    M = np.array([[k, 0, cg[0] - k * cc[0]], [0, k, cg[1] - k * cc[1]]], np.float32)
    return cv2.warpAffine(cand, M, (cand.shape[1], cand.shape[0]), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)


def fine(img):
    f = img.astype(np.float32)
    return f - cv2.GaussianBlur(f, (0, 0), 3)


def add(gen, detail, mask, s):
    return np.clip(gen.astype(np.float32) + s * mask * detail, 0, 255).astype(np.uint8)


def viterbi(Q, lam):
    """Approximate Viterbi: K nearest donors per frame plus successors of the K best paths; a donor change costs lam."""
    prior, total, hist = None, None, []
    for q in Q:
        diff = pool_win - q
        cost = np.einsum("ij,ij->i", diff, diff) / D
        near = np.argpartition(cost, K - 1)[:K]
        if prior is None:
            ids = np.unique(near)
            score = cost[ids]
            back = np.zeros(len(ids), int)
        else:
            succ = prior[np.argsort(total, kind="stable")[:K]] + 1
            succ = succ[succ < N]
            succ = succ[has_pred[succ]]
            ids = np.unique(np.concatenate([near, succ]))
            cont = (prior[:, None] + 1 == ids[None, :]) & has_pred[ids][None, :]
            trans = total[:, None] + (~cont) * lam
            back = trans.argmin(0)
            score = cost[ids] + trans[back, np.arange(len(ids))]
        hist.append((ids, back))
        prior, total = ids, score
    j = int(np.argmin(total))
    path = []
    for ids, back in reversed(hist):
        path.append(int(ids[j]))
        j = int(back[j])
    return np.array(path[::-1])


def greedy(Q):
    return np.array([int(np.argmin(np.einsum("ij,ij->i", pool_win - q, pool_win - q))) for q in Q])


def picks_for(feats):
    """Run per language shot (en then es) so no window or path crosses the shot boundary."""
    out = {n: np.zeros(len(feats), int) for n in ("greedyW", "seqA", "seqB")}
    for code in ("en", "es"):
        sel = np.where(lang == code)[0]
        Q = window(feats[sel])
        out["greedyW"][sel] = greedy(Q)
        for n in ("seqA", "seqB"):
            out[n][sel] = viterbi(Q, LAMBDA[n])
    return out


def jumps_of(pk):
    """1 where this frame's donor is not the continuation of the previous donor (first frame of each language shot not counted)."""
    j = np.zeros(len(pk), np.int8)
    for t in range(1, len(pk)):
        if lang[t] != lang[t - 1]:
            continue
        j[t] = 0 if (pk[t] == pk[t - 1] + 1 and has_pred[pk[t]]) else 1
    return j


def flicker(imgs, masks):
    f = np.zeros(len(imgs), np.float32)
    for t in range(1, len(imgs)):
        if lang[t] != lang[t - 1]:
            continue
        f[t] = float((np.abs(imgs[t].astype(np.float32) - imgs[t - 1].astype(np.float32)) * masks[t]).mean())
    return f


def arms_for(gens):
    pts = [keypoints(g) for g in gens]
    feats = np.stack([feature(p) for p in pts])
    masks = [mouth_mask(p, g.shape) for p, g in zip(pts, gens)]
    pk = picks_for(feats)
    arms = {"base": gens}
    arms["unsharp2"] = np.stack([add(g, fine(g), m, 2.0) for g, m in zip(gens, masks)])
    for n in ("greedyW", "seqA", "seqB"):
        arms[n] = np.stack([add(g, fine(aligned(crops[pool_ids[j]], pool_pts[j], p)), m, 1.0)
                            for g, p, m, j in zip(gens, pts, masks, pk[n])])
    return arms, pk, masks


real_open = np.array([feature(keypoints(crops[i]))[0] for i in test])
real_sharp = np.array([sharp(crops[i]) for i in test])
real_masks = [mouth_mask(keypoints(crops[i]), crops[i].shape) for i in test]
real_flick = flicker(crops[test], real_masks)
block = np.arange(len(test)) // FPS
rows, blocks_rows, all_arms = [], [], {}
for tag, source in (("", test), ("+wrongaudio", wrong)):
    gp = prefix + ("_gens.npz" if not tag else "_gens_wrong.npz")
    if os.path.exists(gp):
        gens = np.load(gp)["g"]
    else:
        gens = generate(source)
        np.savez(gp, g=gens)
    arms, pk, masks = arms_for(gens)
    all_arms[tag] = arms
    for name, imgs in arms.items():
        ratio = np.array([sharp(c) for c in imgs]) / real_sharp
        op = np.array([feature(keypoints(c))[0] for c in imgs])
        fl = flicker(imgs, masks)
        jm = jumps_of(pk[name]) if name in pk else np.zeros(len(imgs), np.int8)
        for code in ("en", "es", "all"):
            m = np.ones(len(test), bool) if code == "all" else lang == code
            rows.append(dict(arm=name + tag, lang=code, frames=int(m.sum()),
                             sharpness_vs_real_median=round(float(np.median(ratio[m])), 3),
                             mouth_corr=round(float(np.corrcoef(op[m], real_open[m])[0, 1]), 3),
                             open_range_vs_real=round(float(op[m].std() / real_open[m].std()), 3),
                             jumps_per_s=round(float(jm[m].sum() / (m.sum() / FPS)), 3),
                             flicker_vs_real=round(float(fl[m].sum() / max(real_flick[m].sum(), 1e-6)), 3)))
            print(rows[-1], flush=True)
        if not tag:
            for i in range(len(test)):
                blocks_rows.append((name, lang[i], int(block[i]), float(ratio[i]), float(op[i]), int(jm[i]), float(fl[i])))
if True:
    for i in range(len(test)):
        blocks_rows.append(("real", lang[i], int(block[i]), 1.0, float(real_open[i]), 0, float(real_flick[i])))

with open(prefix + "_scores.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
with open(prefix + "_blocks.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["arm", "lang", "block", "sharpness_ratio", "open", "jump", "flicker"])
    w.writerows(blocks_rows)

# blind A/B clips for the eye: 8 seqA-vs-greedyW pairs, 4 seqA-vs-base pairs (2 s each, 2x size, key private)
eye = prefix + "_eye"
os.makedirs(eye, exist_ok=True)
random.seed(6)
starts = [s for s in range(0, len(test) - 2 * FPS, 2 * FPS) if lang[s] == lang[s + 2 * FPS - 1]]
random.shuffle(starts)
jobs = [("greedyW", "seqA", s) for s in starts[:8]] + [("base", "seqA", s) for s in starts[8:12]]
key = []
for n, (x, y, s) in enumerate(jobs):
    pair = (x, y) if random.random() < 0.5 else (y, x)
    frames = [np.concatenate([cv2.resize(all_arms[""][pair[0]][i], (512, 512), interpolation=cv2.INTER_CUBIC),
                              cv2.resize(all_arms[""][pair[1]][i], (512, 512), interpolation=cv2.INTER_CUBIC)], axis=1)
              for i in range(s, s + 2 * FPS)]
    out = os.path.join(eye, f"pair{n + 1:02d}.mp4")
    t0 = idx[test[s]] / FPS
    p = subprocess.Popen([FFMPEG, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1024x512", "-r", "25",
                          "-i", "-", "-ss", f"{t0:.3f}", "-t", "2", "-i", wav16k, "-c:v", "libx264", "-crf", "17",
                          "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", out], stdin=subprocess.PIPE)
    for fr in frames:
        p.stdin.write(fr.tobytes())
    p.stdin.close()
    p.wait()
    key.append((f"pair{n + 1:02d}.mp4", pair[0], pair[1]))
with open(os.path.join(eye, "KEY_private.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["file", "left", "right"])
    w.writerows(key)
print("done", flush=True)

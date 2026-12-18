"""P5: real-mouth detail transfer, on the held-out paired test (untrained MuseTalk 1.5 draws the mouth, we add detail).

Run from the MuseTalk folder with PYTHONPATH=that folder:
  python <this> DATA.npz OUT_PREFIX FULL16K.wav
Arms (all on the same generated mouths):
  base            untrained MuseTalk as is
  unsharp1/2      plain sharpening of the generated mouth itself (control: is a real mouth needed at all?)
  random1         fine detail of a RANDOM real mouth, aligned (control: does matching the opening matter?)
  match0.5/1.0    fine detail of the real mouth (training footage only) with the closest opening and width
Plus the same arms on wrong-audio frames. Writes OUT_PREFIX_scores.csv, OUT_PREFIX_blocks.csv (per 1-second block, for
the cluster bootstrap), and blind A/B clips for the eye in OUT_PREFIX_eye/ (key in KEY_private.csv).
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
d = np.load(data)
idx, lat, mlat, audio, crops, is_test = (d[k] for k in ("idx", "lat", "mlat", "audio", "crops", "is_test"))
test = np.where(is_test)[0]
bright = ~is_test & (crops.mean((1, 2, 3)) > 40)
pool_ids = np.where(bright)[0][::4]              # retrieval pool: training footage only
rng = np.random.default_rng(7)
refs = rng.choice(np.where(bright)[0], size=len(test))       # same reference pictures as evaluate.py
lang = np.array(["en" if HELD_OUT["en_speech"][0] <= idx[i] / FPS < HELD_OUT["en_speech"][1] else "es" for i in test])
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
    return np.array([gap / eye, np.linalg.norm(p[48] - p[54]) / eye])


def sharp(crop):
    return cv2.Laplacian(cv2.cvtColor(crop[140:236, 56:200], cv2.COLOR_BGR2GRAY), cv2.CV_64F).var()


# pool features
cache = prefix + "_pool.npz"
if os.path.exists(cache):
    c = np.load(cache)
    pool_pts = c["pts"]
else:
    pool_pts = np.stack([keypoints(crops[i]) for i in pool_ids])
    np.savez(cache, pts=pool_pts)
pool_feat = np.stack([feature(p) for p in pool_pts])
print("pool", len(pool_ids), flush=True)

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
    """Real mouth crop moved and scaled so its mouth sits on the generated mouth."""
    cg, cc = pg[48:68].mean(0), pc[48:68].mean(0)
    k = np.linalg.norm(pg[48] - pg[54]) / max(np.linalg.norm(pc[48] - pc[54]), 1e-6)
    M = np.array([[k, 0, cg[0] - k * cc[0]], [0, k, cg[1] - k * cc[1]]], np.float32)
    return cv2.warpAffine(cand, M, (cand.shape[1], cand.shape[0]), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)


def fine(img):
    f = img.astype(np.float32)
    return f - cv2.GaussianBlur(f, (0, 0), 3)


def add(gen, detail, mask, s):
    return np.clip(gen.astype(np.float32) + s * mask * detail, 0, 255).astype(np.uint8)


def arms_for(gens):
    """Returns {arm: images} for one set of generated mouths."""
    pts = [keypoints(g) for g in gens]
    feats = np.stack([feature(p) for p in pts])
    masks = [mouth_mask(p, g.shape) for p, g in zip(pts, gens)]
    # matched pick: 8 nearest openings/widths, then the one closest in time to the previous pick (less flicker)
    picks, prev = [], None
    for f in feats:
        near = np.argsort(np.linalg.norm(pool_feat - f, axis=1))[:8]
        j = int(near[0]) if prev is None else int(near[np.argmin(np.abs(pool_ids[near] - pool_ids[prev]))])
        picks.append(j)
        prev = j
    rand = np.random.default_rng(3).integers(0, len(pool_ids), len(gens))
    arms = {"base": gens}
    for name, s in (("unsharp1", 1.0), ("unsharp2", 2.0)):
        arms[name] = np.stack([add(g, fine(g), m, s) for g, m in zip(gens, masks)])
    arms["random1"] = np.stack([add(g, fine(aligned(crops[pool_ids[j]], pool_pts[j], p)), m, 1.0)
                                for g, p, m, j in zip(gens, pts, masks, rand)])
    for name, s in (("match0.5", 0.5), ("match1.0", 1.0)):
        arms[name] = np.stack([add(g, fine(aligned(crops[pool_ids[j]], pool_pts[j], p)), m, s)
                               for g, p, m, j in zip(gens, pts, masks, picks)])
    return arms, picks


real_open = np.array([feature(keypoints(crops[i]))[0] for i in test])
real_sharp = np.array([sharp(crops[i]) for i in test])
block = np.arange(len(test)) // FPS        # one-second blocks inside each language
rows, blocks_rows, all_arms = [], [], {}
for tag, source in (("", test), ("+wrongaudio", wrong)):
    gens = generate(source)
    arms, picks = arms_for(gens)
    all_arms[tag] = arms
    for name, imgs in arms.items():
        ratio = np.array([sharp(c) for c in imgs]) / real_sharp
        op = np.array([feature(keypoints(c))[0] for c in imgs])
        for code in ("en", "es", "all"):
            m = np.ones(len(test), bool) if code == "all" else lang == code
            rows.append(dict(arm=name + tag, lang=code, frames=int(m.sum()),
                             sharpness_vs_real_mean=round(float(ratio[m].mean()), 3),
                             sharpness_vs_real_median=round(float(np.median(ratio[m])), 3),
                             mouth_corr=round(float(np.corrcoef(op[m], real_open[m])[0, 1]), 3),
                             open_range_vs_real=round(float(op[m].std() / real_open[m].std()), 3)))
            print(rows[-1], flush=True)
        if not tag:
            for i in range(len(test)):
                blocks_rows.append((name, lang[i], int(block[i]), float(ratio[i]), float(op[i])))
    if not tag:
        # how often the matched pick jumps (flicker proxy): share of frames where the picked frame changes by > 1 s
        jumps = np.mean(np.abs(np.diff(pool_ids[picks])) > FPS)
        print("matched pick jumps > 1 s:", round(float(jumps), 3), flush=True)

with open(prefix + "_scores.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
with open(prefix + "_blocks.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["arm", "lang", "block", "sharpness_ratio", "open"])
    w.writerows(blocks_rows)

# blind A/B clips for the eye: 8 base-vs-match1.0 pairs, 4 unsharp2-vs-match1.0 pairs, 2-second pieces, 2x size
eye = prefix + "_eye"
os.makedirs(eye, exist_ok=True)
random.seed(5)
starts = [s for s in range(0, len(test) - 2 * FPS, 2 * FPS)]
random.shuffle(starts)
jobs = [("base", "match1.0", s) for s in starts[:8]] + [("unsharp2", "match1.0", s) for s in starts[8:12]]
key = []
for n, (x, y, s) in enumerate(jobs):
    left_first = random.random() < 0.5
    pair = (x, y) if left_first else (y, x)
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

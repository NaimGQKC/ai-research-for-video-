"""P8 (CPU only): is the tight paste of MuseTalk's OWN mouth onto the real frame already most of the gain?
Arms (same 750 held-out frames, same MuseTalk mouths, no real-mouth library):
  official_like = lower half of the 256 crop taken from MuseTalk, blurred edge (what MuseTalk's own paste-back does: jaw mask, lower 50%), rest real
  tight         = only the mouth area (union of generated + real mouth outlines, 7 px margin, soft edge) from MuseTalk, rest real
  tight_sharp   = tight + mild time-smoothed sharpening of the mouth detail (strength 0.7, 3-frame average) inside the same mask
Metrics: flicker vs real (mouth box), contour jerk needs keypoints so skipped; writes 8 blind pairs: 4 official_like vs tight, 4 tight vs tight_sharp.
python tight_paste_eval.py DATA.npz P6_PREFIX OUT_DIR FULL16K.wav"""
import csv, os, random, subprocess, sys
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from split import FPS, HELD_OUT
data, p6, out, wav = sys.argv[1:5]
FFMPEG = os.path.join(os.path.dirname(sys.executable), "Library", "bin", "ffmpeg.exe")
d = np.load(data); idx, is_test = d["idx"], d["is_test"]; test = np.where(is_test)[0]; crops = d["crops"][test]
gens = np.load(p6 + "_gens.npz")["g"]; gpts = np.load(p6 + "_genpts.npz")["p"]; rpts = np.load(p6 + "_realpts.npz")["p"]
lang = np.array(["en" if HELD_OUT["en_speech"][0] <= idx[i] / FPS < HELD_OUT["en_speech"][1] else "es" for i in test])
def hull(p, shape, grow):
    m = np.zeros(shape[:2], np.float32); cv2.fillConvexPoly(m, cv2.convexHull(p[48:68].astype(np.int32)), 1.0)
    return cv2.dilate(m, np.ones((grow, grow), np.uint8))
H = crops.shape[1]
low = np.zeros((H, H), np.float32); low[H // 2:] = 1; low = cv2.GaussianBlur(low, (0, 0), 6)[..., None]
def blend(real, gen, m):
    ring = (cv2.dilate((m[..., 0] > .5).astype(np.uint8), np.ones((31, 31), np.uint8)) - cv2.dilate((m[..., 0] > .5).astype(np.uint8), np.ones((13, 13), np.uint8))) > 0
    g = gen.astype(np.float32); r = real.astype(np.float32)
    if ring.sum() > 50: g = g + np.clip(r[ring].mean(0) - g[ring].mean(0), -25, 25)
    return np.clip(m * g + (1 - m) * r, 0, 255).astype(np.uint8)
official, tight, masks = [], [], []
for t in range(len(gens)):
    official.append(blend(crops[t], gens[t], low))
    hm = np.maximum(hull(gpts[t], crops[t].shape, 7), hull(rpts[t], crops[t].shape, 7)); m = cv2.GaussianBlur(hm, (0, 0), 2.5)[..., None]; masks.append(m)
    tight.append(blend(crops[t], gens[t], m))
official, tight, masks = np.stack(official), np.stack(tight), np.stack(masks)
def fine(x): f = x.astype(np.float32); return f - cv2.GaussianBlur(f, (0, 0), 3)
det = np.stack([fine(g) for g in gens]); dt = det.copy()
for t in range(1, len(det) - 1):
    if lang[t - 1] == lang[t] == lang[t + 1]: dt[t] = .25 * det[t - 1] + .5 * det[t] + .25 * det[t + 1]
big = np.stack([cv2.GaussianBlur((m[..., 0] > .1).astype(np.float32), (0, 0), 4)[..., None] for m in masks])
tight_sharp = np.clip(tight.astype(np.float32) + .7 * big * dt, 0, 255).astype(np.uint8)
def flick(x):
    return float(np.mean([np.abs(x[t].astype(np.float32) - x[t - 1].astype(np.float32))[low[..., 0] > .5].mean() for t in range(1, len(x)) if lang[t] == lang[t - 1]]))
fr = flick(crops)
os.makedirs(out, exist_ok=True)
rows = [dict(arm=n, flicker_vs_real=round(flick(x) / fr, 3)) for n, x in (("plain_crop", gens), ("official_like", official), ("tight", tight), ("tight_sharp", tight_sharp))]
print(rows, flush=True)
csv.DictWriter(open(os.path.join(out, "scores.csv"), "w", newline=""), fieldnames=["arm", "flicker_vs_real"]).writeheader()
w_ = csv.DictWriter(open(os.path.join(out, "scores.csv"), "w", newline=""), fieldnames=["arm", "flicker_vs_real"]); w_.writeheader(); w_.writerows(rows)
arms = {"official_like": official, "tight": tight, "tight_sharp": tight_sharp}
random.seed(21); starts = [s for s in range(0, len(test) - 2 * FPS, 2 * FPS) if lang[s] == lang[s + 2 * FPS - 1]]; random.shuffle(starts)
jobs = [("official_like", "tight", s) for s in starts[:4]] + [("tight", "tight_sharp", s) for s in starts[4:8]]
key = []
for n, (x, y, s) in enumerate(jobs):
    pair = (x, y) if n % 2 == 0 else (y, x)
    fr_ = [np.concatenate([cv2.resize(arms[pair[0]][i], (512, 512), interpolation=cv2.INTER_CUBIC), cv2.resize(arms[pair[1]][i], (512, 512), interpolation=cv2.INTER_CUBIC)], axis=1) for i in range(s, s + 2 * FPS)]
    o = os.path.join(out, f"pair{n + 1:02d}.mp4")
    p = subprocess.Popen([FFMPEG, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1024x512", "-r", "25", "-i", "-", "-ss", f"{idx[test[s]] / FPS:.3f}", "-t", "2", "-i", wav, "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", o], stdin=subprocess.PIPE)
    for f in fr_: p.stdin.write(f.tobytes())
    p.stdin.close(); p.wait(); key.append((f"pair{n + 1:02d}.mp4", pair[0], pair[1]))
csv.writer(open(os.path.join(out, "KEY_private.csv"), "w", newline="")).writerows([("file", "left", "right")] + key)
np.savez(os.path.join(out, "frames_for_check.npz"), **{k: v[:200] for k, v in arms.items()}, plain=gens[:200])
print("done", flush=True)

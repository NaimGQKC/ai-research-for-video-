"""Mild, time-smoothed sharpening of MuseTalk's OWN mouth (nothing borrowed), CPU only. Uses cached P6 generated mouths.
Arms: base | us07 (strength 0.7) | us07t (0.7, detail averaged over 3 frames). Writes 12 blind pairs + private key.
python light_sharp.py DATA.npz P6_PREFIX OUT_DIR FULL16K.wav"""
import csv, os, random, subprocess, sys
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from split import FPS, HELD_OUT
data, p6, out, wav = sys.argv[1:5]
FFMPEG = os.path.join(os.path.dirname(sys.executable), "Library", "bin", "ffmpeg.exe")
d = np.load(data); idx, is_test = d["idx"], d["is_test"]; test = np.where(is_test)[0]; crops = d["crops"][test]
gens = np.load(p6 + "_gens.npz")["g"]
pp = np.load(p6 + "_fullpool.npz")["pts"][:, 48:68]          # mouth keypoints of pool frames
cx, cy = pp[..., 0].mean(), pp[..., 1].mean()
rx, ry = (pp[..., 0].max(1) - pp[..., 0].min(1)).mean() * 0.7, (pp[..., 1].max(1) - pp[..., 1].min(1)).mean() * 0.9 + 10
m = np.zeros(gens.shape[1:3], np.float32); cv2.ellipse(m, (int(cx), int(cy)), (int(rx), int(ry)), 0, 0, 360, 1.0, -1)
m = cv2.GaussianBlur(m, (0, 0), 6)[..., None]
lang = np.array(["en" if HELD_OUT["en_speech"][0] <= idx[i] / FPS < HELD_OUT["en_speech"][1] else "es" for i in test])
def fine(img): f = img.astype(np.float32); return f - cv2.GaussianBlur(f, (0, 0), 3)
det = np.stack([fine(g) for g in gens])
dt = det.copy()
for t in range(1, len(det) - 1):
    if lang[t - 1] == lang[t] == lang[t + 1]: dt[t] = .25 * det[t - 1] + .5 * det[t] + .25 * det[t + 1]
def add(dd, s): return np.clip(gens.astype(np.float32) + s * m[None] * dd, 0, 255).astype(np.uint8)
arms = {"base": gens, "us07": add(det, .7), "us07t": add(dt, .7)}
def flick(x):
    f = [np.abs(x[t].astype(np.float32) - x[t - 1].astype(np.float32))[m[..., 0] > .5].mean() for t in range(1, len(x)) if lang[t] == lang[t - 1]]
    return float(np.mean(f))
fr = flick(crops)
for k, v in arms.items(): print(k, "flicker vs real", round(flick(v) / fr, 3), flush=True)
os.makedirs(out, exist_ok=True)
random.seed(8)
starts = [s for s in range(0, len(test) - 2 * FPS, 2 * FPS) if lang[s] == lang[s + 2 * FPS - 1]]
random.shuffle(starts)
jobs = [("base", "us07", s) for s in starts[:6]] + [("base", "us07t", s) for s in starts[6:12]]
key = []
for n, (x, y, s) in enumerate(jobs):
    pair = (x, y) if n % 2 == 0 else (y, x)         # sides alternate, so no side is always the same version
    if (n // 2) % 2: pair = pair[::-1]
    fr_ = [np.concatenate([cv2.resize(arms[pair[0]][i], (512, 512), interpolation=cv2.INTER_CUBIC),
                           cv2.resize(arms[pair[1]][i], (512, 512), interpolation=cv2.INTER_CUBIC)], axis=1) for i in range(s, s + 2 * FPS)]
    o = os.path.join(out, f"pair{n + 1:02d}.mp4")
    p = subprocess.Popen([FFMPEG, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1024x512", "-r", "25", "-i", "-",
                          "-ss", f"{idx[test[s]] / FPS:.3f}", "-t", "2", "-i", wav, "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-shortest", o], stdin=subprocess.PIPE)
    for f in fr_: p.stdin.write(f.tobytes())
    p.stdin.close(); p.wait()
    key.append((f"pair{n + 1:02d}.mp4", pair[0], pair[1]))
csv.writer(open(os.path.join(out, "KEY_private.csv"), "w", newline="")).writerows([("file", "left", "right")] + key)
print("done", flush=True)

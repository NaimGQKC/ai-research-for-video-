"""P29 held-out (CPU): python p29_heldout.py DUMPDIR OUTDIR OUT.csv ID...   writes 640-px sk5 videos for SyncNet and colour/flicker numbers."""
import os, sys, csv, subprocess
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lab import load
from colour_arms import render
from lip_colour import stats
from tune import sharp
cv2.setNumThreads(2); FF = "C:/Users/anaim/anaconda3/envs/musetalk/Library/bin/ffmpeg.exe"; dump, out, table = sys.argv[1:4]; os.makedirs(out, exist_ok=True); rows = []
def lips(fr, pts): return np.array([(lambda v: v[:3] if v is not None else [np.nan] * 3)(stats(f, p.astype(float))) for f, p in zip(fr, pts)])
for i in sys.argv[4:]:
    D = load(dump, i); O, _ = render(D); H, W = D["frames"][0].shape[:2]; h = int(round(H * 640 / W / 2) * 2); r = lips(D["frames"], D["real_lm"]); r0 = np.nanmedian(r, 0)
    for arm, f in O.items():
        g = lips(f, D["glm"]); rows.append([i, arm, *np.round(np.nanmedian(g, 0) - r0, 2), round(float(np.nanmean(np.abs(np.diff(g[:, 0])))), 3), round(float(np.nanmean(np.abs(np.diff(r[:, 0])))), 3)])
    p = subprocess.Popen([FF, "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"640x{h}", "-r", str(float(D["fps"])), "-i", "-", "-i", os.path.join(dump, f"{i}.wav"), "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", f"{out}/sk5_{i}.mp4"], stdin=subprocess.PIPE)
    for c in O["sk5"]: p.stdin.write(np.ascontiguousarray(cv2.resize(c, (640, h), interpolation=cv2.INTER_AREA)).tobytes())
    p.stdin.close(); p.wait(); assert p.returncode == 0; print(rows[-3:], flush=True)
    with open(table, "w", newline="") as fh: w = csv.writer(fh); w.writerow("id arm dL da db lip_flicker real_lip_flicker".split()); w.writerows(rows)
print("P29 HELDOUT DONE")

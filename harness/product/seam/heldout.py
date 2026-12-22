"""P27 held-out (CPU): for each saved clip write s7 and k10 videos at 640 px for SyncNet, and the corner check per arm.
    python heldout.py DUMPDIR OUTDIR ID [ID ...]"""
import os, sys, csv, subprocess
import cv2, numpy as np
R = os.path.dirname(os.path.abspath(__file__)); sys.path += [R, os.path.join(R, "..", "..", "eval", "faults")]
from lab import load, paste
from tune import sharp
import orphan
cv2.setNumThreads(2)
FF = "C:/Users/anaim/anaconda3/envs/musetalk/Library/bin/ffmpeg.exe"
dump, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
for i in sys.argv[3:]:
    D = load(dump, i); H, W = D["frames"][0].shape[:2]; h = int(round(H * 640 / W / 2) * 2); rows = []
    for arm in ("s7", "k10"):
        p = subprocess.Popen([FF, "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"640x{h}", "-r", str(float(D["fps"])), "-i", "-", "-i", os.path.join(dump, f"{i}.wav"), "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", os.path.join(out, f"{arm}_{i}.mp4")], stdin=subprocess.PIPE)
        ex, sh = [], []
        for k in range(len(D["res"])):
            c = paste(D, k, arm); o = D["frames"][k]; rl = D["real_lm"][k]; bw = D["boxes"][k][2] - D["boxes"][k][0]
            ex.append(orphan.excess(c, o, rl, bw)); sh.append(sharp(c, rl, bw / 256.0) / (sharp(o, rl, bw / 256.0) + 1e-9))
            p.stdin.write(np.ascontiguousarray(cv2.resize(c, (640, h), interpolation=cv2.INTER_AREA)).tobytes())
        p.stdin.close(); p.wait(); assert p.returncode == 0
        rows.append([i, arm, round(float((np.array(ex) > 10).mean()), 4), round(float(np.mean(ex)), 2), round(float(np.median(sh)), 3)])
    with open(os.path.join(out, f"check_{i}.csv"), "w", newline="") as f: csv.writer(f).writerows(rows)
    print(i, rows[0][2], rows[1][2], flush=True)

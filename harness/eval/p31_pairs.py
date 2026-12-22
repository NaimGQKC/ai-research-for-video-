"""P31: one zoomed side-by-side clip, ours against LatentSync, sides shuffled per clip.  python p31_pairs.py N ID RUN OUTDIR   (key line goes to OUTDIR/key_N.csv)"""
import os, random, subprocess, sys
import cv2, numpy as np
sys.path.insert(0, "C:/Users/anaim/ai-research-for-video-/harness/product/seam")
import lab
from package import render_pk
cv2.setNumThreads(2); n, i, run, out = sys.argv[1:5]; W = "C:/Users/anaim/ai-video-work/"; FF = "C:/Users/anaim/anaconda3/envs/musetalk/Library/bin/ffmpeg.exe"; PW, PH = 640, 640
D = lab.load(W + "seam/dump", i); c = cv2.VideoCapture(W + f"runs/{run}_{i}/out.mp4"); ls = []
while True:
    ok, f = c.read()
    if not ok: break
    ls.append(f)
V = {"ours": render_pk(D), run: ls}; order = list(V); random.Random(f"p31{n}{i}{run}").shuffle(order)
lm = np.median(D["real_lm"], axis=0); top, bot = lm[27, 1], lm[8, 1]; h = (bot - top) * 1.5; w = h * PW / PH; cx = lm[48:68, 0].mean(); y1 = int(top - .15 * h); x1 = int(cx - w / 2); x2, y2 = int(x1 + w), int(y1 + h)
p = subprocess.Popen([FF, "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{PW * 2 + 8}x{PH}", "-r", "25", "-i", "-", "-i", W + f"p31/in/{i}.wav", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "48000", "-shortest", f"{out}/pair_{n}.mp4"], stdin=subprocess.PIPE)
def panel(f, t):
    q = cv2.copyMakeBorder(f, 500, 500, 500, 500, cv2.BORDER_REPLICATE)[y1 + 500:y2 + 500, x1 + 500:x2 + 500]; q = cv2.resize(q, (PW, PH), interpolation=cv2.INTER_CUBIC)
    cv2.putText(q, t, (12, 40), 0, 1.2, (0, 0, 0), 5); cv2.putText(q, t, (12, 40), 0, 1.2, (255, 255, 255), 2); return q
for k in range(min(len(v) for v in V.values())): p.stdin.write(np.ascontiguousarray(np.hstack([panel(V[order[0]][k], n + "A"), np.zeros((PH, 8, 3), np.uint8), panel(V[order[1]][k], n + "B")])).tobytes())
p.stdin.close(); p.wait(); assert p.returncode == 0; open(f"{out}/key_{n}.csv", "w").write(f"{n},{i},{order[0]},{order[1]}\n")

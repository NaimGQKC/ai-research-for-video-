"""Blind A/B video from two LatentSync-type runs.  pairs_blind.py OUTDIR SEED ARM1=RUNPREFIX ARM2=RUNPREFIX ID...   (RUNPREFIX may be a|b: first that exists)
FACE=1 pastes both sides inside the face outline only.  Sides and order shuffled from SEED; every pair is shown twice; keys go to OUTDIR/KEY_*.csv (private)."""
import os, random, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
import cv2, numpy as np
import p32_render as p
from lab import load
FF = "C:/Users/anaim/anaconda3/envs/musetalk/Library/bin/ffmpeg.exe"
def one(job):
    out, m, i, arms = job; D = load(p.DUMP, i); n = len(D["res"]); V = []
    for a, runs in arms: r = next(q for q in runs.split("|") if os.path.exists(p.W + f"runs/{q}_{i}/raw.npz")); V.append(p.render_ls(D, i, r, face=os.environ.get("FACE") == "1"))
    lm = np.median(D["real_lm"], axis=0); top, bot = lm[27, 1], lm[8, 1]; q = int((bot - top) * 1.5); x1, y1 = int(lm[48:68, 0].mean() - q / 2), int(top - .15 * q); wav = next(w for w in (p.W + f"p32/in/{i}.wav", p.W + f"p31/in/{i}.wav") if os.path.exists(w))
    def panel(f, t):
        c = cv2.resize(cv2.copyMakeBorder(f, 500, 500, 500, 500, cv2.BORDER_REPLICATE)[y1 + 500:y1 + q + 500, x1 + 500:x1 + q + 500], (640, 640), interpolation=cv2.INTER_CUBIC); cv2.putText(c, t, (12, 40), 0, 1.2, (0, 0, 0), 5); cv2.putText(c, t, (12, 40), 0, 1.2, (255, 255, 255), 2); return c
    t = f"{out}/pair_{m:02d}.mp4"; p.write(t, [np.hstack([panel(V[0][k], f"{m}A"), np.zeros((640, 8, 3), np.uint8), panel(V[1][k], f"{m}B")]) for k in range(n)], (1288, 640), wav, 16)
    open(f"{out}/KEY_{m:02d}.csv", "w").write(f"{m},{i},{arms[0][0]},{arms[1][0]}\n"); return t
if __name__ == "__main__":
    out, seed = sys.argv[1], int(sys.argv[2]); arms = [a.split("=") for a in sys.argv[3:5]]; ids = sys.argv[5:]; os.makedirs(out, exist_ok=True); rng = random.Random(seed); rng.shuffle(ids)
    side = [k % 2 for k in range(len(ids))]; rng.shuffle(side); J = [(out, m, i, arms[::-1] if s else arms) for m, (i, s) in enumerate(zip(ids, side), 1)]
    with ProcessPoolExecutor(3) as ex: F = list(ex.map(one, J))
    ins = sum([["-i", f] for f in F for _ in (0, 1)], []); k = len(F) * 2; fc = "".join(f"[{j}:v]setsar=1,fps=25[v{j}];[{j}:a]aresample=44100[a{j}];" for j in range(k)) + "".join(f"[v{j}][a{j}]" for j in range(k)) + f"concat=n={k}:v=1:a=1[v][a]"
    subprocess.run([FF, "-y", "-v", "error", *ins, "-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", out + "/blind.mp4"], check=True); print("BLIND", len(F), "pairs", round(os.path.getsize(out + "/blind.mp4") / 2**20, 1), "MiB")

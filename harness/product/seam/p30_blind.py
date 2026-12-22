"""P30 eye test: 14 random held-out pairs, s7 against the package, sides shuffled, zoomed on the lower face.
    python blind.py DUMPDIR IDS.txt OUTDIR"""
import os, sys, csv, random, subprocess
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lab import load
from colour_arms import render
from package import render_pk
FF = "C:/Users/anaim/anaconda3/envs/musetalk/Library/bin/ffmpeg.exe"
dump, idfile, out = sys.argv[1:4]; os.makedirs(out, exist_ok=True)
rng = random.Random(38); ids = [x.strip() for x in open(idfile) if x.strip()]
pairs = rng.sample(ids, 14); key = []; parts = []; PW, PH = 640, 520

def crop_box(D):   # nose to below the chin, a bit wider than the face box; one fixed box per clip
    lm = np.median(D["real_lm"], axis=0); top, bottom = lm[30, 1], lm[8, 1]; h = (bottom - top) * 1.25
    w = h * PW / PH; cx = lm[48:68, 0].mean(); y1 = int(top - 0.08 * h)
    return int(cx - w / 2), y1, int(cx + w / 2), int(y1 + h)

for n, i in enumerate(pairs, 1):
    D = load(dump, i); O = render(D, ("s7",))[0]; O["pk"] = render_pk(D); order = ["s7", "pk"]; rng.shuffle(order); key.append([n, i, order[0], order[1]])
    x1, y1, x2, y2 = crop_box(D); H, W = D["frames"][0].shape[:2]
    part = os.path.join(out, f"pair_{n:02d}.mp4"); parts.append(part)
    p = subprocess.Popen([FF, "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{PW * 2 + 8}x{PH}", "-r", "25", "-i", "-", "-i", os.path.join(dump, f"{i}.wav"),
                          "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "48000", "-shortest", part], stdin=subprocess.PIPE)
    def panel(k, arm, letter):
        c = O[arm][k]; pad = cv2.copyMakeBorder(c, 400, 400, 400, 400, cv2.BORDER_REPLICATE)
        t = cv2.resize(pad[y1 + 400:y2 + 400, x1 + 400:x2 + 400], (PW, PH), interpolation=cv2.INTER_CUBIC)
        cv2.putText(t, f"{n}{letter}", (10, 36), 0, 1.1, (0, 0, 0), 4); cv2.putText(t, f"{n}{letter}", (10, 36), 0, 1.1, (255, 255, 255), 2); return t
    for k in range(len(D["res"])):
        p.stdin.write(np.ascontiguousarray(np.hstack([panel(k, order[0], "A"), np.zeros((PH, 8, 3), np.uint8), panel(k, order[1], "B")])).tobytes())
    p.stdin.close(); p.wait(); assert p.returncode == 0; print(n, i, flush=True)

lst = os.path.join(out, "list.txt"); open(lst, "w").write("".join(f"file '{os.path.basename(x)}'\n" for x in parts))
subprocess.run([FF, "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", os.path.join(out, "p30_blind.mp4")], check=True)
with open(os.path.join(out, "KEY_private.csv"), "w", newline="") as f: w = csv.writer(f); w.writerow(["pair", "id", "A", "B"]); w.writerows(key)
open(os.path.join(out, "answers.txt"), "w", encoding="utf-8").write(
    "For each pair: which mouth looks more REAL? Write A, B or same.\n"
    "If one side has a new problem, add it after, e.g.  7: A, B has a shadow\n\n" + "".join(f"{n}: \n" for n in range(1, 15)))
print("BLIND DONE")

"""Ear test of doc 68.   voice_emote_ab.py ARM ARM ARM   Each arm gives its right-worded take with the best likeness; the line is the first in story order where all arms reach 0.75, otherwise the first where all have right words.  Same loudness, blind order.   musetalk python"""
import csv, glob, json, os, random, subprocess, sys
import voice_emote as V
T, O = V.T, V.D + "out/"; A = sys.argv[1:]; g = lambda p: {k: v for f in glob.glob(T + p) for k, v in json.load(open(f)).items()}; K, M = g("words_*.json"), g("melody.json")
best = lambda a, l: max([(K[k][1], k) for s in V.SEEDS if K[k := f"{a}_{l}_{s}"][0]], default=None)
B = {l: [best(a, l) for a in A] for l in V.LINES}; right = [l for l in B if all(B[l])]; l = next((l for l in right if min(b[0] for b in B[l]) >= .75), right[0]); print("line:", l, V.LINES[l]); order = list(range(len(A))); random.Random(int.from_bytes(os.urandom(4), "big")).shuffle(order); fs, n = [], 0
for i, j in enumerate(order):
    f = f"{T}ab_{i}.mp4"; d = M[B[l][j][1]][-1] + .6; n += d; fs.append(f)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"color=c=0x101418:s=720x720:r=25:d={d}", "-i", f"{T}{B[l][j][1]}.wav", "-af", "loudnorm=I=-16:TP=-1.5,apad,aresample=48000", "-ac", "1", "-vf", f"drawtext=fontfile='C\\:/Windows/Fonts/arialbd.ttf':text='{'ABCD'[i]}':fontsize=320:fontcolor=white:x=(w-tw)/2:y=(h-th)/2", "-t", str(d), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", f], check=True)
open(T + "ab.txt", "w").write("".join(f"file '{f}'\n" for f in fs)); subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", T + "ab.txt", "-c", "copy", O + "emotion.mp4"], check=True)
w = csv.writer(open(O + "KEY_emotion.csv", "w", newline="")); w.writerow(["letter", "arm", "file"]); w.writerows(["ABCD"[i], A[j], B[l][j][1]] for i, j in enumerate(order)); print("arms", sorted(A), "length", round(n, 1), "s; lowest likeness", round(min(b[0] for b in B[l]), 2))

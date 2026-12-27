"""Trial 25 ear test (doc 67): the first line, in story order, whose seed-1 takes of all three arms have the right words and fit in 28 s together; same loudness, blind order.   musetalk python"""
import json, glob, os, random, subprocess, sys, wave
T = "C:/Users/anaim/ai-video-work/voice/t25/"; O = "C:/Users/anaim/ai-video-work/voice/out/"; import voice_lively as V
K = {k: v for f in glob.glob(T + "words_*.json") for k, v in json.load(open(f)).items()}; P = json.load(open(T + "pick.json")); M = json.load(open(T + "melody.json"))
for l in V.LINES:
    a = {"q": f"q_{l}_1", "qp": P[f"{l}_1"], "z1": f"z1_{l}_1"}; n = sum(M[k][9] for k in a.values()); ok = all(K[k][0] for k in a.values()) and len(set(a.values())) == 3 and 15 <= n <= 28
    print(l, round(n, 1), ok)
    if ok: break
print(V.LINES[l]); order = list(a); random.Random(int.from_bytes(os.urandom(4), "big")).shuffle(order); fs = []
for i, x in enumerate(order):
    f = f"{T}ab_{i}.mp4"; d = M[a[x]][9] + .5; fs.append(f)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"color=c=0x101418:s=720x720:r=25:d={d}", "-i", f"{T}{a[x]}.wav", "-af", "loudnorm=I=-16:TP=-1.5,apad,aresample=48000", "-ac", "1", "-vf", f"drawtext=fontfile='C\\:/Windows/Fonts/arialbd.ttf':text='{'ABC'[i]}':fontsize=320:fontcolor=white:x=(w-tw)/2:y=(h-th)/2", "-t", str(d), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", f], check=True)
open(T + "ab.txt", "w").write("".join(f"file '{f}'\n" for f in fs)); subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", T + "ab.txt", "-c", "copy", O + "livelier.mp4"], check=True)
open(O + "KEY_livelier.csv", "w").write("letter,arm,file\n" + "".join(f"{'ABC'[i]},{x},{a[x]}\n" for i, x in enumerate(order)))

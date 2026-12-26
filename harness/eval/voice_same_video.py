"""Trial 20 (doc 64): listening video.  voice_same_video.py TAG SEED SYSTEM ...   per line all systems and the hidden real recording, shuffled, letters A, B, ...; key in voice/out/KEY_TAG.csv, not printed.   LINES_ONLY="v2 m5" and NO_REAL=1 make a short pair test"""
import json, os, random, subprocess, sys, wave
import cv2, numpy as np
D = "C:/Users/anaim/ai-video-work/voice/"; tag, seed, *S = sys.argv[1:]; g = random.Random(int(seed)); L = list(json.load(open(D + "same/lines.json", encoding="utf-8"))); L = os.environ["LINES_ONLY"].split() if os.environ.get("LINES_ONLY") else L; g.shuffle(L); fr, snd, key = [], [], []
def rd(f): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-af", "loudnorm=I=-18:TP=-2", "-ar", "24000", "-f", "s16le", "-"], check=True, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, timeout=60).stdout, np.int16)
def card(t, sub, x):
    x = np.r_[x, np.zeros(-len(x) % 960, np.int16)]; snd.append(x); c = np.full((540, 960, 3), 28, np.uint8)
    for s, k, y, q in ((t, 9 if len(t) == 1 else 4, 330, 12), (sub, 1.6, 470, 3)): (w, h), _ = cv2.getTextSize(s, 0, k, q); cv2.putText(c, s, ((960 - w) // 2, y), 0, k, (255, 255, 255), q, cv2.LINE_AA)
    fr.extend([c] * (len(x) // 960))
for i, n in enumerate(L, 1):
    A = S + ([] if os.environ.get("NO_REAL") else ["real"]); g.shuffle(A); card(f"LINE {i}", "", np.zeros(24000, np.int16))
    for k, s in enumerate(A): card("ABCDEFG"[k], f"line {i}", np.r_[rd(D + f"same/{n if s == 'real' else s + '_' + n}.wav"), np.zeros(14400, np.int16)]); key.append(f"{i},{'ABCDEFG'[k]},{s},{n}")
w = wave.open(D + "out/_s.wav", "wb"); w.setparams((1, 2, 24000, 0, "NONE", "")); w.writeframes(np.concatenate(snd).tobytes()); w.close(); o = D + f"out/{tag}.mp4"
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "960x540", "-r", "25", "-i", "-", "-i", D + "out/_s.wav", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", o], stdin=subprocess.PIPE)
for f in fr: p.stdin.write(f.tobytes())
p.stdin.close(); assert p.wait() == 0; open(D + f"out/KEY_{tag}.csv", "w").write("\n".join(key)); print(o, round(len(fr) / 25, 1), "s,", len(key), "clips")

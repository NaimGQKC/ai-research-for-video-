"""Numbered takes on cards after the real voice.  make_takes.py SEED TAG FILE...   order shuffled, key in out/KEY_TAG.csv (not printed)"""
import sys, random, subprocess, wave, os
import cv2, numpy as np
D = "C:/Users/anaim/ai-video-work/voice/"; seed, tag, *F = sys.argv[1:]; random.Random(int(seed)).shuffle(F); gap = np.zeros(int(24000 * .9), np.int16)
def rd(f):
    o = D + "out/_t.wav"; subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f, "-ac", "1", "-af", "loudnorm=I=-18:TP=-2", "-ar", "24000", o], check=True); w = wave.open(o); return np.frombuffer(w.readframes(w.getnframes()), np.int16)
snd = []; fr = []
for s, t in zip([rd(D + "ref/me_lively.wav")[:24000 * 6]] + [rd(f) for f in F], ["REAL YOU"] + [str(k + 1) for k in range(len(F))]):
    s = np.r_[s, gap]; s = np.r_[s, np.zeros(-len(s) % 960, np.int16)]; snd.append(s); c = np.full((540, 960, 3), 28, np.uint8); k = 9 if len(t) == 1 else 4; (w, h), _ = cv2.getTextSize(t, 0, k, 12); cv2.putText(c, t, ((960 - w) // 2, 320), 0, k, (255, 255, 255), 12, cv2.LINE_AA); fr += [c] * (len(s) // 960)
w = wave.open(D + "out/_s.wav", "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(np.concatenate(snd).tobytes()); w.close(); o = D + f"out/{tag}.mp4"
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "960x540", "-r", "25", "-i", "-", "-i", D + "out/_s.wav", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", o], stdin=subprocess.PIPE)
for f in fr: p.stdin.write(f.tobytes())
p.stdin.close(); p.wait(); open(D + f"out/KEY_{tag}.csv", "w").write("\n".join(f"{k + 1},{os.path.basename(f)}" for k, f in enumerate(F))); print(o, round(len(fr) / 25, 1), "s")

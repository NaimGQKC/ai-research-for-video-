"""P38: pick unused 3 s footage windows and own-voice speech from the long originals (CPU).  p38_windows.py FACE   -> prints JSON {face, used, windows, voices}"""
import json, os, subprocess, sys, wave
import cv2, numpy as np
W = "C:/Users/anaim/ai-video-work/"; FF = "C:/Users/anaim/anaconda3/envs/musetalk/Library/bin/ffmpeg.exe"; f = sys.argv[1]; src = W + ("testset/train_raw/steve.webm" if f == "presenter" else f"faces/{f}/{f}.webm"); os.makedirs(W + "p38", exist_ok=True)
S = (96, 54); small = lambda v: np.frombuffer(subprocess.run([FF, "-v", "error", "-i", v, "-an", "-vf", f"fps=5,scale={S[0]}:{S[1]},format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout, np.uint8).reshape(-1, S[1], S[0]).astype(np.float32)
O = small(src); used = []
for c in ([W + f"ft/clips/{q}.mp4" for q in ("en_driver", "en_real")] if f == "presenter" else [W + f"faces_proc/{f}.mp4"] if os.path.exists(W + f"faces_proc/{f}.mp4") else []):
    q = small(c)[10:60:10]; e = np.array([np.mean([np.abs(O[k + 10 * j] - q[j]).mean() for j in range(len(q))]) for k in range(len(O) - 10 * len(q))]); k = int(e.argmin()); used.append([round((k - 10) / 5, 1), round((k - 10) / 5 + 15.4, 1), round(float(e.min()), 2)])
if f == "en_omar": used.append([20, 65, 0])   # the 45 s rehearsal
wav = W + f"p38/{f}.wav"; subprocess.run([FF, "-y", "-v", "error", "-i", src, "-vn", "-ar", "16000", "-ac", "1", wav], check=True); a = np.frombuffer(wave.open(wav).readframes(10 ** 9), np.int16).astype(np.float32); r = np.sqrt((a[:len(a) // 1600 * 1600].reshape(-1, 1600) ** 2).mean(1)); talk = r > np.quantile(r, .9) * .15
c = cv2.VideoCapture(src); fps = c.get(5); det = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml"); T, B = [], []; k = 0; step = max(1, round(fps / 4))
while c.grab():
    if k % step == 0:
        g = cv2.cvtColor(c.retrieve()[1], cv2.COLOR_BGR2GRAY); z = 480 / g.shape[1]; b = det.detectMultiScale(cv2.resize(g, None, fx=z, fy=z), 1.1, 5, minSize=(40, 40)); T.append(k / fps); B.append(max(b, key=lambda q: q[2]) / z if len(b) else [np.nan] * 4)
    k += 1
T, B = np.array(T), np.array(B, float); end = min(T[-1], len(r) / 10); free = lambda t, d, m=1: all(t + d + m < u[0] or t > u[1] + m for u in used)
cand = []
for t in np.arange(8, end - 6, 1.0):
    m = (T >= t) & (T < t + 3.2); b = B[m]; s = talk[int(t * 10):int(t * 10) + 32].mean(); cut = np.abs(np.diff(O[int(t * 5):int(t * 5) + 17], axis=0)).mean((1, 2)).max()
    if free(t, 3.2) and np.isfinite(b[:, 0]).all() and s > .6 and cut < 12 and np.ptp(b[:, 2]) < .25 * b[:, 2].mean(): cand.append((round(float(t), 1), round(float(b[:, 2].mean())), round(float(np.ptp(b[:, 0] + b[:, 2] / 2) / b[:, 2].mean()), 2)))
voice = [round(float(t), 1) for t in np.arange(5, end - 5, .5) if talk[int(t * 10):int(t * 10) + 30].mean() > .85]
N = int(sys.argv[2]) if len(sys.argv) > 2 else 5; rng = np.random.default_rng(38); order = rng.permutation(len(cand)); win = []
for j in order:
    if len(win) < N and all(abs(cand[j][0] - w[0]) > 8 for w in win): win.append(cand[j])
vo = []
for w in win:   # own voice from a moment at least 15 s away from the picture, no voice moment twice
    p = [t for t in voice if abs(t - w[0]) > 15 and all(abs(t - v) > 4 for v in vo)]; vo.append(float(rng.choice(p)) if p else None)
print(json.dumps(dict(face=f, used=used, candidates=len(cand), windows=win, voices=vo)))

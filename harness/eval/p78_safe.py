"""P78, second try: keep the block of 16 frames where the sound changes fastest.   p78_safe.py ID..."""
import os, shutil, sys, wave, numpy as np
R = "C:/Users/anaim/ai-video-work/runs/"
def pace(f, n):   # change of the sound per video frame
    w = wave.open(f); sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float); x = x.reshape(-1, w.getnchannels()).mean(1); L = sr // 25; x = np.pad(x, (0, max(0, (n + 1) * L - len(x))))
    S = np.abs(np.fft.rfft(x[:n * L].reshape(n, L) * np.hanning(L), axis=1)) ** 2; q = np.fft.rfftfreq(L, 1 / sr); e = 700 * (10 ** (np.linspace(2595 * np.log10(1 + 80 / 700), 2595 * np.log10(1 + 7600 / 700), 25) / 2595) - 1); M = np.log(np.stack([S[:, (q >= a) & (q < b + 26)].mean(1) for a, b in zip(e, e[1:])], 1) + 1e3)
    d = np.r_[0, np.abs(np.diff(M, axis=0)).mean(1)]; p = S.sum(1); return np.where(p > p.max() * 1e-3, d, 0)
for i in sys.argv[1:]:
    a, b = (dict(np.load(f"{R}{p}{i}/raw.npz")) for p in ("p70_b4_", "p78_h4_")); n = len(a["faces"]); d = pace(f"C:/Users/anaim/ai-video-work/p32/in/{i}.wav", n); B = [slice(k, min(k + 16, n)) for k in range(0, n, 16)]; B = [s for s in B if s.stop - s.start >= 8]; s = max(B, key=lambda s: d[s].mean())
    b["faces"][s] = a["faces"][s]; o = f"{R}p78_s4_{i}"; os.makedirs(o, exist_ok=True); np.savez(o + "/raw.npz", **b); shutil.copy(f"{R}p70_b4_{i}/run.json", o); print(i, "kept", s.start, s.stop, [round(float(d[q].mean()), 2) for q in B], flush=True)

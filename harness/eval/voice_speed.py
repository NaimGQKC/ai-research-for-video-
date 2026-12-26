"""Trials 21 and 22 (doc 64): how many times faster than the owner on the same words, mean of seeds.  voice_speed.py ARM ...   first arm = the one to beat"""
import glob, json, sys, wave, numpy as np
D = "C:/Users/anaim/ai-video-work/voice/"; L = list(json.load(open(D + "same/lines.json", encoding="utf-8")))
def dur(f):   # first to last loud 10 ms, limit 18 dB under the loud parts
    w = wave.open(f); y = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float); n = w.getframerate() // 100; k = len(y) // n; r = np.convolve(np.sqrt((y[:k * n].reshape(k, n) ** 2).mean(1)), np.ones(3) / 3, "same"); i = np.where(r > .12 * np.quantile(r, .95))[0]; return (i[-1] - i[0]) / 100
B = None
for a in sys.argv[1:]:
    z = np.array([np.mean([dur(D + f"same/{l}.wav") / dur(f) for f in sorted(glob.glob(D + f"t21/{a}_{l}_*.wav"))]) for l in L]); e = abs(z - 1); B = e if B is None else B
    print(f"{a:6} " + "  ".join(f"{l} {x:.2f}" for l, x in zip(L, z)) + f"   mean {z.mean():.3f}   closer than {sys.argv[1]}: {int((e < B).sum())} of {len(L)}")

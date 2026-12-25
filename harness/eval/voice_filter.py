"""Voice trial 4 filter (doc 58), fixed before the takes: middle pitch within 10 % of 103 Hz; not the slowest of its five if over 10 % slower than the middle one. Pick = closest to 103 Hz. Words are checked apart."""
import librosa, numpy as np
from concurrent.futures import ProcessPoolExecutor
D = "C:/Users/anaim/ai-video-work/voice/chk/"; SEED = range(21, 26)
def f(a):
    y, s = librosa.load(D + f"hook_{a[0]}_{a[1]}.wav", sr=16000); f0, v, _ = librosa.pyin(y, fmin=65, fmax=350, sr=s); q = f0[v]; return a, np.median(q), len(y) / s, 12 * np.log2(np.quantile(q, .9) / np.quantile(q, .1))
if __name__ == "__main__":
    A = [(h, s) for h in ("surprise", "worry", "excited") for s in SEED]
    with ProcessPoolExecutor(4) as ex: X = {a: r for a, *r in ex.map(f, A)}
    for h in ("surprise", "worry", "excited"):
        T = [X[h, s][1] for s in SEED]; ok = {}
        for s in SEED:
            p, t, g = X[h, s]; bad = (["pitch"] if abs(p / 103 - 1) > .1 else []) + (["slow"] if t == max(T) and t > 1.1 * np.median(T) else []); ok[s] = (abs(p - 103), bad); print(h, s, f"pitch {p:.0f} Hz, {t:.1f} s, movement {g:.1f} st", "OUT " + "+".join(bad) if bad else "ok")
        k = [s for s in SEED if not ok[s][1]]; print("  pick", min(k, key=lambda s: ok[s][0]) if k else "none")

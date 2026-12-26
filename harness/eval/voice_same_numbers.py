"""Trial 20 (doc 64), numbers beside the ear test: each system's take against the real recording of the same words.  voice_same_numbers.py SYSTEM ...   musetalk python, processor"""
import json, sys, numpy as np, librosa; from concurrent.futures import ProcessPoolExecutor
D = "C:/Users/anaim/ai-video-work/voice/"; L = list(json.load(open(D + "same/lines.json", encoding="utf-8")))
def one(f):
    y, s = librosa.load(f, sr=16000); r = librosa.feature.rms(y=y, frame_length=640, hop_length=160)[0]; i = np.where(r > .12 * np.quantile(r, .95))[0]; y = y[i[0] * 160:(i[-1] + 1) * 160]
    f0, v, _ = librosa.pyin(y, fmin=65, fmax=350, sr=s, hop_length=160, frame_length=1024); m = librosa.feature.mfcc(y=y, sr=s, n_mfcc=20, n_mels=40, hop_length=160, n_fft=640)[1:]; m = (m - m.mean(1, keepdims=True)) / (m.std(1, keepdims=True) + 1e-6)   # per file: takes the microphone out
    return len(y) / s, 12 * np.log2(np.where(v, f0, np.nan) / 100), m[:, :len(f0)]
def pair(a, b):
    c, p = librosa.sequence.dtw(a[2], b[2], metric="cosine"); p = p[::-1]; x, y = a[1][p[:, 0]], b[1][p[:, 1]]; k = ~np.isnan(x) & ~np.isnan(y); sp = lambda z: np.nanquantile(z, .9) - np.nanquantile(z, .1)
    return [a[0] / b[0], np.nanmedian(b[1]) - np.nanmedian(a[1]), sp(a[1]), sp(b[1]), np.corrcoef(x[k], y[k])[0, 1], c[-1, -1] / len(p)]
if __name__ == "__main__":
    S = sys.argv[1:]; F = [D + f"same/{n}.wav" for n in L] + [D + f"same/{s}_{n}.wav" for s in S for n in L]
    with ProcessPoolExecutor(3) as ex: Z = dict(zip(F, ex.map(one, F)))
    print("system line   faster than real   pitch higher by st   pitch movement real / copy st   melody match   sound distance")
    for s in S:
        T = [pair(Z[D + f"same/{n}.wav"], Z[D + f"same/{s}_{n}.wav"]) for n in L]
        for n, t in zip(L + ["MEAN"], T + [np.mean(T, 0)]): print(f"{s:6} {n:5} x{t[0]:.2f}   {t[1]:+.1f}   {t[2]:.1f} / {t[3]:.1f}   {t[4]:+.2f}   {t[5]:.3f}")

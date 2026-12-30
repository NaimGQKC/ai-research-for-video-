"""Which word of a spoken line stands out?  marks(wav, times) -> one number per word: pitch peak, loudness peak and length per syllable, each against the rest of the line, equal weights (doc 110).
Own measure: the models that hear stress may not be used commercially.  times: [[word, start, end], ...] from word_times.py."""
import re, sys, wave
import numpy as np


def syllables(w): return max(1, len(re.findall(r"[aeiouyáéíóúü]+", re.sub(r"(?<=[^aeiouy])e(d|s)?$", "", re.sub(r"[^a-záéíóúüñ]", "", w.lower())))))
def track(wav):   # pitch in half tones (nan = no voice) and loudness in dB, every 10 ms
    import librosa
    y, s = librosa.load(wav, sr=16000); h = 160; db = 20 * np.log10(librosa.feature.rms(y=y, frame_length=640, hop_length=h)[0] + 1e-6); f, _, _ = librosa.pyin(y, fmin=65, fmax=450, sr=s, hop_length=h, frame_length=1024)
    n = min(len(f), len(db)); return 12 * np.log2(f[:n] / 100), db[:n]
def raw(wav, T):   # per word: pitch peak, loudness peak, seconds per syllable
    st, db = track(wav); lo = np.nanquantile(st, .1) if np.isfinite(st).any() else 0.; R = []
    for w, a, b in T:
        i, j = int(a * 100), max(int(a * 100) + 3, int(b * 100)); p = st[i:j]; p = p[np.isfinite(p)]; d = db[i:j]
        R.append([np.quantile(p, .9) if len(p) > 2 else lo, np.sort(d)[-3:].mean() if len(d) else db.min(), (b - a) / syllables(w)])
    return np.array(R)
def marks(wav, T, weights=(1, 1, 1)):
    R = raw(wav, T); R[:, 2] = np.log(np.maximum(R[:, 2], .03)); return ((R - np.median(R, 0)) / (R.std(0) + 1e-6)) @ np.array(weights, float) / sum(weights)

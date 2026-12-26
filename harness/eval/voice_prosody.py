"""How the copy talks, not whose voice it is (doc 58): speed, pauses, pitch movement, loudness movement; real recordings in windows of 8 s against takes.  voice_prosody.py DIR/ARM ...   processor only, 2 workers"""
import glob, sys; from concurrent.futures import ProcessPoolExecutor
import librosa, numpy as np; from scipy.signal import find_peaks
D = "C:/Users/anaim/ai-video-work/voice/"; NAMES = ["syll/s", "syll/s talking", "pause %", "pauses/10s", "pause len", "pitch Hz", "pitch span st", "pitch step st", "loud sd dB"]
def one(a):
    f, o, d = a; y, s = librosa.load(f, sr=16000, offset=o, duration=d); h = 160; r = librosa.feature.rms(y=y, frame_length=640, hop_length=h)[0]; db = 20 * np.log10(r + 1e-6); db -= np.quantile(db, .95); sp = db > -25
    i = np.where(sp)[0]; a0, a1 = i[0], i[-1]; q = ~sp[a0:a1 + 1]; e = np.diff(np.r_[0, q.astype(int), 0]); L = (np.where(e == -1)[0] - np.where(e == 1)[0]) * h / s; L = L[L >= .15]; T = (a1 - a0) * h / s   # pauses inside, from 0.15 s
    f0, v, _ = librosa.pyin(y, fmin=65, fmax=400, sr=s, hop_length=h, frame_length=1024); v = v[:len(db)]; f0 = f0[:len(db)]
    k = np.convolve(db, np.hanning(7) / np.hanning(7).sum(), "same"); p, _ = find_peaks(k, height=-22, prominence=2); p = [x for x in p if v[max(0, x - 2):x + 3].any()]   # syllable = loudness peak with a voiced core
    st = 12 * np.log2(f0[v] / 100); g = np.where(v)[0]; seg = np.split(g, np.where(np.diff(g) > 1)[0] + 1); m = [np.median(12 * np.log2(f0[x] / 100)) for x in seg if len(x) >= 5]
    return [len(p) / T, len(p) / (T - L.sum()), 100 * L.sum() / T, 10 * len(L) / T, L.mean() if len(L) else 0, np.median(f0[v]), np.quantile(st, .9) - np.quantile(st, .1), np.mean(np.abs(np.diff(m))) if len(m) > 1 else 0, db[sp].std()]
if __name__ == "__main__":
    J = {"REAL video": [(D + "ref/a16.wav", o, 7.5) for o in np.arange(0, 45, 7.5)], "REAL memo": [(D + "ref/b16.wav", o, 7.5) for o in np.arange(0, 45, 7.5)]}
    for a in sys.argv[1:]:
        d, m = a.split("/"); J[a] = [(f, 0, None) for f in sorted(glob.glob(f"{D}{d}/{m}_[a-z]*_[0-9]*.wav"))]
    X = [j for v in J.values() for j in v]
    with ProcessPoolExecutor(2) as ex: Z = list(ex.map(one, X, chunksize=4))
    print(f"{'':12}" + "".join(f"{n:>15}" for n in NAMES)); i = 0
    for n, v in J.items(): z = np.array(Z[i:i + len(v)]); i += len(v); print(f"{n:12}" + "".join(f"{a:9.2f} ±{b:4.1f}" for a, b in zip(z.mean(0), z.std(0))) + f"  n {len(v)}", flush=True)
    i = sum(len(v) for v in list(J.values())[:2]); print("\nby script")
    for a in sys.argv[1:]:
        F = [j[0] for j in J[a]]; z = np.array(Z[i:i + len(F)]); i += len(F); H = [f.replace("\\", "/").split("/")[-1].split("_")[-2] for f in F]
        for h in sorted(set(H)): print(f"{a + ' ' + h:20}" + "".join(f"{x:8.2f}" for x in z[[k == h for k in H]].mean(0)))

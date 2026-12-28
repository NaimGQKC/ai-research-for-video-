"""Trial 34, step 0 (doc 85): in what does the copy still talk differently from the person?  Real recordings in pieces of 5 s against finished lines.   voice_gap.py NAME=glob ...   processor only
Beside voice_prosody.py: stress = how far the strongest syllable stands above the middle one (dB, semitones), beat = how uneven the time between syllables is, effort = share of 1 to 5 kHz (a raised voice has more; depends on the microphone too)"""
import glob, os, sys; from concurrent.futures import ProcessPoolExecutor
import librosa, numpy as np; from scipy.signal import find_peaks; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import voice_prosody as M
NAMES = ["syll/s", "pause %", "pitch Hz", "span st", "step st", "loud sd", "stress dB", "stress st", "beat", "effort dB"]
def one(a):
    z = M.one(a); f, o, d = a; y, s = librosa.load(f, sr=16000, offset=o, duration=d); h = 160; db = 20 * np.log10(librosa.feature.rms(y=y, frame_length=640, hop_length=h)[0] + 1e-6); db -= np.quantile(db, .95)
    f0, v, _ = librosa.pyin(y, fmin=65, fmax=400, sr=s, hop_length=h, frame_length=1024); n = min(len(v), len(db)); v, f0, db = v[:n], f0[:n], db[:n]; k = np.convolve(db, np.hanning(7) / np.hanning(7).sum(), "same"); p, _ = find_peaks(k, height=-22, prominence=2); p = np.array([x for x in p if v[max(0, x - 2):x + 3].any()])
    st = np.array([np.nanmedian(12 * np.log2(f0[max(0, x - 3):x + 4] / 100)) for x in p]); g = np.diff(p) * h / s; g = g[g < .5]; S = np.abs(librosa.stft(y, n_fft=512, hop_length=h)) ** 2; q = librosa.fft_frequencies(sr=s, n_fft=512); t = np.where(v & (db > -15))[0]; t = t[t < S.shape[1]]
    return [z[0], z[2], z[5], z[6], z[7], z[8], np.quantile(k[p], .9) - np.median(k[p]), np.quantile(st, .9) - np.median(st), g.std() / g.mean(), 10 * np.log10(S[(q > 1000) & (q < 5000)][:, t].sum() / S[(q > 60) & (q <= 1000)][:, t].sum())]
if __name__ == "__main__":
    D = "C:/Users/anaim/ai-video-work/voice/ref/"; J = [("REAL " + n, (D + n + ".wav", float(o), 5.)) for n in ("a16", "b16", "outside") if os.path.exists(D + n + ".wav") for o in np.arange(0, min(librosa.get_duration(path=D + n + ".wav") - 5, 60), 5)]
    for a in sys.argv[1:]: n, g = a.split("=", 1); J += [(n, (f, 0, None)) for f in sorted(glob.glob(g))]
    with ProcessPoolExecutor(6) as ex: Z = np.array(list(ex.map(one, [j[1] for j in J])))
    print(f"{'':16}  n" + "".join(f"{n:>11}" for n in NAMES)); N = np.array([j[0] for j in J])
    for n in dict.fromkeys(N): z = Z[N == n]; print(f"{n:16}{len(z):3}" + "".join(f"{x:11.2f}" for x in np.median(z, 0)))
    z = Z[[n.startswith("REAL") for n in N]]; print(f"{'REAL 25 %':16}{len(z):3}" + "".join(f"{x:11.2f}" for x in np.quantile(z, .25, 0))); print(f"{'REAL 75 %':16}{len(z):3}" + "".join(f"{x:11.2f}" for x in np.quantile(z, .75, 0)))
    if len(J) - len(z) < 40: [print(f"  {j[0]} {os.path.basename(j[1][0]):12}" + "".join(f"{x:9.2f}" for x in q)) for j, q in zip(J, Z) if not j[0].startswith("REAL")]

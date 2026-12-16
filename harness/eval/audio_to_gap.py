"""E7 feasibility: can audio alone predict HOW OPEN the mouth is, frame by frame, for a speaker the predictor never saw?
If a tiny linear model on log-mel features gets a decent correlation with the real lip-gap curve on held-out speakers, then the
audio -> mouth-opening step is easy and tiny, and the hard/expensive part of lip-sync is the drawing, not the timing.
Data: real speaker clips (Wikimedia/Wikitongues, CC-licensed) in testset/real/*.mp4 + .wav (16 kHz mono). Run with the syncnet env.
Leave-one-clip-out ridge regression; baselines: loudness envelope only, and predicting the mean.
Usage: python audio_to_gap.py OUT.csv"""
import csv, os, pathlib, sys
import numpy as np, torch, torchaudio
from scipy.io import wavfile
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import closure_metric as cm

R = pathlib.Path(os.environ["USERPROFILE"]) / "ai-video-work" / "testset" / "real"
CLIPS = ["es_andrea", "es_david", "en_sam", "en_william", "en_sandra", "en_james"]
CTX = 4  # frames of context either side (80 ms steps at 25 fps)


def feats(wav):
    sr, x = wavfile.read(wav); x = torch.tensor(x.astype(np.float32) / 32768.0)
    mel = torchaudio.transforms.MelSpectrogram(sr, n_fft=1024, hop_length=640, n_mels=40)(x).clamp_min(1e-8).log().T.numpy()  # [frames, 40]
    mel = (mel - mel.mean(0)) / (mel.std(0) + 1e-6)                                                                           # per-clip normalisation
    pad = np.pad(mel, ((CTX, CTX), (0, 0)), mode="edge")
    return np.concatenate([pad[i:i + len(mel)] for i in range(2 * CTX + 1)], axis=1), mel[:, :]


def smooth(a, k=3): return np.convolve(np.pad(a, (k, k), mode="edge"), np.ones(2 * k + 1) / (2 * k + 1), mode="valid")


data = {}
for c in CLIPS:
    gap, fps = cm.lip_gap(R / f"{c}.mp4")
    X, mel = feats(R / f"{c}.wav"); n = min(len(gap), len(X))
    gap, X, mel = gap[:n], X[:n], mel[:n]
    ok = ~np.isnan(gap)
    y = gap / np.nanpercentile(gap, 90)
    data[c] = (X[ok], y[ok], mel[ok].mean(1))   # features, target, crude loudness (mean log-mel)
    print(c, "frames used", ok.sum(), flush=True)


def ridge(X, y, a):
    mu = X.mean(0); Xc = X - mu
    w = np.linalg.solve(Xc.T @ Xc + a * np.eye(X.shape[1]), Xc.T @ (y - y.mean()))
    return lambda Z: (Z - mu) @ w + y.mean()


rows = []
for alpha in (30.0, 300.0, 3000.0):
    for held in CLIPS:
        Xtr = np.concatenate([data[c][0] for c in CLIPS if c != held]); ytr = np.concatenate([data[c][1] for c in CLIPS if c != held])
        Xte, yte, loud = data[held]
        pred = smooth(ridge(Xtr, ytr, alpha)(Xte))
        r_model = np.corrcoef(pred, yte)[0, 1]
        r_loud = np.corrcoef(loud, yte)[0, 1]
        # closed-lip frames = lowest quartile of the true curve; can the model find them?
        q = yte <= np.percentile(yte, 25); pq = pred <= np.percentile(pred, 25)
        hit = (q & pq).sum() / max(q.sum(), 1)
        rows.append([alpha, held, round(r_model, 3), round(r_loud, 3), round(hit, 3)])
with open(sys.argv[1], "w", newline="") as f:
    w = csv.writer(f); w.writerow(["ridge_alpha", "held_out_clip", "r_model", "r_loudness_only", "closed_frames_found"]); w.writerows(rows)
for alpha in (30.0, 300.0, 3000.0):
    sel = [r for r in rows if r[0] == alpha]
    print(f"alpha={alpha:g}: mean r model {np.mean([r[2] for r in sel]):.3f} | loudness only {np.mean([r[3] for r in sel]):.3f} | "
          f"closed frames found {np.mean([r[4] for r in sel]):.2f} (chance 0.25)")
for r in [r for r in rows if r[0] == 300.0]: print("  ", r[1:])

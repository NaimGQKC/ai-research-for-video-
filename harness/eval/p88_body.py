"""P88 (doc 88): does the head move with the voice?  The owner's real clip, the same clip with shifted sound (control), our finished videos, and the best other stretch for them.  musetalk python, processor, under a minute."""
import json, sys, wave, numpy as np
W = "C:/Users/anaim/ai-video-work/"; z = np.load(W + "seam/dump/me45f.npz"); L = z["real_lm"].astype(float); N = len(L); G = np.hanning(7) / np.hanning(7).sum(); sm = lambda x: np.convolve(np.pad(x, 3, mode="edge"), G, "valid")
w = np.median(np.linalg.norm(L[:, 0] - L[:, 16], axis=1)); H = np.stack([sm(L[:, list(range(27, 31)) + [36, 39, 42, 45], k].mean(1)) for k in (0, 1)], 1) / w * 100   # nose bridge and eye corners: the jaw does not move them
speed = np.r_[0, np.linalg.norm(np.diff(H, axis=0), axis=1)]; nod = np.r_[0, np.abs(np.diff(H[:, 1]))]; brow = sm((L[:, 36:48, 1].mean(1) - L[:, 17:27, 1].mean(1)) / w * 100); M = {"head speed": speed, "nod speed": nod, "brow height": brow}
def loud(f):
    q = wave.open(f); y = np.frombuffer(q.readframes(q.getnframes()), np.int16).astype(float); s = q.getframerate(); h = s // 25; y = y[:len(y) // h * h].reshape(-1, h); d = 20 * np.log10(np.sqrt((y ** 2).mean(1)) + 30); d = np.maximum(d, np.quantile(d, .95) - 30); return sm(d)
def corr(m, a, n=100, lag=5):   # mean over windows of 4 s of the best correlation within 0.2 s
    r = []
    for i in range(lag, min(len(m), len(a)) - n - lag + 1, 50):
        x = a[i:i + n]; r.append(max(np.corrcoef(x, m[i + k:i + k + n])[0, 1] if m[i + k:i + k + n].std() > 0 and x.std() > 0 else 0 for k in range(-lag, lag + 1)))
    return np.array(r)
A = loud(W + "voice/ref/b16.wav"); n = min(len(A), N); print("frames", N, "sound", len(A))
for k, m in M.items():
    real = corr(m[:n], A[:n]).mean(); C = [corr(m[:n], np.roll(A[:n], s)).mean() for s in range(125, n - 125, 25)]; print(f"{k:12} real {real:.3f} | shifted {np.mean(C):.3f} (95 % {np.quantile(C, .95):.3f}, share above real {np.mean(np.array(C) >= real):.2f})")
    for v in ("v15", "v16", "v17", "v18es", "v19es"):
        P = json.load(open(f"{W}social/{v}/plan.json"))["all"]; a = loud(f"{W}social/{v}/all_in.wav")[:P["n"]]; S = [corr(m[s:s + len(a)], a).mean() for s in range(0, N - len(a) + 1, 16)]; print(f"   {v:6} ours {corr(m[P['a']:P['a'] + len(a)], a).mean():.3f} | other stretches: middle {np.median(S):.3f}, best {max(S):.3f}")

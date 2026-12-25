"""Voice trial 7 numbers (doc 58).  voice_score.py DIR BASEARM ARM...   files DIR/ARM_HOOK_SEED.wav; first arm = base.  Words on the graphics card, the rest on the processor."""
import glob, os, re, sys; from concurrent.futures import ProcessPoolExecutor
import librosa, numpy as np
D = "C:/Users/anaim/ai-video-work/voice/"
TXT = dict(surprise="wait what i just saw a flat go for half the asking price and nobody was talking about it here is how that happened", worry="please dont make the mistake i made i signed too fast and it cost me thousands here is what i wish someone had told me", excited="oh my god this is my favorite trick ever it takes 2 minutes it costs nothing and it works every single time let me show you",
    fees="nobody tells you this about buying a home the price you see is not the price you pay so before you sign anything ask 1 question how much are the fees", tip="here is a simple habit that saves me an hour every day i write down 3 things in the morning and i do the hardest 1 first",
    question="have you ever wondered why some videos get 1000000 views and others get 10 it is not luck it is the first 3 seconds", angry="i am so tired of this they charge you for a service you never asked for and then they make it impossible to cancel that is not okay")
SAME = [("a million", "1000000"), ("1 million", "1000000"), ("get ten", "get 10"), ("three", "3"), ("one question", "1 question"), ("hardest one", "hardest 1"), ("it's not", "it is not"), ("it's the", "it is the"), ("i'm so", "i am so"), ("that's not", "that is not"), ("not ok.", "not okay.")]
def norm(t):
    t = t.lower().replace("’", "'")
    for x, y in SAME: t = t.replace(x, y)
    t = t.replace("’", "'").replace("here's", "here is").replace("favourite", "favorite").replace("two minutes", "2 minutes"); return re.sub(r"[^a-z0-9 ]", "", t.replace("'", "").replace("-", " ")).split()
def wrong(a, b):
    d = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        p, d[0] = d[0], i
        for j, y in enumerate(b, 1): p, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, p + (x != y))
    return d[-1]
def pitch(f):
    y, s = librosa.load(f, sr=16000); f0, v, _ = librosa.pyin(y, fmin=65, fmax=350, sr=s, hop_length=320); f0[~v] = np.nan; q = f0[v]; r = librosa.feature.rms(y=y, hop_length=320)[0]; return f, len(y) / s, np.median(q), 12 * np.log2(np.quantile(q, .9) / np.quantile(q, .1)), 12 * np.log2(f0), float((r < .05 * r.max()).mean())
def melody(a, b):
    n = min(len(a), len(b)); best = -1
    for k in range(-10, 11):
        x, y = (a[k:n], b[:n - k]) if k >= 0 else (a[:n + k], b[-k:n]); m = ~np.isnan(x) & ~np.isnan(y)
        if m.sum() > 40: best = max(best, np.corrcoef(x[m], y[m])[0, 1])
    return best
def words(F):
    import torch; from transformers import WhisperProcessor, WhisperForConditionalGeneration
    m = glob.glob("C:/Users/anaim/.cache/huggingface/hub/models--openai--whisper-small/snapshots/*")[0]; P = WhisperProcessor.from_pretrained(m); M = WhisperForConditionalGeneration.from_pretrained(m, torch_dtype=torch.float16).eval().cuda(); O = {}
    for i in range(0, len(F), 12):
        q = P([librosa.load(f, sr=16000)[0] for f in F[i:i + 12]], sampling_rate=16000, return_tensors="pt").input_features.cuda().half()
        with torch.no_grad(): o = M.generate(q, task="transcribe", language="en")
        O.update(zip(F[i:i + 12], P.batch_decode(o, skip_special_tokens=True)))
    return O
if __name__ == "__main__":
    sys.path.insert(0, "C:/Users/anaim/ai-research-for-video-/harness/eval"); import torch, voice_like as L
    O, *A = sys.argv[1:]; F = {a: sorted(glob.glob(f"{D}{O}/{a}_[a-z]*_[0-9]*.wav")) for a in A}; X = [f for a in A for f in F[a]]; key = lambda f: os.path.basename(f)[:-4].split("_", 1)[1]
    with ProcessPoolExecutor(6) as ex: Z = ex.map(pitch, X); W = words(X); Z = {f: r for f, *r in Z}
    torch.set_num_threads(6); y = L.wav(D + "ref/full24.wav"); n = 8 * 24000; m = np.mean([L.embed(y[i:i + n]) for i in range(0, len(y) - n + 1, n)], 0); m /= np.linalg.norm(m); EM = {f: L.embed(L.wav(f)) for f in X}; S = {f: float(e @ m) for f, e in EM.items()}; mo = L.embed(L.wav(D + "ref/outside.wav")); SO = {f: float(e @ mo) for f, e in EM.items()}
    import csv; CAM = {r["file"]: (float(r["cam"]), float(r["cam_out"])) for r in csv.DictReader(open(f"{D}{O}/cam.csv"))}   # voice_cam.py --dir first
    E = {f: wrong(TXT[key(f).split("_")[0]].split(), norm(W[f])) for f in X}; rng = np.random.default_rng(7); B = {key(f): S[f] for f in F[A[0]]}; Bp = {key(f): Z[f][3] for f in F[A[0]]}; rows = ["file,like,cam,wrong_words,seconds,pitch,movement,quiet,melody"]
    for a in A:
        s = np.array([S[f] for f in F[a]]); z = np.array([[Z[f][0], Z[f][1], Z[f][2], Z[f][4]] for f in F[a]]); d = np.array([S[f] - B[key(f)] for f in F[a] if key(f) in B]); c = np.percentile(rng.choice(d, (4000, len(d))).mean(1), [2.5, 97.5]) if len(d) else (0, 0); mel = [melody(Z[f][3], Bp[key(f)]) if key(f) in Bp else np.nan for f in F[a]]
        print(f"{a:3} {len(s)} takes | like {s.mean():.3f} (lowest {s.min():.3f}) minus {A[0]} {d.mean():+.3f} [{c[0]:+.3f},{c[1]:+.3f}] | words right {sum(E[f] == 0 for f in F[a])} | pitch {np.median(z[:, 1]):.0f} ({z[:, 1].min():.0f}-{z[:, 1].max():.0f}) Hz, movement {z[:, 2].mean():.1f} st | {z[:, 0].mean():.1f} s, quiet {z[:, 3].mean():.2f} | melody like {A[0]} {np.nanmean(mel):.2f}")
        for nm, q in (("  second judge", {f: CAM[os.path.basename(f)][0] for f in X}), ("  second, outside part", {f: CAM[os.path.basename(f)][1] for f in X}), ("  first, outside part", SO)):
            v = np.array([q[f] for f in F[a]]); b0 = {key(f): q[f] for f in F[A[0]]}; d = np.array([q[f] - b0[key(f)] for f in F[a] if key(f) in b0]); c = np.percentile(rng.choice(d, (4000, len(d))).mean(1), [2.5, 97.5]); print(f"{nm} {v.mean():.3f} (lowest {v.min():.3f}, under 0.60: {(v < .6).sum()}) minus {A[0]} {d.mean():+.3f} [{c[0]:+.3f},{c[1]:+.3f}] | " + " ".join(f"{h} {np.mean([q[f] for f in F[a] if '_' + h in f]):.3f}" for h in TXT if any("_" + h + "_" in f for f in F[a])))
        rows += [f"{os.path.basename(f)},{S[f]:.4f},{CAM[os.path.basename(f)][0]:.4f},{E[f]},{Z[f][0]:.2f},{Z[f][1]:.0f},{Z[f][2]:.1f},{Z[f][4]:.2f},{q:.2f}" for f, q in zip(F[a], mel)]
    H = [h for h in TXT if any("_" + h + "_" in f for f in X)]   # scripts drawn first, then takes; second judge
    for a in A[1:]:
        G = [np.array([CAM[os.path.basename(f)][0] - CAM[A[0] + os.path.basename(f)[len(a):]][0] for f in F[a] if "_" + h + "_" in f]) for h in H]; b = [np.mean([rng.choice(G[j], len(G[j])).mean() for j in rng.integers(0, len(G), len(G))]) for _ in range(4000)]
        print(f"over scripts: {a} minus {A[0]} {np.mean([g.mean() for g in G]):+.3f} [{np.percentile(b, 2.5):+.3f},{np.percentile(b, 97.5):+.3f}] | " + " ".join(f"{h} {g.mean():+.3f}" for h, g in zip(H, G)))
    for f in X:
        if E[f]: print("words?", os.path.basename(f), E[f], W[f].strip()[:170])
    open(f"{D}{O}/score_{'_'.join(A)}.csv", "w").write("\n".join(rows) + "\n")

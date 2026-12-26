"""Pauses and speed of the copy against the real recordings, at the same noise floor (doc 58).  voice_pauses.py [DIR/ARM ...]   noise at -23 dB is mixed into the takes, because the real recordings have that floor"""
import glob, re, sys, wave, numpy as np
D = "C:/Users/anaim/ai-video-work/voice/"; g = np.random.default_rng(0)
def rd(f): w = wave.open(f); y = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768; return y, w.getframerate()
def lev(y, s): n = int(.02 * s); k = len(y) // n; r = np.sqrt((y[:k * n].reshape(k, n) ** 2).mean(1)); return r / np.quantile(r, .95)
def run(f, floor=None, th=-16, mn=.2):
    y, s = rd(f); r = lev(y, s)
    if floor: r = np.sqrt(r ** 2 + (10 ** (floor / 20) * np.exp(g.normal(0, .15, len(r)))) ** 2)
    db = 20 * np.log10(np.convolve(r, np.ones(3) / 3, "same") + 1e-6); i = np.where(db > th)[0]; q = db[i[0]:i[-1] + 1] <= th; e = np.diff(np.r_[0, q.astype(int), 0]); L = (np.where(e == -1)[0] - np.where(e == 1)[0]) * .02; L = L[L >= mn]; T = len(q) * .02; return T, L
def row(n, Z, W=None):
    T = sum(z[0] for z in Z); L = np.concatenate([z[1] for z in Z]); s = f"{n:22} pause share {100 * L.sum() / T:4.0f} %   pauses per 10 s {10 * len(L) / T:4.1f}   length {L.mean() if len(L) else 0:.2f} s"
    print(s + (f"   words/s {W / T:.2f}, while talking {W / (T - L.sum()):.2f}" if W else ""), flush=True)
nw = lambda t: len(t.split())
for f in ("a16", "b16"): row("real " + f, [run(D + f"ref/{f}.wav")])
for f in ("me_ref", "me_lively", "me_both"): row("real " + f, [run(D + f"ref/{f}.wav")], nw(open(D + f"ref/{f}.txt", encoding="utf-8").read()))
T = dict(re.findall(r'T\[(\w+)\]="(.*?)"', open("harness/overnight/voice_new_texts.sh", encoding="utf-8").read())); H = dict(re.findall(r'\[?(surprise|worry|excited)\]?="(.*?)"', open("harness/overnight/voice_new.sh", encoding="utf-8").read())); T = {**H, **T}
for a in sys.argv[1:]:
    F = [f for f in sorted(glob.glob(D + a + "_[a-z]*_[0-9]*.wav"))]; k = lambda f: re.split(r"[\\/]", f)[-1].split("_")[-2]; Z = [run(f, -23) for f in F]; row(a, Z, sum(nw(T[k(f)]) for f in F) if all(k(f) in T for f in F) else None)

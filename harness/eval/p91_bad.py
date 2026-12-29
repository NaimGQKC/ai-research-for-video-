"""Trial 42 (doc 91): how bad may a voice sample be?   p91_bad.py make (latentsync16 python) | table      takes: t42/WAY_LINE_SEED.wav"""
import json, os, subprocess, sys, time, wave
R = "C:/Users/anaim/ai-research-for-video-/harness/"; sys.path[:0] = [R + "eval", R + "product", R + "product/social"]; W = "C:/Users/anaim/ai-video-work/"; D = W + "voice/"; T = W + "t42/"
import numpy as np
S = ["There's a house in New York that's legally haunted.", "Two economists checked about a hundred thousand sales near Chicago.", "If your listing is shouting, you already know what to fix.", "The buyer found out a week later, and he was not happy about it.", "Most people never look at the light in the kitchen.", "He paid the deposit, and then he heard about the ghosts.", "The first judge said no, but the second one changed everything.", "So read your own listing out loud before you post it.", "This is the one thing nobody tells you about selling a home.", "It took five days to sell, without a single repair."]
WAYS = ["clean", "n15", "n5", "echo", "phone", "n5fix", "echofix"]; KS = (1, 2, 3)
def rd(f): w = wave.open(f); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768; return x
def wr(f, x): w = wave.open(f, "wb"); w.setparams((1, 2, 24000, 0, "NONE", "")); w.writeframes((x.clip(-1, 1) * 32767).astype(np.int16).tobytes()); w.close()
def samples():
    ff = lambda i, o, *a: subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", i, *a, o], check=True, stdin=subprocess.DEVNULL); r = np.random.default_rng(0); x = rd(D + "ref/me_lively.wav"); t = open(D + "ref/me_lively.txt", encoding="utf-8").read(); P = lambda y: np.sqrt((y ** 2).mean())
    F = np.fft.rfft(r.normal(size=len(x))); q = np.fft.rfftfreq(len(x), 1 / 24000); n = np.fft.irfft(F * (q > 60) / np.maximum(q, 300) ** .8, len(x)); e = np.interp(np.arange(len(x)), np.arange(0, len(x), 4800), r.uniform(.6, 1.4, len(range(0, len(x), 4800)))); n = n * e; n /= P(n); O = {"clean": x, "n15": x + n * P(x) * 10 ** (-15 / 20), "n5": x + n * P(x) * 10 ** (-5 / 20)}
    k = int(.7 * 24000); h = r.normal(size=k) * 10 ** (-3 * np.arange(k) / k); h = h / np.sqrt((h ** 2).sum()) * .8; h[0] = 1; y = np.fft.irfft(np.fft.rfft(x, len(x) + k) * np.fft.rfft(h, len(x) + k), len(x) + k)[:len(x)]; O["echo"] = y / np.abs(y).max() * np.abs(x).max()
    for a, y in O.items(): wr(D + f"ref/t42_{a}.wav", y / max(1, np.abs(y).max() / .98))
    ff(D + "ref/t42_clean.wav", T + "p.mp3", "-af", "lowpass=f=3400", "-b:a", "24k"); ff(T + "p.mp3", D + "ref/t42_phone.wav", "-ar", "24000", "-ac", "1")
    for a in ("n5", "echo"): ff(D + f"ref/t42_{a}.wav", D + f"ref/t42_{a}fix.wav", "-af", "afftdn=nr=20:nf=-30:tn=1", "-ar", "24000")
    for a in WAYS: open(D + f"ref/t42_{a}.txt", "w", encoding="utf-8").write(t)
if __name__ == "__main__":
    if sys.argv[1] == "make":
        os.environ["CHECK_DEV"] = "cuda"; import voice_lines as V, voice_take as K; t0 = time.time(); samples(); J = {}
        for a in WAYS:
            with V.Server("en", "t42_" + a) as s: [s(x, f"{T}{a}_{i}_{k}.wav", k) for i, x in enumerate(S) for k in KS]
            print(a, f"{time.time() - t0:.0f} s", flush=True)
        C = K.Check("en")
        for a in WAYS:
            for i, x in enumerate(S):
                for k in KS: f = f"{T}{a}_{i}_{k}.wav"; ok, like, h = C(f, x); y = K.C.wav(f); r = np.sqrt((y[:len(y) // 320 * 320].reshape(-1, 320) ** 2).mean(1) + 1e-12); J[f"{a}_{i}_{k}"] = [bool(ok), like, float(20 * np.log10(np.quantile(r, .05) / np.quantile(r, .95))), h]
        json.dump(J, open(T + "check.json", "w"))
    J = json.load(open(T + "check.json")); rng = np.random.default_rng(0); B = rng.integers(0, len(S), (4000, len(S))); per = lambda a, j: np.array([np.mean([J[f"{a}_{i}_{k}"][j] for k in KS]) for i in range(len(S))]); print("way       words   likeness (lowest)   minus clean, 95 %          quiet parts")
    for a in WAYS: d = per(a, 1) - per("clean", 1); q = np.quantile(d[B].mean(1), [.025, .975]); print(f"{a:8} {int(per(a, 0).sum() * 3 + .5):3}/30   {per(a, 1).mean():.3f} ({min(J[f'{a}_{i}_{k}'][1] for i in range(len(S)) for k in KS):.2f})     {d.mean():+.3f} ({q[0]:+.3f} to {q[1]:+.3f})   {per(a, 2).mean():.0f} dB")

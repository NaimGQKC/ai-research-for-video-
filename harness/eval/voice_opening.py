"""Trial 34 (doc 85): an opening line with some push.   voice_opening.py make | check K/N [w] | lift | melody | table      takes: voice/t34/ARM_LINE_SEED.wav
make, check: latentsync16 python; lift, melody, table: musetalk python"""
import glob, json, os, sys, time, wave
R = "C:/Users/anaim/ai-research-for-video-/harness/"; sys.path[:0] = [R + "eval", R + "product", R + "product/social"]; W = "C:/Users/anaim/ai-video-work/"; D = W + "voice/"; T = D + "t34/"; os.makedirs(T, exist_ok=True)
import numpy as np
RUN = "Wait, this is actually crazy. "
KEY = {"v3a": "hate", "v4a": "destroy", "v5a": "tiny", "v6a": "AI?", "v6a3": "fake.", "v7a": "Stop", "v7a3": "nobody", "v8a": "differently.", "v8a2": "one", "v9a": "Lightning", "v9a3": "tiny", "v10a": "faking", "v10a3": "nobody", "v11a": "fell", "v12a": "whole", "v15a": "haunted."}
LINES = {k: next(s["say"] for s in json.load(open(f"{W}social/{k.split('a')[0]}/story.json", encoding="utf-8"))["scenes"] if s["id"] == "a" + k.split("a")[1]) for k in KEY}
def rd(f): w = wave.open(f); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float); return x, w.getframerate()
def wr(f, x, sr): w = wave.open(f, "wb"); w.setparams((1, 2, sr, 0, "NONE", "")); w.writeframes(x.clip(-32767, 32767).round().astype(np.int16).tobytes()); w.close()
if __name__ == "__main__":
    c = sys.argv[1]
    if c == "make":
        import voice_lines as V; t0 = time.time(); n = 0
        with V.Server("en", "me_lively") as s:
            for k in (1, 2, 3, 4):
                for l, x in LINES.items():
                    for a in "np":
                        o = f"{T}{a}_{l}_{k}{'.full' if a == 'p' else ''}.wav"
                        if not os.path.exists(o): s((RUN if a == "p" else "") + x, o + ".part", k); os.replace(o + ".part", o); n += 1
        open(T + "made", "w").write("ok"); print(n, f"takes in {time.time() - t0:.0f} s")
    elif c == "check":   # p takes are cut first, at the quietest spot between the run-up and the line
        import torch; torch.set_num_threads(5); import voice_take as V, word_times as X; K = V.Check(); i, N = map(int, sys.argv[2].split("/")); J = {}
        for a in sys.argv[3] if len(sys.argv) > 3 else "np":
            for q, (l, x) in enumerate(LINES.items()):
                if q % N != i: continue
                for k in (1, 2, 3, 4):
                    f = f"{T}{a}_{l}_{k}.wav"; g = f"{T}p_{l}_{k}.full.wav"
                    if a == "p" and not os.path.exists(f):
                        z = X.times(K.P, K.M, g, RUN + x); m = len(RUN.split()); y, sr = rd(g); b, e = max(0, int((z[m - 1][2] - .06) * sr)), int((z[m][1] + .04) * sr); h = sr // 100; r = [np.sqrt((y[j:j + 2 * h] ** 2).mean()) for j in range(b, max(b + 1, e - h), h)]; y = y[b + int(np.argmin(r)) * h:]; u = sr // 100; y[:u] *= np.linspace(0, 1, u); wr(f, y, sr)
                    if os.path.exists(f): ok, like, h = K(f, x); J[f"{a}_{l}_{k}"] = [ok, like, h, X.times(K.P, K.M, f, x) if a == "n" else None]
        json.dump(J, open(f"{T}check_{sys.argv[2].replace('/', '_')}{'w' if os.path.exists(T + 'lifted') else ''}.json", "w")); print(len(J), "checked")
    elif c == "lift":
        sys.path.insert(0, D + "py"); import parselmouth; from parselmouth.praat import call; C = {k: v for f in glob.glob(T + "check_*.json") for k, v in json.load(open(f)).items()}
        for l, x in LINES.items():
            for k in (1, 2, 3, 4):
                w = C[f"n_{l}_{k}"][3]; a, b = next((p, q) for t, p, q in w if t == KEY[l]); y, sr = rd(f"{T}n_{l}_{k}.wav"); s = parselmouth.Sound(y / 32768, sr); m = call(s, "To Manipulation", .01, 65, 300); p = call(m, "Extract pitch tier"); mid, half = (a + b) / 2, (b - a) / 2 + .06
                call(p, "Formula", f"self * 2 ^ (3 / 12 * (if abs(x - {mid}) < {half} then 0.5 + 0.5 * cos(pi * (x - {mid}) / {half}) else 0 fi))"); call([p, m], "Replace pitch tier"); d = call("Create DurationTier", "d", 0, s.xmax); [call(d, "Add point", t, v) for t, v in ((max(0, a - .03), 1), (a, 1.12), (b, 1.12), (b + .03, 1))]; call([d, m], "Replace duration tier")
                z = call(m, "Get resynthesis (overlap-add)").values[0] * 32768; t = np.arange(len(z)) / sr; e = b + .12 * (b - a); g = np.interp(t, [a - .06, a, e, e + .06], [0, 3, 3, 0]); wr(f"{T}w_{l}_{k}.wav", z * 10 ** (g / 20), sr)
        open(T + "lifted", "w").write("ok")
    elif c == "melody":
        import voice_gap as G; from concurrent.futures import ProcessPoolExecutor
        F = [f for f in sorted(glob.glob(T + "[npw]_*.wav")) if ".full" not in f]; J = [(f, 0, None) for f in F] + [(D + f"ref/{n}.wav", float(o), 5.) for n, e in (("a16", 9), ("b16", 9), ("outside", 2)) for o in range(0, 5 * e, 5)]
        with ProcessPoolExecutor(8) as ex: Z = [[float(q) for q in z] for z in ex.map(G.one, J, chunksize=2)]
        json.dump(dict(takes={os.path.basename(f)[:-4]: z for f, z in zip(F, Z)}, real=Z[len(F):]), open(T + "melody.json", "w")); print(len(F), "measured")
    elif c == "table":
        M = json.load(open(T + "melody.json")); C = {k: v for f in glob.glob(T + "check_*.json") for k, v in json.load(open(f)).items()}; r = np.array(M["real"])[:, [3, 6, 7]]; L = {k: float(((np.array(z)[[3, 6, 7]] - r.mean(0)) / r.std(0)).mean()) for k, z in M["takes"].items()}; B = np.random.default_rng(0).integers(0, 16, (4000, 16)); al = lambda a, f: np.array([[f(f"{a}_{l}_{k}") for k in (1, 2, 3, 4)] for l in LINES], float)
        print("arm words  like  (min)  L      L minus n (95 %)         Hz  span  stress dB  st  syll/s"); json.dump(L, open(T + "L.json", "w"))
        for a in "npw":
            if f"{a}_v3a_1" not in L or f"{a}_v3a_1" not in C: continue
            q = (al(a, L.get) - al("n", L.get)).mean(1); b = q[B].mean(1); g = [np.median(al(a, lambda k: M["takes"][k][i])) for i in (2, 3, 6, 7, 0)]; e = al(a, lambda k: C[k][1]); print(f"{a}   {int(al(a, lambda k: C[k][0]).sum()):3}   {e.mean():.3f} ({e.min():.2f}) {al(a, L.get).mean():+.2f}  {q.mean():+.2f} ({np.quantile(b, .025):+.2f} to {np.quantile(b, .975):+.2f})  " + "  ".join(f"{x:.2f}" for x in g))

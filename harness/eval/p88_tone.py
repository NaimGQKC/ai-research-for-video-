"""Trial 39 (doc 88): does the voice go up where the text asks and down where it states?  latentsync16 python.   p88_tone.py make   then with the musetalk python: p88_tone.py table"""
import json, os, re, sys, time; R = "C:/Users/anaim/ai-research-for-video-/harness/"; sys.path[:0] = [R + "eval", R + "product", R + "product/social"]; os.environ.setdefault("CHECK_DEV", "cuda")
import numpy as np; O = "C:/Users/anaim/ai-video-work/t39/"
T = {"en": ["But charming? Fantastic? Lower prices.", "The first judge? He said no.", "Want to know the trick? It's the light.", "Really? Nobody told the buyer.", "Granite is a fact. Charming is an opinion.", "Is it legal? In New York, yes.", "You think the price is fixed? It isn't.", "A new kitchen? Not worth it."],
     "es": ["¿Y el comprador? Nadie le dijo nada.", "¿Encantador? Eso no significa nada.", "¿Quieres saber el truco? Es la luz.", "¿En serio? Perdió el juicio.", "¿Es legal? En Nueva York, sí.", "¿Una cocina nueva? No merece la pena."]}
SAMPLE = {"en": "me_lively", "es": "me_es_real"}
def ends(say, W):   # (what the end must do, start, end) of every phrase that ends with . ? or !
    out, a = [], 0
    for i, w in enumerate(say.split()):
        if w[-1] in ".?!": out.append((w[-1] == "?", W[a][1], W[i][2])); a = i + 1
    return out
def move(f0, v, a, b, h=.01):   # semitones: last 100 ms with a voice against the 250 ms before
    i = np.arange(int(a / h), min(int(b / h) + 4, len(v))); i = i[v[i]]
    if len(i) < 12: return np.nan
    p = 12 * np.log2(f0[i]); return float(np.median(p[-10:]) - np.median(p[-35:-10]))
def tone(j): import librosa; f, E = j; y, sr = librosa.load(f, sr=16000); f0, v, _ = librosa.pyin(y, fmin=65, fmax=400, sr=sr, hop_length=160, frame_length=1024); return [(q, move(f0, v, a, b)) for q, a, b in E]
if __name__ == "__main__":
    if sys.argv[1] == "make":
        import voice_lines as L, voice_take as V, word_times as X; D = {}
        for l in T:
            with L.Server(l, SAMPLE[l]) as srv:
                K = V.Check(l, L.D + f"ref/{SAMPLE[l]}.wav" if l == "es" else None)
                for i, s in enumerate(T[l]):
                    for k in range(1, 5):
                        f = f"{O}{l}{i}_{k}.wav"; os.path.exists(f) or srv(s, f, k); ok, like, h = K(f, s); D[f"{l}{i}_{k}"] = [bool(ok), like, ends(s, X.times(K.P, K.M, f, s, l)), h]
        json.dump(D, open(O + "ends.json", "w")); sys.exit()
    from concurrent.futures import ProcessPoolExecutor; D = json.load(open(O + "ends.json")); ex = ProcessPoolExecutor(6); D = {k: [d[0], d[1], m, d[3]] for (k, d), m in zip(D.items(), ex.map(tone, [(f"{O}{k}.wav", d[2]) for k, d in D.items()]))}; good = lambda q, m: (m > 1) if q else (m < 1)
    for l in T:
        X_ = [(k, d) for k, d in D.items() if k.startswith(l) and d[0]]; Q = [m for _, d in X_ for q, m in d[2] if q]; S = [m for _, d in X_ for q, m in d[2] if not q]; al = lambda k: [d for n, d in X_ if n.startswith(f"{l}{k}_")]
        print(l, "takes with right words", len(X_), "| questions going up", f"{np.mean([m > 1 for m in Q]):.2f} of {len(Q)}, middle {np.nanmedian(Q):+.1f}", "| statements not going up", f"{np.mean([m < 1 for m in S]):.2f} of {len(S)}, middle {np.nanmedian(S):+.1f}", "| texts with a take where all is right", sum(any(all(good(*x) for x in d[2]) for d in al(k)) for k in range(len(T[l]))), "of", len(T[l]))
        for k, s in enumerate(T[l]): print("  ", s, "|", "  ".join(" ".join(f"{'?' if q else '.'}{m:+.1f}" for q, m in d[2]) for d in al(k)))

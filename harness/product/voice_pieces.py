"""Training a person's voice, step 1 (doc 90): cuts their recordings into pieces of 3 to 11 s at pauses, with the words.  latentsync16 python.   voice_pieces.py OUT_DIR LANG=WAV ...
The last piece of at least 6 s of every recording is held out (hold: true) and never trained on."""
import json, os, sys, wave; R = "C:/Users/anaim/ai-research-for-video-/harness/"; sys.path[:0] = [R + "eval", R + "product", R + "product/social"]; os.environ.setdefault("CHECK_DEV", "cuda")
import numpy as np, voice_take as V, word_times as X, voice_cam as C
def wr(f, y, sr): w = wave.open(f, "wb"); w.setparams((1, 2, sr, 0, "NONE", "")); w.writeframes(y.astype(np.int16).tobytes()); w.close()
O = sys.argv[1]; os.makedirs(O, exist_ok=True); J, K = [], {}
for q, a in enumerate(sys.argv[2:]):
    l, f = a.split("=", 1); K.setdefault(l, V.Check(l)); w = wave.open(f); sr = w.getframerate(); assert sr == 24000 and w.getnchannels() == 1; y = np.frombuffer(w.readframes(w.getnframes()), np.int16); w.close(); h = 240; e = np.convolve([(y[i:i + 480].astype(float) ** 2).mean() for i in range(0, len(y) - 480, h)], np.ones(9) / 9, "same"); A = 0; W = []; t = O + "/tmp.wav"
    while A < len(y):   # Whisper hears at most 30 s: parts of 18 to 25 s, cut at the quietest spot
        B = len(y) if len(y) - A <= 25 * sr else (lambda i: (i + int(np.argmin(e[i:i + 700]))) * h + h)((A + 18 * sr) // h)
        wr(t, y[A:B], sr); s = K[l](t, "x")[2]; W += [(x, u + A / sr, v + A / sr) for x, u, v in X.times(K[l].P, K[l].M, t, s, l)]; A = B
    P, i = [], 0
    while i < len(W):
        c = [j for j in range(i, len(W)) if 3 <= W[j][2] - W[i][1] <= 11] or [len(W) - 1]
        j = max(c, key=lambda j: (min(W[j + 1][1] - W[j][2], .5) if j + 1 < len(W) else .5) + (.25 if W[j][0][-1] in ".?!" else 0) + .01 * (j - i)); u = max(0, int((W[i][1] - .08) * sr)); v = min(len(y), int(((W[j][2] + min(.25, max(.04, (W[j + 1][1] - W[j][2]) / 2))) if j + 1 < len(W) else W[j][2] + .3) * sr)); P.append([" ".join(x[0] for x in W[i:j + 1]), u, v]); i = j + 1
    hold = max((k for k, p in enumerate(P) if p[2] - p[1] >= 6 * sr), default=None) if len(y) > 30 * sr else None
    for k, (s, u, v) in enumerate(P): g = f"{O}/p{q}_{k}.wav"; wr(g, y[u:v], sr); ok, like, hd = K[l](g, s); J.append(dict(wav=g, text=s, lang=l, seconds=round((v - u) / sr, 2), ok=bool(ok), hold=k == hold)); print(q, k, l, J[-1]["seconds"], "words as heard again" if ok else "heard differently alone", "HELD OUT" if k == hold else "", flush=True)
json.dump(J, open(O + "/pieces.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1); print(sum(p["seconds"] for p in J if not p["hold"]), "s to train on")

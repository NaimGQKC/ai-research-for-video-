"""Trial 47 (doc 98): the take of the line before as a running start.   make (latentsync16 python) | table (musetalk python)      takes: t47/WAY_STORY_LINE_SEED.wav"""
import json, os, sys, time
R = "C:/Users/anaim/ai-research-for-video-/harness/"; sys.path[:0] = [R + "eval", R + "product", R + "product/social"]; W = "C:/Users/anaim/ai-video-work/"; D = W + "voice/"; T = W + "t47/"; KS = (1, 2, 3); os.makedirs(T, exist_ok=True)
import numpy as np
def said(f):
    d = json.load(open(f, encoding="utf-8")); d = d.get("draft", d)
    if "scenes" in d: h = d.get("hooks") or ["a"]; return [s["say"] for s in d["scenes"] if s.get("say") and (s["id"] == h[0] or s["id"] not in h)]
    return [d["hooks"][0]["say"]] + [b["say"] for b in d["body"]]
ST = {"v12": W + "social/v12/story.json", "v15": W + "social/v15/story.json", "v16": W + "social/v16/story.json", "mall": W + "videos/the-house-in-the-mall-4ed41/before/1/story.json", "baker": R + "product/examples/baker.json", "coach": R + "product/examples/coach.json"}
if __name__ == "__main__" and sys.argv[1] == "make":
    os.environ["CHECK_DEV"] = "cuda"; import voice_lines as V, voice_take as K, librosa, soundfile as sf; C = K.Check("en"); J = json.load(open(T + "takes.json", encoding="utf-8")) if os.path.exists(T + "takes.json") else {}; t0 = time.time(); X = {k: said(f) for k, f in ST.items()}; json.dump(X, open(T + "lines.json", "w", encoding="utf-8"), ensure_ascii=False)
    base, sr = sf.read(D + "ref/me_lively.wav", dtype="float32"); base = base if base.ndim == 1 else base.mean(1); text = open(D + "ref/me_lively.txt", encoding="utf-8").read().strip()
    with V.Server("en", "me_lively", D + "models/qwen3-tts-q6k.gguf") as s:
        me = (s.ref, s.text)
        for st, L in X.items():
            for way in ("now", "ctx"):
                last = None
                for i, x in enumerate(L):
                    w = "now" if i == 0 else way; s.ref, s.text = me
                    if way == "ctx" and i:
                        y, r = sf.read(last[0], dtype="float32"); y = y if y.ndim == 1 else y.mean(1); y = librosa.resample(y, orig_sr=r, target_sr=sr) if r != sr else y; y = y * (np.sqrt((base ** 2).mean()) / max(1e-6, np.sqrt((y ** 2).mean()))); p = f"{T}ref_{st}_{i}.wav"; sf.write(p, np.concatenate([base, np.zeros(sr // 4, np.float32), y]), sr); s.ref, s.text = f"../../t47/ref_{st}_{i}", text + " " + L[i - 1]
                    for k in KS:
                        q = f"{w}_{st}_{i}_{k}"; f = T + q + ".wav"
                        if q not in J: s(x, f, k); ok, like, h = C(f, x); J[q] = dict(ok=ok, like=like, heard=h)
                    last = max(((J[f"{w}_{st}_{i}_{k}"]["ok"], J[f"{w}_{st}_{i}_{k}"]["like"], f"{T}{w}_{st}_{i}_{k}.wav") for k in KS))[2:]
                json.dump(J, open(T + "takes.json", "w", encoding="utf-8"), ensure_ascii=False)
            print(st, f"{time.time() - t0:.0f} s", flush=True)
elif __name__ == "__main__" and sys.argv[1] == "one":   # trial 48: the whole story at once, cut afterwards
    os.environ["CHECK_DEV"] = "cuda"; import voice_lines as V, voice_take as K, word_times as WT, soundfile as sf; C = K.Check("en"); J = json.load(open(T + "takes.json", encoding="utf-8")); X = json.load(open(T + "lines.json", encoding="utf-8")); t0 = time.time()
    with V.Server("en", "me_lively", D + "models/qwen3-tts-q6k.gguf") as s: [s(" ".join(L), f"{T}full_{st}_{k}.wav", k) for st, L in X.items() for k in KS]
    print(f"18 stories spoken in {time.time() - t0:.0f} s", flush=True)
    for st, L in X.items():
        for k in KS:
            f = f"{T}full_{st}_{k}.wav"; w = WT.times(C.P, C.M, f, " ".join(L)); y, sr = sf.read(f, dtype="float32"); n = np.cumsum([len(x.split()) for x in L]); cut = [0]
            for e in n[:-1]:   # the quietest 40 ms between the last word of a line and the first of the next
                a, b = int((w[e - 1][2] - .05) * sr), int((w[e][1] + .05) * sr); h = sr // 50; q = [float((y[j:j + 2 * h] ** 2).mean()) for j in range(a, max(a + 1, b - 2 * h), h)]; cut.append(a + int(np.argmin(q)) * h + h)
            for i, (a, b) in enumerate(zip(cut, cut[1:] + [len(y)])): o = f"one_{st}_{i}_{k}"; sf.write(T + o + ".wav", y[a:b], sr, subtype="PCM_16"); ok, like, h = C(T + o + ".wav", L[i]); J[o] = dict(ok=ok, like=like, heard=h)
            print(st, k, f"{len(y) / sr:.1f} s long, right {sum(J[f'one_{st}_{i}_{k}']['ok'] for i in range(len(L)))} of {len(L)}", flush=True)
    json.dump(J, open(T + "takes.json", "w", encoding="utf-8"), ensure_ascii=False); print(f"done {time.time() - t0:.0f} s")
elif __name__ == "__main__":
    import voice_prosody as G; from concurrent.futures import ProcessPoolExecutor
    J = json.load(open(T + "takes.json", encoding="utf-8")); X = json.load(open(T + "lines.json", encoding="utf-8")); Q = list(J)
    with ProcessPoolExecutor(7) as ex: Z = dict(zip(Q, ex.map(G.one, [(f"{T}{q}.wav", 0, None) for q in Q])))
    I = [(st, i) for st, L in X.items() for i in range(1, len(L))]; rng = np.random.default_rng(0); B = rng.integers(0, len(I), (4000, len(I))); m = {}
    pick = lambda w, st, i: max((J[q]["ok"], J[q]["like"], q) for q in (f"{w if i or w == 'one' else 'now'}_{st}_{i}_{k}" for k in KS))[2]
    for w in ("now", "ctx", "one"):
        per = lambda g: np.array([np.mean([g(f"{w}_{st}_{i}_{k}") for k in KS]) for st, i in I]); m[w] = (per(lambda q: J[q]["like"]), per(lambda q: Z[q][6])); n = sum(J[f"{w}_{st}_{i}_{k}"]["ok"] for st, i in I for k in KS)
        d = lambda j: "{:+.3f} ({:+.3f} to {:+.3f})".format((m[w][j] - m["now"][j]).mean(), *np.quantile((m[w][j] - m["now"][j])[B].mean(1), [.025, .975])); end = np.mean([m[w][0][I.index((st, len(L) - 1))] - m[w][0][I.index((st, 1))] for st, L in X.items()]); jump = np.mean([abs(np.log2(Z[pick(w, st, i)][5] / Z[pick(w, st, i - 1)][5])) * 12 for st, i in I])
        print(f"{w}: right {n}/{3 * len(I)}, likeness {m[w][0].mean():.3f} {d(0)}, melody {m[w][1].mean():.2f} {d(1)}, last line minus second {end:+.3f}, pitch jump between lines {jump:.2f} half tones, pitch {np.median([Z[f'{w}_{st}_{i}_{k}'][5] for st, i in I for k in KS]):.0f} Hz")
    for st, L in X.items(): print(st, [(round(J[pick('now', st, i)]['like'], 2), round(J[pick('ctx', st, i)]['like'], 2), round(J[pick('one', st, i)]['like'], 2)) for i in range(1, len(L))])

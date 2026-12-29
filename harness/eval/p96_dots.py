"""Trial 45 (doc 96): dots.tts as a second reader, on the sentences, samples and random starts of trial 43.   latentsync16 python:  p96_dots.py cut   |   p96_dots.py make      then: ROUND=2 p90_tune.py table base dots  (musetalk python)
The takes are made, checked and stored by p90_tune.py; only the voice program behind it is exchanged."""
import os, runpy, sys, json, wave
R = "C:/Users/anaim/ai-research-for-video-/harness/"; sys.path[:0] = [R + "eval", R + "product", R + "product/social"]; D = "C:/Users/anaim/ai-video-work/voice/"; M = D + "models/dots-tts-soar-q8_0.gguf"
REF = {"me_lively": "me_lively10", "me_es_real_live": "me_es_real_live10"}   # its makers advise about 10 s
if sys.argv[1] == "cut":
    import word_times as X, shrink_whisper as S; from transformers import WhisperProcessor
    P = WhisperProcessor.from_pretrained(S.SRC); m = S.load("C:/Users/anaim/ai-video-work/small/whisper_small_q8.pt").float()
    for a, b in REF.items():
        t = open(D + f"ref/{a}.txt", encoding="utf-8").read().strip(); w = X.times(P, m, D + f"ref/{a}.wav", t, "es" if "_es" in a else "en"); e = [i for i, x in enumerate(w) if x[0][-1] in ".?!" and 7 <= x[2] <= 13.5]; e = e or [i for i, x in enumerate(w) if x[0][-1] in ".?!,;" and 7 <= x[2] <= 13.5]; i = min(e, key=lambda i: abs(w[i][2] - 10))
        end = w[i][2] + min(.15, (w[i + 1][1] - w[i][2]) / 2 if i + 1 < len(w) else .15)
        with wave.open(D + f"ref/{a}.wav") as h: p = h.getparams(); y = h.readframes(int(end * p.framerate))
        with wave.open(D + f"ref/{b}.wav", "wb") as h: h.setparams(p); h.writeframes(y)
        open(D + f"ref/{b}.txt", "w", encoding="utf-8").write(" ".join(x[0] for x in w[:i + 1])); print(b, f"{end:.2f} s, {i + 1} of {len(w)} words")
else:
    import voice_emote as E, voice_lines as V
    class Dots:
        def __init__(s, lang, ref, model): s.l = lang; s.r = D + "ref/" + REF[ref]; s.S = E.Server(model, "dots_tts", "clon")
        def __enter__(s): s.S.__enter__(); return s
        def __exit__(s, *a): s.S.__exit__(*a)
        def __call__(s, text, out, seed): s.S({"input": text, "seed": seed, "language": s.l, "voice_ref": s.r + ".wav", "reference_text": open(s.r + ".txt", encoding="utf-8").read()}, out)
    V.Server = Dots; os.environ["ROUND"] = "2"; sys.argv = ["p90_tune.py", "make", "dots=" + M]; runpy.run_path(R + "eval/p90_tune.py", run_name="__main__")

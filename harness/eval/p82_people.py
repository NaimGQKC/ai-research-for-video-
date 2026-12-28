"""Trial 36 (doc 86): who talks when in a downloaded video, and is it the accent of Spain?   latentsync16 python, processor.   p82_people.py OUT.json FILE.wav..."""
import json, os, re, sys; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), "C:/Users/anaim/ai-research-for-video-/harness/product"]
import numpy as np, torch, voice_cam as V, p69_accent as A, shrink_whisper as S, number_es; from transformers import WhisperProcessor; torch.set_num_threads(5)
P = WhisperProcessor.from_pretrained(S.SRC); M = S.load("C:/Users/anaim/ai-video-work/small/whisper_small_q8.pt").float(); E = A.Ear(); R = {}
for f in sys.argv[2:]:
    y = V.wav(f); n = os.path.basename(f)[:-4]; G = []
    for a in range(0, len(y) - 16000 * 5, 16000 * 28):
        z = y[a:a + 16000 * 28]
        with torch.no_grad(): t = P.batch_decode(M.generate(P(z, sampling_rate=16000, return_tensors="pt").input_features, task="transcribe", language="es", return_timestamps=True), skip_special_tokens=True, decode_with_timestamps=True)[0]
        for b, x, e in re.findall(r"<\|([\d.]+)\|>([^<]+)<\|([\d.]+)\|>", t):
            b, e = a / 16000 + float(b), min(a / 16000 + float(e), len(y) / 16000)
            if e - b >= 1.5: G.append([round(b, 1), round(e, 1), x.strip()])
    if not G: print("##", n, "no speech"); continue
    X = np.stack([V.embed(y[int(b * 16000):int(e * 16000)]) for b, e, _ in G]); c = X @ X.T; m = X[np.argsort(-np.median(c, 1))[:max(3, len(G) // 3)]].mean(0); m /= np.linalg.norm(m); th = pl = 0; print("##", n)
    for (b, e, x), v in zip(G, X):
        p, _ = A.places(A.letters(number_es.words(x)), E(y[int(b * 16000):int(e * 16000)])); k = sum(q[:1] in ("θ", "ð") for q in p); own = float(v @ m); th += k * (own > .5); pl += len(p) * (own > .5); print(f"{b:6.1f} {e:6.1f}  main {own:.2f}  th {k}/{len(p)}  {x[:95]}")
    print(f"   main speaker th {th}/{pl}", flush=True); R[n] = G
json.dump(R, open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False)

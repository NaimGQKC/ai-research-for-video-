"""Trial 35 (doc 86): Spanish from Spain in the owner's voice, new models.   latentsync16 python
p81_spain.py make WAY...   graphics card      p81_spain.py check K/N   processor      p81_spain.py table"""
import csv, glob, json, os, sys, time; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), "C:/Users/anaim/ai-research-for-video-/harness/product", "C:/Users/anaim/ai-research-for-video-/harness/product/social"]
D = "C:/Users/anaim/ai-video-work/voice/"; O = "C:/Users/anaim/ai-video-work/p81/"; os.makedirs(O, exist_ok=True); T = json.load(open("C:/Users/anaim/ai-video-work/p69/out/texts.json", encoding="utf-8")); SEEDS = (1, 2, 3)
BASE, SPAIN = D + "models/qwen3-tts-q6k.gguf", D + "models/qwen3-tts-es-q6k.gguf"
WAYS = dict(B_boot3=(BASE, "me_es"), B_en=(BASE, "me_both"), E_en=(SPAIN, "me_both"), E_liv=(SPAIN, "me_lively"), E_print=(SPAIN, "me_both"), E_boot3=(SPAIN, "me_es"), R_base=(BASE, "../../p69/real"), R_spain=(SPAIN, "../../p69/real"), C_en=(D + "models/confucius4-tts-orig.gguf", "me_both"), C_liv=(D + "models/confucius4-tts-orig.gguf", "me_lively"))
PEOPLE = ("owner", "santiago", "silvia"); SP = "C:/Users/anaim/ai-video-work/spain/"   # SP/NAME_ref.wav + .txt = sample, SP/NAME_held.wav = other speech of the same person
for q in PEOPLE: WAYS.update({f"{q}-base": (BASE, f"../../spain/{q}_ref"), f"{q}-spain": (SPAIN, f"../../spain/{q}_ref"), f"{q}-print": (SPAIN, f"../../spain/{q}_ref"), f"{q}-bprint": (BASE, f"../../spain/{q}_ref")})
if __name__ == "__main__":
    c = sys.argv[1]
    if c == "make":
        import voice_emote as E
        for way in sys.argv[2:]:
            m, ref = WAYS[way]; t0 = time.time(); q = way[0] != "C"; b = {"voice_ref": D + f"ref/{ref}.wav", "language": "Spanish" if q else "es"}
            if q: b["reference_text"] = open(D + f"ref/{ref}.txt", encoding="utf-8").read().strip()
            opt = ["--request-option", "x_vector_only_mode=true"] if way.endswith("print") else []
            with E.Server(m, "qwen3_tts" if q else "confucius4_tts", "clon", *opt) as s:
                t1 = time.time()
                for k in SEEDS:
                    for i, t in T.items():
                        f = f"{O}{way}_{k}__{i}.wav"
                        if not os.path.exists(f): s({"input": t, "seed": k, **b}, f + ".part"); os.replace(f + ".part", f)
            print(way, f"ready after {t1 - t0:.0f} s, all {time.time() - t0:.0f} s", flush=True)
    elif c == "check":
        import torch, voice_cam as V, p69_accent as A, shrink_whisper as S; from transformers import WhisperProcessor; torch.set_num_threads(4); i, N = map(int, sys.argv[2].split("/")); o = f"{O}check_{i}_{N}.csv"; done = {r["name"] for f in glob.glob(O + "check_*.csv") for r in csv.DictReader(open(f, encoding="utf-8"))}
        E = A.Ear(); P = WhisperProcessor.from_pretrained(S.SRC); M = S.load("C:/Users/anaim/ai-video-work/small/whisper_small_q8.pt").float(); en = V.mean(V.parts(V.wav(D + "ref/full24.wav"))); es = V.embed(V.wav("C:/Users/anaim/ai-video-work/p69/real.wav")); Q = {q: (V.mean(V.parts(V.wav(f"{SP}{q}_held.wav"))), V.embed(V.wav(f"{SP}{q}_ref.wav"))) for q in PEOPLE if os.path.exists(f"{SP}{q}_held.wav")}; new = not os.path.exists(o); h = open(o, "a", newline="", encoding="utf-8"); w = csv.writer(h); new and w.writerow("name places th like like_es seconds heard".split())
        for f in sorted(glob.glob(O + "*__s*.wav"))[i::N]:
            n = os.path.basename(f)[:-4]
            if n in done: continue
            y = V.wav(f); t = T[n.split("__")[1]]; p, _ = A.places(A.letters(t), E(y)); e = V.embed(y); en1, es1 = Q.get(n.split("-")[0], (en, es))
            with torch.no_grad(): x = P.batch_decode(M.generate(P(y, sampling_rate=16000, return_tensors="pt").input_features, task="transcribe", language="es"), skip_special_tokens=True)[0].strip()
            w.writerow([n, len(p), sum(z[:1] in ("θ", "ð") for z in p), round(float(e @ en1), 3), round(float(e @ es1), 3), round(len(y) / 16000, 2), x]); h.flush()
        print("checked", i)
    elif c == "table":   # latentsync16 python; the melody itself is measured by the musetalk one
        import numpy as np, voice_lines as L, number_es, re, unicodedata; R = {r["name"]: r for f in glob.glob(O + "check_*.csv") for r in csv.DictReader(open(f, encoding="utf-8"))}
        def nm(t): t = "".join(c for c in unicodedata.normalize("NFD", number_es.words(t).lower()) if unicodedata.category(c) != "Mn"); return re.sub(r"[^a-z0-9 ]", " ", t).split()
        zf = O + "melody.json"; Z = json.load(open(zf)) if os.path.exists(zf) else {}; new = [O + n + ".wav" for n in R if n not in Z and float(R[n]["seconds"]) > 1]
        def melody(F):   # a take without any voice in it stops the measure: halve until it is alone, then leave it out
            try: return L.lively(F)
            except (Exception, SystemExit): return {} if len(F) == 1 else {**melody(F[:len(F) // 2]), **melody(F[len(F) // 2:])}
        if new: Z.update({os.path.basename(f)[:-4]: v for f, v in melody(new).items()}); json.dump(Z, open(zf, "w")); print("no voice in", [os.path.basename(f) for f in new if os.path.basename(f)[:-4] not in Z])
        B = np.random.default_rng(0).integers(0, 12, (4000, 12)); al = lambda a, g: np.array([[g(f"{a}_{k}__{i}") for k in SEEDS] for i in T], float); print("way               th    words   like  minus now (95 %)          like_es  Hz  melody  words/min")
        for a in WAYS:
            if f"{a}_3__s12" not in R: continue
            q = al(a, lambda n: float(R[n]["like"])); d = (q - al(a.split("-")[0] + "-base" if "-" in a else "B_boot3", lambda n: float(R[n]["like"]))).mean(1); b = d[B].mean(1); th = al(a, lambda n: int(R[n]["th"])).sum() / al(a, lambda n: int(R[n]["places"])).sum()
            ok = al(a, lambda n: nm(R[n]["heard"]) == nm(T[n.split("__")[1]])).sum(); print(f"{a:16} {th:.2f}  {int(ok):2}/36 (best of 3: {int((al(a, lambda n: nm(R[n]['heard']) == nm(T[n.split('__')[1]])).max(1)).sum())}/12)  {q.mean():.3f}  {d.mean():+.3f} ({np.quantile(b, .025):+.3f} to {np.quantile(b, .975):+.3f})  {al(a, lambda n: float(R[n]['like_es'])).mean():.3f}  {np.nanmedian(al(a, lambda n: Z.get(n, (np.nan,) * 2)[0])):4.0f}  {al(a, lambda n: Z.get(n, (np.nan,) * 2)[1]).mean():5.1f}  {al(a, lambda n: len(T[n.split('__')[1]].split()) / float(R[n]['seconds']) * 60).mean():4.0f}")

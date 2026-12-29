"""Trial 41 (doc 90): a voice trained once per person against the same model without training.   p90_tune.py make WAY=MODEL.gguf ... (latentsync16 python) | table WAY ... (musetalk python; the first way is the base)      takes: t41/WAY_LINE_SEED.wav"""
import glob, json, os, sys, time
R = "C:/Users/anaim/ai-research-for-video-/harness/"; sys.path[:0] = [R + "eval", R + "product", R + "product/social"]; W = "C:/Users/anaim/ai-video-work/"; D = W + "voice/"; T = W + "t41/"; os.makedirs(T, exist_ok=True)
import numpy as np
S = [("en", x) for x in ("There's a house in New York that's legally haunted.", "He paid the deposit.", "Two economists checked about a hundred thousand sales near Chicago.", "And that's the trick.", "If your listing is shouting, you already know what to fix.", "The buyer found out a week later, and he was not happy about it.")] + [("es", x) for x in ("En Nueva York hay una casa que está embrujada por ley.", "Nadie le avisó.", "Hay una cosa que casi ningún comprador mira, y es la luz de la cocina.", "Y perdió el juicio.", "Vendieron el piso en cinco días, sin hacer ninguna reforma.", "Si tu anuncio lleva exclamaciones, empieza por quitarlas.")]
REF = {"en": "vidref", "es": "me_es_real"}; KS = (1, 2, 3)
if os.environ.get("ROUND") == "2":   # trial 43: other sentences, the samples of the app
    T = W + "t43/"; os.makedirs(T, exist_ok=True); REF = {"en": "me_lively", "es": "me_es_real_live"}
    S = [("en", x) for x in ("This word can cost you money.", "She sold the flat in one weekend, and she never cleaned the windows.", "Nobody reads the second line of your listing.", "Here is what the good agents do differently.", "They tested it on forty homes, and the empty ones sat for months.", "One photo did all the work.", "You have about three seconds before people scroll away.", "The neighbour knew, the agent knew, but the buyer had no idea.", "Ask yourself what you would want to know first.", "That is why the cheapest house on the street sold last.")] + [("es", x) for x in ("Esta palabra te puede costar dinero.", "Vendió el piso en un fin de semana, y ni siquiera limpió las ventanas.", "Nadie lee la segunda línea de tu anuncio.", "Esto es lo que hacen distinto los buenos agentes.", "Lo probaron con cuarenta casas, y las vacías tardaron meses.", "Una sola foto hizo todo el trabajo.", "Tienes unos tres segundos antes de que la gente pase de largo.", "El vecino lo sabía, el agente lo sabía, pero el comprador no.", "Pregúntate qué querrías saber tú primero.", "Por eso la casa más barata de la calle se vendió la última.")]
if os.environ.get("ROUND") == "4":   # trial 46 (doc 97): the openings of trial 26
    import voice_emote; T = W + "t46/"; REF = {"en": "me_lively"}; S = [("en", x) for x in voice_emote.LINES.values()]
if __name__ == "__main__":
    if sys.argv[1] == "make":
        os.environ["CHECK_DEV"] = "cuda"; import voice_lines as V, voice_take as K; t0 = time.time()
        for a in sys.argv[2:]:
            n, m = a.split("=", 1)
            if os.path.exists(f"{T}{n}.json"): continue
            for l in REF if m else ():   # "way=" without a model: the takes are already there
                with V.Server(l, REF[l], m) as s: [s(x, f"{T}{n}_{i}_{k}.wav", k) for i, (q, x) in enumerate(S) if q == l for k in KS]
            print(n, f"made, {time.time() - t0:.0f} s", flush=True)
        C = {"en": K.Check("en"), "es": K.Check("es", D + "ref/me_es_real.wav")}; E = K.C; held = [E.embed(E.wav(D + f"tune/me/p{p}.wav")) for p in ("0_4", "1_4")]; held = E.mean(held); print("own trained-on pieces against the held-out ones:", [round(float(E.embed(E.wav(f)) @ held), 2) for f in sorted(glob.glob(D + "tune/me/p[01]_[0-3].wav"))])
        for a in sys.argv[2:]:
            n = a.split("=")[0]
            if os.path.exists(f"{T}{n}.json"): continue
            J = {}
            for i, (l, x) in enumerate(S):
                for k in KS: f = f"{T}{n}_{i}_{k}.wav"; ok, like, h = C[l](f, x); J[f"{i}_{k}"] = dict(ok=ok, like=float(E.embed(E.wav(f)) @ held) if l == "en" else like, heard=h)
            for l in REF:   # a line of one second is too short for a likeness: all lines of a start in a row
                for k in KS: y = np.concatenate([E.wav(f"{T}{n}_{i}_{k}.wav") for i, (q, _) in enumerate(S) if q == l]); J[f"all_{l}_{k}"] = [float(E.embed(y) @ held), float(E.embed(y) @ C["es"].me)]
            json.dump(J, open(f"{T}{n}.json", "w"))
        print(f"done {time.time() - t0:.0f} s")
    else:
        import voice_prosody as G; from concurrent.futures import ProcessPoolExecutor; N = sys.argv[2:]; A = {n: json.load(open(f"{T}{n}.json")) for n in N}; J = {n: {q: v for q, v in z.items() if q[0] != "a"} for n, z in A.items()}
        with ProcessPoolExecutor(7) as ex: Z = dict(zip([(n, q) for n in N for q in J[n]], ex.map(G.one, [(f"{T}{n}_{q}.wav", 0, None) for n in N for q in J[n]])))
        rng = np.random.default_rng(0)
        for l in REF:
            I = [i for i, (q, _) in enumerate(S) if q == l]; B = rng.integers(0, len(I), (4000, len(I))); per = lambda g: np.array([np.mean([g(f"{i}_{k}") for k in KS]) for i in I]); print(l, "         words   likeness (lowest)  under 0.6   minus base, 95 %            span    minus base, 95 %         pitch  syll/s  whole: like English held out, like the note")
            for n in N:
                L = per(lambda q: J[n][q]["like"]); d = L - per(lambda q: J[N[0]][q]["like"]); s = per(lambda q: Z[n, q][6]); e = s - per(lambda q: Z[N[0], q][6]); c = lambda v: "{:+.3f} ({:+.3f} to {:+.3f})".format(v.mean(), *np.nanquantile(v[B].mean(1), [.025, .975])); al = [J[n][f"{i}_{k}"]["like"] for i in I for k in KS]; print(f"{n:10} {sum(J[n][f'{i}_{k}']['ok'] for i in I for k in KS):3}/{len(al)}   {L.mean():.3f} ({min(al):.2f})      {sum(v < .6 for v in al):2}         {c(d)}   {s.mean():5.2f}   {c(e)}   {np.median([Z[n, f'{i}_{k}'][5] for i in I for k in KS]):.0f}  {np.median([Z[n, f'{i}_{k}'][0] for i in I for k in KS]):.2f}   " + " ".join(f"{A[n][f'all_{l}_{k}'][0]:.2f}" for k in KS) + ",  " + " ".join(f"{A[n][f'all_{l}_{k}'][1]:.2f}" for k in KS))

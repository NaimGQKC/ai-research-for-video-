"""Trial 40 (doc 90): does a livelier sample give a livelier Spanish voice?   p90_sample.py samples (musetalk python) | make (latentsync16 python) | table (musetalk python)      takes: t40/WAY_LINE_SEED.wav"""
import json, os, sys, time, wave
R = "C:/Users/anaim/ai-research-for-video-/harness/"; sys.path[:0] = [R + "eval", R + "product", R + "product/social"]; W = "C:/Users/anaim/ai-video-work/"; D = W + "voice/"; T = W + "t40/"
import numpy as np
WAY = {"es": "me_es_real", "en_es": "t40_en_es", "es_en": "t40_es_en", "st": "t40_st"}
S = ["En Nueva York hay una casa que está embrujada por ley.", "¿Sabes qué palabra baja el precio de una casa?", "El juez le dio la razón al vendedor, y nadie se lo esperaba.", "Hay una cosa que casi ningún comprador mira, y es la luz de la cocina.", "Vendieron el piso en cinco días, sin hacer ninguna reforma.", "Si tu anuncio lleva exclamaciones, empieza por quitarlas.", "Y aquí viene lo mejor: la casa seguía vacía diez años después.", "Eso no lo hace nadie, y por eso funciona."]
def rd(f): w = wave.open(f); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float); return x, w.getframerate()
def wr(f, x, sr=24000): w = wave.open(f, "wb"); w.setparams((1, 2, sr, 0, "NONE", "")); w.writeframes(x.clip(-32767, 32767).round().astype(np.int16).tobytes()); w.close()
if __name__ == "__main__":
    c = sys.argv[1]
    if c == "samples":
        sys.path.insert(0, D + "py"); import parselmouth; from parselmouth.praat import call
        a, r = rd(D + "ref/me_es_real.wav"); b, q = rd(D + "ref/me_lively.wav"); assert r == q == 24000; lev = lambda x: np.quantile(np.sqrt((x[:len(x) // 480 * 480].reshape(-1, 480) ** 2).mean(1)), .9); b = b * lev(a) / lev(b); g = np.zeros(7200); t = lambda n: open(D + f"ref/{n}.txt", encoding="utf-8").read().strip()
        for n, x, s in (("en_es", [b, g, a], t("me_lively") + " " + t("me_es_real")), ("es_en", [a, g, b], t("me_es_real") + " " + t("me_lively"))): wr(D + f"ref/t40_{n}.wav", np.concatenate(x)); open(D + f"ref/t40_{n}.txt", "w", encoding="utf-8").write(s)
        s = parselmouth.Sound(a / 32768, r); m = call(s, "To Manipulation", .01, 65, 300); p = call(m, "Extract pitch tier"); v = s.to_pitch(.01, 65, 300).selected_array["frequency"]; mid = float(np.median(v[v > 0])); call(p, "Formula", f"{mid} * (self / {mid}) ^ 1.6"); call([p, m], "Replace pitch tier"); wr(D + "ref/t40_st.wav", call(m, "Get resynthesis (overlap-add)").values[0] * 32768); open(D + "ref/t40_st.txt", "w", encoding="utf-8").write(t("me_es_real")); print("middle pitch", round(mid))
    elif c == "make":
        os.environ["CHECK_DEV"] = "cuda"; import voice_lines as V, voice_take as K, p69_accent as A; t0 = time.time(); J = {}
        for a, ref in WAY.items():
            with V.Server("es", ref) as s: [s(x, f"{T}{a}_{i}_{k}.wav", k) for i, x in enumerate(S) for k in (1, 2, 3, 4)]
            print(a, f"{time.time() - t0:.0f} s", flush=True)
        C = K.Check("es", D + "ref/me_es_real.wav"); E = A.Ear(); en = K.C.mean(K.C.parts(K.C.wav(D + "ref/full24.wav")))
        for a in WAY:
            for i, x in enumerate(S):
                for k in (1, 2, 3, 4): f = f"{T}{a}_{i}_{k}.wav"; ok, like, h = C(f, x); y = K.C.wav(f); J[f"{a}_{i}_{k}"] = dict(ok=ok, es=like, en=float(K.C.embed(y) @ en), heard=h, th=[z[:1] in ("θ", "ð") for z in A.places(A.letters(x), E(y))[0]])
        json.dump(J, open(T + "check.json", "w")); print(f"done {time.time() - t0:.0f} s")
    else:
        import voice_gap as G; from concurrent.futures import ProcessPoolExecutor; J = json.load(open(T + "check.json"))
        with ProcessPoolExecutor(7) as ex: Z = dict(zip(J, ex.map(G.one, [(f"{T}{n}.wav", 0, None) for n in J])))
        rng = np.random.default_rng(0); B = rng.integers(0, len(S), (4000, len(S))); per = lambda a, g: np.array([np.mean([g(f"{a}_{i}_{k}") for k in (1, 2, 3, 4)]) for i in range(len(S))])
        print("way     words  th    span  (minus es, 95 %)        pitch  like note  like English  syll/s  loud sd")
        for a in WAY:
            d = per(a, lambda n: Z[n][3]) - per("es", lambda n: Z[n][3]); q = np.quantile(d[B].mean(1), [.025, .975]); th = sum((J[f"{a}_{i}_{k}"]["th"] for i in range(len(S)) for k in (1, 2, 3, 4)), []); m = lambda j: np.median([Z[f"{a}_{i}_{k}"][j] for i in range(len(S)) for k in (1, 2, 3, 4)])
            print(f"{a:6} {sum(J[f'{a}_{i}_{k}']['ok'] for i in range(len(S)) for k in (1, 2, 3, 4)):3}/32  {np.mean(th):.2f}  {per(a, lambda n: Z[n][3]).mean():.2f}  {d.mean():+.2f} ({q[0]:+.2f} to {q[1]:+.2f})  {m(2):.0f}   {per(a, lambda n: J[n]['es']).mean():.3f}      {per(a, lambda n: J[n]['en']).mean():.3f}         {m(0):.2f}   {m(5):.2f}")

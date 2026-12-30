"""Trial 48 (doc 106, experiment 2): an energy dial made only from the person's own recordings.
The light voice speaks from a voice print (2048 numbers). Push = mean print of their liveliest 5 s pieces minus their calmest, taken inside each recording so that room and microphone cancel out.
voice_push.py vector | make ARM.. | table        ARM: s0 (no push), s10 (strength 1.0)        takes: voice/t48/ARM_LINE_SEED.wav"""
import os, sys; H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/"; sys.path[:0] = [H + "eval", H + "product", H + "product/social"]
import json, shutil, wave, numpy as np, tv_paths, voice_emote as E
D = tv_paths.WORK + "voice/"; T = D + "t48/"; SEEDS = (1, 2, 3); LINES = dict(list(E.LINES.items())[:10]); FROM = ("full24", "vid24"); BASE = D + "models/qwen3-tts-q4k.gguf"; SAMPLE = "me_lively"; os.makedirs(T, exist_ok=True)
def raw(path):   # the voice print before it is scaled to length 1
    import voice_like as L; keep = {}; N = L.F.normalize; L.F.normalize = lambda x, dim=0: keep.setdefault("x", x); L.embed(L.wav(path)); L.F.normalize = N; return keep["x"].float().cpu().numpy()
def pieces(name, sec=5):
    w = wave.open(D + f"ref/{name}.wav"); p = w.getparams(); x = np.frombuffer(w.readframes(p.nframes), np.int16).reshape(-1, p.nchannels)[:, 0]; n = sec * p.framerate; o = []
    for i in range(0, len(x) - n + 1, n // 2):
        f = f"{T}piece_{name}_{i // (n // 2):02d}.wav"; h = wave.open(f, "wb"); h.setparams((1, 2, p.framerate, 0, "NONE", "")); h.writeframes(x[i:i + n].tobytes()); h.close(); o.append(f)
    return o
if __name__ == "__main__":
    c = sys.argv[1]
    if c == "vector":
        import voice_lines as V; push = []
        for name in FROM:
            f = pieces(name); Z = V.lively(f); f.sort(key=lambda q: Z[q][1]); k = max(2, len(f) // 3); X = {q: raw(q) for q in f[:k] + f[-k:]}; d = np.mean([X[q] for q in f[-k:]], 0) - np.mean([X[q] for q in f[:k]], 0); push.append(d); print(name, len(f), "pieces, pitch span calm", [round(Z[q][1], 1) for q in f[:k]], "lively", [round(Z[q][1], 1) for q in f[-k:]], "push length", round(float(np.linalg.norm(d)), 2), flush=True)
        cos = float(push[0] @ push[1] / np.linalg.norm(push[0]) / np.linalg.norm(push[1])); m = np.mean(push, 0); me = raw(D + f"ref/{SAMPLE}.wav"); print("the two recordings agree on the direction:", round(cos, 2), "| push", round(float(np.linalg.norm(m)), 2), "own print", round(float(np.linalg.norm(me)), 2)); np.save(T + "push.npy", m)
    elif c == "make":
        E.BASE, E.COPY = BASE, T + "pushed.gguf"
        for arm in sys.argv[2:]:
            E.patch(np.load(T + "push.npy") * int(arm[1:]) / 10)
            with E.Server(E.COPY, "qwen3_tts", "clon", "--request-option", "x_vector_only_mode=true", *[y for k in ("kv_cache_type", "speech_decoder_weight_type", "speech_encoder_weight_type", "conv_weight_type") for y in ("--session-option", f"qwen3_tts.{k}=f16")]) as s:
                for l, say in LINES.items():
                    for q in SEEDS:
                        f = f"{T}{arm}_{l}_{q}.wav"; os.path.exists(f) or s({"input": say, "voice_ref": D + f"ref/{SAMPLE}.wav", "seed": q}, f)
            print(arm, "made", flush=True)
    elif c == "table":
        import voice_take as V, voice_lines as X; K = V.Check("en"); own = X.lively([D + f"ref/{SAMPLE}.wav"]); own = list(own.values())[0]; print("own sample: middle pitch %.0f, span %.1f" % tuple(own)); O = {}
        for arm in sys.argv[2:]:
            f = {(l, q): f"{T}{arm}_{l}_{q}.wav" for l in LINES for q in SEEDS}; Z = X.lively(list(f.values())); R = {k: K(p, LINES[k[0]])[:2] for k, p in f.items()}; O[arm] = {k: dict(file=f[k], right=bool(R[k][0]), like=float(R[k][1]), pitch=Z[f[k]][0], span=Z[f[k]][1], wpm=len(LINES[k[0]].split()) / X.sec(f[k]) * 60) for k in f}; g = lambda n: np.mean([v[n] for v in O[arm].values()])
            print(arm, f"right {sum(v['right'] for v in O[arm].values())} of {len(f)}, likeness {g('like'):.3f}, middle pitch {g('pitch'):.0f} ({g('pitch') / own[0] - 1:+.0%}), span {g('span'):.1f}, words a minute {g('wpm'):.0f}", flush=True)
        json.dump({a: {f"{k[0]}_{k[1]}": v for k, v in q.items()} for a, q in O.items()}, open(T + "table.json", "w"))

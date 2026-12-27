"""Trial 25 (doc 67): livelier speech.   voice_lively.py make q|qh|z0|z1|z2 [SEEDS] | stretch | words ARM.. | melody ARM.. | table        takes: voice/t25/ARM_LINE_SEED.wav"""
import glob, json, os, subprocess, sys, time, urllib.request, wave
R = "C:/Users/anaim/ai-research-for-video-/harness/"; sys.path[:0] = [R + "eval", R + "product", R + "product/social"]; W = "C:/Users/anaim/ai-video-work/"; D = W + "voice/"; T = D + "t25/"; os.makedirs(T, exist_ok=True)
import numpy as np
LINES = {f"{v}{s['id']}": s["say"] for v, a in [("v9", "a2"), ("v10", "a3"), ("v11", "a"), ("v12", "a")] for s in json.load(open(f"{W}social/{v}/story.json", encoding="utf-8"))["scenes"] if s["id"] in (a, "b", "c", "d")}
def zonos(emb):
    import socket
    q = socket.socket(); q.bind(("127.0.0.1", 0)); port = q.getsockname()[1]; q.close(); Z = D + "models/zonos3/backbone-ptq.gguf"
    p = subprocess.Popen([D + "bin/cuda/audiocpp_server.exe", "--no-ui", "--host", "127.0.0.1", "--port", str(port), "--backend", "cuda", "--threads", "8", "--model", Z, "--family", "zonos3", "--model-id", "me", "--task", "clon", "--request-option", "speaker_embedding_file=" + emb], stdin=subprocess.DEVNULL, stdout=open(D + "server_z.log", "w"), stderr=subprocess.STDOUT)
    for _ in range(240):
        if p.poll() is not None: sys.exit(open(D + "server_z.log", errors="replace").read()[-1500:])
        try: urllib.request.urlopen(f"http://127.0.0.1:{port}/health", timeout=2); return p, port
        except OSError: time.sleep(.25)
def ask(port, body, out):
    try: r = urllib.request.urlopen(urllib.request.Request(f"http://127.0.0.1:{port}/v1/audio/speech", json.dumps(body).encode(), {"Content-Type": "application/json"}), timeout=300)
    except urllib.error.HTTPError as e: sys.exit("server: " + e.read().decode()[:800])
    open(out, "wb").write(r.read())
if __name__ == "__main__":
    c = sys.argv[1]
    if c == "make":
        a = sys.argv[2]; seeds = [int(x) for x in (sys.argv[3] if len(sys.argv) > 3 else "1,5").split(",")]; t0 = time.time(); n = 0
        if a[0] == "q":
            import voice_lines as V
            with V.Server() as s:
                for k in seeds:
                    for l, x in LINES.items():
                        o = f"{T}{a}_{l}_{k}.wav"
                        if os.path.exists(o): continue
                        b = {"model": "me", "input": x, "language": "English", "voice_ref": D + "ref/me_both.wav", "reference_text": s.text, "seed": k, "response_format": "wav"}
                        if a == "qh": b.update(temperature=1.1, subtalker_temperature=1.1)
                        ask(s.port, b, o); n += 1
        else:
            p, port = zonos(f"{T}emb_{a}.npy")
            try:
                for k in seeds:
                    for l, x in LINES.items():
                        o = f"{T}{a}_{l}_{k}.wav"
                        if os.path.exists(o): continue
                        ask(port, {"model": "me", "input": x, "seed": k, "response_format": "wav"}, o); n += 1
            finally: p.terminate(); p.wait(20)
        print(a, n, f"takes in {time.time() - t0:.0f} s")
    elif c == "stretch":
        sys.path.insert(0, D + "py"); import parselmouth; from parselmouth.praat import call
        for f in glob.glob(T + "q_*_[15].wav"):
            s = parselmouth.Sound(f); m = call(s, "To Manipulation", .01, 65, 300); p = call(m, "Extract pitch tier"); v = s.to_pitch(None, 65, 300).selected_array["frequency"]; mid = np.median(v[v > 0]); call(p, "Formula", f"{mid} * (self / {mid}) ^ 1.3"); call([p, m], "Replace pitch tier"); call(m, "Get resynthesis (overlap-add)").save(f.replace("\\", "/").replace("t25/q_", "t25/qs_"), "WAV")
    elif c == "words":   # latentsync16 python, processor
        import torch; torch.set_num_threads(4); import voice_take as V; K = V.Check()
        for a in sys.argv[2:]:
            o = f"{T}words_{a}.json"; J = json.load(open(o)) if os.path.exists(o) else {}
            for f in sorted(glob.glob(f"{T}{a}_v*.wav")):
                k = os.path.basename(f)[:-4]
                if k not in J: ok, like, h = K(f, LINES[k.split("_")[1]]); J[k] = [ok, like, h]
            json.dump(J, open(o, "w")); print(a, len(J), "right", sum(v[0] for v in J.values()), "like", round(float(np.mean([v[1] for v in J.values()])), 3), flush=True)
    elif c == "melody":   # musetalk python, processor
        import voice_prosody as M; from concurrent.futures import ProcessPoolExecutor
        F = [f for a in sys.argv[2:] for f in sorted(glob.glob(f"{T}{a}_v*.wav"))]
        with ProcessPoolExecutor(4) as ex: Z = list(ex.map(M.one, [(f, 0, None) for f in F], chunksize=4))
        o = T + "melody.json"; J = json.load(open(o)) if os.path.exists(o) else {}
        for f, z in zip(F, Z): w = wave.open(f); J[os.path.basename(f)[:-4]] = [float(x) for x in z] + [w.getnframes() / w.getframerate()]
        json.dump(J, open(o, "w")); print(len(F), "measured")
    elif c == "table":
        M = json.load(open(T + "melody.json")); K = {k: v for f in glob.glob(T + "words_*.json") for k, v in json.load(open(f)).items()}; A = {}
        for a in sorted({k.split("_")[0] for k in K}): A[a] = {(l, s): f"{a}_{l}_{s}" for l in LINES for s in (1, 5) if f"{a}_{l}_{s}" in K and f"{a}_{l}_{s}" in M}
        A["qp"] = {}
        for l in LINES:
            for s in (1, 5):
                g = [f"q_{l}_{k}" for k in range(s, s + 4) if f"q_{l}_{k}" in K]; mid = np.median([M[k][5] for k in g]); h = [k for k in g if K[k][0] and K[k][1] >= .75 and abs(M[k][5] / mid - 1) < .15] or [g[0]]; A["qp"][l, s] = max(h, key=lambda k: M[k][6])
        rng = np.random.default_rng(0); B = rng.integers(0, 16, (4000, 16)); L = list(LINES)
        print(f"{'arm':4} n words like  min  | span st   minus q (95 %)        | step loud  Hz  words/min  silence %")
        for a, d in A.items():
            m = np.array([M[k] for k in d.values()]); w = [K[k][0] for k in d.values()]; e = np.array([K[k][1] for k in d.values()]); wpm = np.mean([len(LINES[l].split()) / M[k][9] * 60 for (l, _), k in d.items()])
            q = np.array([np.mean([M[k][6] - M[A["q"][x]][6] for x, k in d.items() if x[0] == l]) for l in L]); b = q[B].mean(1); print(f"{a:4} {len(d)} {sum(w):3} {e.mean():.3f} {e.min():.2f} | {m[:, 6].mean():5.2f}  {q.mean():+.2f} ({np.quantile(b, .025):+.2f} to {np.quantile(b, .975):+.2f}) | {m[:, 7].mean():.2f} {m[:, 8].mean():.2f} {np.mean(m[:, 5]):4.0f} {wpm:5.0f} {m[:, 2].mean():5.1f}")
        json.dump({f"{l}_{s}": k for (l, s), k in A["qp"].items()}, open(T + "pick.json", "w"))

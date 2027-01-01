"""Trial 26 (doc 68): strong emotion, same voice.   voice_emote.py make ARM.. | words ARM.. | feel ARM.. | melody ARM.. | table        takes: voice/t26/ARM_LINE_SEED.wav"""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/product"); import tv_paths
import glob, json, os, shutil, struct, subprocess, sys, time, urllib.request, wave
R = tv_paths.REPO + "harness/"; sys.path[:0] = [R + "eval", R + "product", R + "product/social"]; W = tv_paths.WORK; D = W + "voice/"; T = D + "t26/"
import numpy as np
LINES = {f"{v}{s['id']}": s["say"] for v in ("v9", "v10", "v11", "v12") for s in json.load(open(f"{W}social/{v}/story.json", encoding="utf-8"))["scenes"] if s["id"] in ("a", "a2", "a3") and s.get("say")}
SEEDS = (1, 2, 3); BASE = D + "models/qwen3-tts-q6k.gguf"; COPY = T + "qwen_emo.gguf"
SAY = {"we": "Very excited and full of energy, as if telling a friend something unbelievable.", "ws": "Shocked and urgent, as if you just found out something you cannot believe.", "ce": "Speak with a lot of excitement and energy.", "ch": "请非常开心地说一句话。", "ca": "请非常生气地说一句话。", "cl": "Please say a sentence as loudly as possible."}
def place(path, end):   # where a tensor's numbers sit in the file
    f = open(path, "rb"); r = lambda t: struct.unpack("<" + t, f.read(struct.calcsize("<" + t)))[0]; s = lambda: f.read(r("Q")); C = {0: "B", 1: "b", 2: "H", 3: "h", 4: "I", 5: "i", 6: "f", 7: "?", 10: "Q", 11: "q", 12: "d"}; al = 32
    def v(t):
        if t == 8: return s()
        if t == 9: u, n = r("I"), r("Q"); return [v(u) for _ in range(n)]
        return r(C[t])
    assert f.read(4) == b"GGUF"; r("I"); nt, nk = r("Q"), r("Q")
    for _ in range(nk):
        k = s(); x = v(r("I")); al = x if k == b"general.alignment" else al
    H = [(s().decode(), [r("Q") for _ in range(r("I"))], r("I"), r("Q")) for _ in range(nt)]; base = (f.tell() + al - 1) // al * al; h = [(base + o, d, t) for n, d, t, o in H if n.endswith(end)]; assert len(h) == 1, h; return h[0]
def patch(add):   # the private copy gets bias + add; always computed from the untouched file
    if not os.path.exists(COPY): shutil.copy(BASE, COPY)
    o, d, t = place(BASE, "speaker_encoder.fc.bias"); assert t == 30 and d == [2048], (t, d); f = open(BASE, "rb"); f.seek(o); b = (np.frombuffer(f.read(4096), np.uint16).astype(np.uint32) << 16).view(np.float32); x = (b + add).astype(np.float32).view(np.uint32)
    g = open(COPY, "r+b"); g.seek(o); g.write(((x + 0x8000) >> 16).astype(np.uint16).tobytes()); g.close()
def tau(a):
    import torch; return torch.load(f"{T}tau/tau_{ {'an': 'angry', 'ha': 'happy'}[a[:2]]}_avg4spk.pt", weights_only=True)["tau"].float().numpy() * int(a[2:]) / 10
def adapter():   # the owner's vector as a named voice for the CustomVoice model; the adapter itself is zero
    import torch, voice_like as L; from safetensors.torch import save_file; o = T + "me_cv/"; os.makedirs(o, exist_ok=True); keep = {}
    N = L.F.normalize; L.F.normalize = lambda x, dim=0: keep.setdefault("x", x); L.embed(L.wav(D + "ref/me_both.wav")); L.F.normalize = N; x = keep["x"].float().contiguous(); print("vector length", round(float(x.norm()), 2)); save_file({"speaker_embedding": x}, o + "speaker_embedding.safetensors")
    q = "base_model.model.talker.model.layers.0.self_attn.q_proj."; save_file({q + "lora_A.weight": torch.zeros(1, 2048), q + "lora_B.weight": torch.zeros(2048, 1)}, o + "adapter_model.safetensors"); json.dump({"peft_type": "LORA", "r": 1, "lora_alpha": 1, "target_modules": ["q_proj"], "bias": "none"}, open(o + "adapter_config.json", "w"))
    c = json.load(open(T + "cv_config.json")); c["talker_config"]["spk_id"] = {"me": 3000}; c["talker_config"]["spk_is_dialect"] = {"me": False}; json.dump(c, open(o + "tts_config.json", "w"))
class Server:
    def __init__(s, model, family, task, *extra):
        import socket
        q = socket.socket(); q.bind(("127.0.0.1", 0)); s.port = q.getsockname()[1]; q.close(); s.log = T + "server.log"
        s.p = subprocess.Popen([D + tv_paths.exe("bin/cuda/audiocpp_server"), "--no-ui", "--host", "127.0.0.1", "--port", str(s.port), "--backend", "cuda", "--threads", "8", "--model", model, "--family", family, "--model-id", "me", "--task", task, *extra], stdin=subprocess.DEVNULL, stdout=open(s.log, "w"), stderr=subprocess.STDOUT, **tv_paths.beside(D + "bin/cuda/x"))
    def __enter__(s):
        for _ in range(240):
            if s.p.poll() is not None: sys.exit(open(s.log, errors="replace").read()[-1500:])
            try: urllib.request.urlopen(f"http://127.0.0.1:{s.port}/health", timeout=2); return s
            except OSError: time.sleep(.25)
        sys.exit("server did not start")
    def __exit__(s, *_): s.p.terminate(); s.p.wait(20)
    def __call__(s, body, out):
        try: r = urllib.request.urlopen(urllib.request.Request(f"http://127.0.0.1:{s.port}/v1/audio/speech", json.dumps({"model": "me", "response_format": "wav", **body}).encode(), {"Content-Type": "application/json"}), timeout=300)
        except urllib.error.HTTPError as e: sys.exit("server: " + e.read().decode()[:800])
        open(out, "wb").write(r.read())
    def convert(s, src, out, ref=D + "ref/me_both.wav", **o):
        import base64
        try: r = json.load(urllib.request.urlopen(urllib.request.Request(f"http://127.0.0.1:{s.port}/v1/tasks/run", json.dumps({"model": "me", "request": {"audio": src, "voice_ref": ref, "options": {"seed": "1", **o}}}).encode(), {"Content-Type": "application/json"}), timeout=300))
        except urllib.error.HTTPError as e: sys.exit("server: " + e.read().decode()[:800])
        def find(x):
            if isinstance(x, str): return x if len(x) > 5000 else None
            for y in (x.values() if isinstance(x, dict) else x if isinstance(x, list) else ()):
                z = find(y)
                if z: return z
        z = find(r); assert z, str(r)[:600]; open(out, "wb").write(base64.b64decode(z.split(",")[-1]))
if __name__ == "__main__":
    c, A = sys.argv[1], sys.argv[2:]
    if c == "adapter": adapter()
    elif c == "make":
        ref = open(D + "ref/me_both.txt", encoding="utf-8").read().strip(); me = {"voice_ref": D + "ref/me_both.wav", "reference_text": ref}
        for a in A:
            t0 = time.time(); n = 0
            if a == "q": S = Server(BASE, "qwen3_tts", "clon"); b = {"language": "English", **me}
            elif a in ("hy", "hc"): h = D + "ref/" + dict(hy="me_hype", hc="me_happy")[a]; S = Server(BASE, "qwen3_tts", "clon"); b = {"language": "English", "voice_ref": h + ".wav", "reference_text": open(h + ".txt", encoding="utf-8").read().strip()}   # doc 79: the excited sample
            elif a[:2] == "xo": patch(tau(a[2:]) if a[2:] else 0 * tau("an10")); S = Server(COPY, "qwen3_tts", "clon", "--request-option", "x_vector_only_mode=true"); b = {"language": "English", "voice_ref": me["voice_ref"]}
            elif a[:2] == "vc": S = Server(D + "models/cosyvoice3-q8_0.gguf", "cosyvoice3", "vc"); b = None
            elif a[:2] == "s5": patch(tau(a[2:])); S = Server(COPY, "qwen3_tts", "clon"); b = {"language": "English", "voice_ref": D + "ref/memo5.wav", "reference_text": open(D + "ref/memo5.txt", encoding="utf-8").read().strip()}
            elif a[:2] in ("an", "ha"): patch(tau(a)); S = Server(COPY, "qwen3_tts", "clon"); b = {"language": "English", **me}
            elif a[0] == "w": S = Server(D + "dl/qwen3-tts-12hz-1.7b-customvoice-q8_0.gguf", "qwen3_tts", "tts", "--session-option", f"qwen3_tts.lora={T}me_cv", "--request-option", "voice_id=me", "--request-option", "instruct=" + SAY[a]); b = {"language": "English"}
            elif a[0] == "c": S = Server(D + "models/cosyvoice3-q8_0.gguf", "cosyvoice3", "tts", "--request-option", "template_name=instruct", "--request-option", "instruct=" + SAY[a]); b = me
            with S as s:
                for l, x in LINES.items():
                    for k in SEEDS:
                        o = f"{T}{a}_{l}_{k}.wav"
                        if os.path.exists(o): continue
                        n += 1
                        if b is None: s.convert(o.replace("/" + a + "_", "/" + (a[2:] or "we") + "_"), o)   # re-voice the actor's take
                        else: s({"input": x, "seed": k, **b}, o)
            print(a, n, f"takes in {time.time() - t0:.0f} s", flush=True)
    elif c in ("words", "feel"):   # latentsync16 python, processor
        import torch; torch.set_num_threads(4)
        if c == "words": import voice_take as V; K = V.Check(); look = lambda f, l: (lambda r: [r[0], r[1], r[2]])(K(f, LINES[l]))
        else:
            import voice_cam as C; from transformers import Wav2Vec2Config, Wav2Vec2Model; from safetensors.torch import load_file; E = W + "small/emo/"; w = load_file(E + "model.safetensors"); m = Wav2Vec2Model(Wav2Vec2Config.from_pretrained(E)).eval(); w = {k.replace("weight_g", "parametrizations.weight.original0").replace("weight_v", "parametrizations.weight.original1"): v for k, v in w.items()}; print(m.load_state_dict({k[9:]: v for k, v in w.items() if k.startswith("wav2vec2.")}, strict=True))
            def look(f, l):
                y = C.wav(f); y = (y - y.mean()) / np.sqrt(y.var() + 1e-7)
                with torch.no_grad(): h = m(torch.from_numpy(y).float()[None]).last_hidden_state.mean(1); h = torch.tanh(h @ w["classifier.dense.weight"].T + w["classifier.dense.bias"]); return (h @ w["classifier.out_proj.weight"].T + w["classifier.out_proj.bias"])[0].tolist()   # arousal, dominance, valence
        for a in A:
            o = f"{T}{c}_{a}.json"; J = json.load(open(o)) if os.path.exists(o) else {}
            for f in sorted(glob.glob(f"{T}{a}_v*.wav")):
                k = os.path.basename(f)[:-4]; J[k] = J[k] if k in J else look(f, k.split("_")[1])
            json.dump(J, open(o, "w")); print(c, a, len(J), [round(float(np.mean([v[i] for v in J.values()])), 3) for i in ((0, 1) if c == "words" else (0, 1, 2))], flush=True)
    elif c == "melody":   # musetalk python, processor
        import voice_prosody as M; from concurrent.futures import ProcessPoolExecutor
        F = [f for a in A for f in sorted(glob.glob(f"{T}{a}_v*.wav"))]
        with ProcessPoolExecutor(4) as ex: Z = list(ex.map(M.one, [(f, 0, None) for f in F], chunksize=4))
        o = T + "melody.json"; J = json.load(open(o)) if os.path.exists(o) else {}
        for f, z in zip(F, Z): w = wave.open(f); J[os.path.basename(f)[:-4]] = [float(x) for x in z] + [w.getnframes() / w.getframerate()]
        json.dump(J, open(o, "w")); print(len(F), "measured")
    elif c == "table":
        g = lambda p: {k: v for f in glob.glob(T + p) for k, v in json.load(open(f)).items()}; K, E, M = g("words_*.json"), g("feel_*.json"), g("melody.json"); L = list(LINES); B = np.random.default_rng(0).integers(0, len(L), (4000, len(L)))
        print("arm   n words like  min <.60 | arousal  minus q (95 %)          valence | span st  Hz  words/min | passes")
        for a in (A or sorted({k.split("_")[0] for k in K})):
            I = [(l, s) for l in L for s in SEEDS]; k = [f"{a}_{l}_{s}" for l, s in I]; q = [f"q_{l}_{s}" for l, s in I]; ok = sum(K[x][0] for x in k); e = np.array([K[x][1] for x in k]); e0 = np.mean([K[x][1] for x in q]); d = np.array([E[x][0] - E[y][0] for x, y in zip(k, q)]).reshape(len(L), -1).mean(1); b = d[B].mean(1); lo, hi = np.quantile(b, [.025, .975]); m = np.array([M[x] for x in k])
            print(f"{a:5} {len(k)} {ok:3} {e.mean():.3f} {e.min():.2f} {(e < .6).sum():3} | {np.mean([E[x][0] for x in k]):.3f} {d.mean():+.3f} ({lo:+.3f} to {hi:+.3f})  {np.mean([E[x][2] for x in k]):.3f} | {m[:, 6].mean():5.1f} {m[:, 5].mean():5.0f} {np.mean([len(LINES[l].split()) / M[x][-1] * 60 for (l, _), x in zip(I, k)]):5.0f} | {'yes' if ok >= sum(K[y][0] for y in q) - 2 and e.mean() >= e0 - .05 and (e < .6).sum() <= 2 and lo > 0 else 'no'}")

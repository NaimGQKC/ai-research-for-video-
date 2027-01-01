"""Social clip, step 1: the spoken lines.  latentsync16 python, graphics card.   voice_lines.py DIR [--takes 4]
DIR/story.json: {"scenes": [{"id": "s2", "say": "...", ...}]}; a scene with "voice" uses that finished file instead.
The voice model stays loaded for all lines (server mode of the same program, only reachable from this computer).  Per line the takes are made one by one until --takes of them have all words right and pass the likeness gate;
a take is checked while the next one is being spoken; the liveliest is kept: the pitch that moves most among takes that clearly sound like the owner (0.75) and are not much higher or lower than the rest (doc 67, the owner's blind choice).  At the end the same checker writes words.json (word_times.py).
Opening lines (English, doc 85) come out flat, and luck matters most there: 12 takes instead of 4, every second one spoken after a run-up that is cut off, and the one that stresses its words most is kept (against the person's own recordings, ref/me_move.json).
"sample": "me_hype" in the story: another sample of ref/, the excited one (doc 79).
"opening_sample": NAME: another recording of the same person, spoken excited, for the opening lines only (trial 49, doc 106); those takes are compared with that recording, in likeness and in pitch.
Every take is compared with the person whose sample is used: ref/NAME_full.wav, all their speech, if there is one.  (Until 30 December English takes were always compared with the first person of this project, so nobody else could finish a video.)
"lang": "es" in the story: Spanish from Spain (doc 72).  Sample ref/me_es.wav, made once per person by p69_make.py boot2; of the takes with all words right and at least 0.7 of the th sounds of Spain (or the best share there is) the liveliest is kept, as in English; the owner found the first voice sad (27 December).  With "sample": NAME the person's own Spanish recording is used and every take is compared with that one (doc 86).
No graphics card (LS_CPU): the light voice (voice print only, doc 103) in English (the owner picked it, one line, 29 December); in Spanish only on a laptop with under 12 GB of memory (the owner: slow, fine as the low-memory option; played faster it sounded wrong).  VOICE_LIGHT=1 or 0 forces it.
"level": "light" | "normal" | "best" in the story: 1, 4 or 8 good takes per line (light: 4 for the opening).  "voice": {"by": ...}: another voice than ours, see voice_other.py."""
import glob, os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import tv_paths
import argparse, difflib, json, os, shutil, socket, subprocess, sys, time, urllib.request, wave
R = tv_paths.REPO + "harness/"; sys.path[:0] = [R + "eval", R + "product", R + "product/social"]; D = tv_paths.WORK + "voice/"; LANG = {"en": ("English", "me_both"), "es": ("Spanish", "me_es")}
HAPPY = "请非常开心地说一句话。"   # "say a sentence very happily", word for word as in CosyVoice's own training: obeyed far better than our wording (doc 68)
def faster(f, out, text, wpm):   # plays a slow take faster, at most 1.2 times, pitch kept
    w = wave.open(f); n = w.getnframes() / w.getframerate(); w.close(); k = min(1.2, max(1., wpm / (len(text.split()) / n * 60)))
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", f, "-af", f"atempo={k:.3f}", "-ar", "24000", "-ac", "1", out], check=True, stdin=subprocess.DEVNULL); os.remove(f)
def small_memory():   # an 8 GB laptop
    import psutil; return psutil.virtual_memory().total < 12e9
class Happy:   # "mood": "happy" in the story: the owner's voice, excited, by CosyVoice3 (Apache 2.0); it speaks slowly, so each line is sped up to about 200 words a minute, at most 1.2 times, pitch kept (doc 79)
    def __init__(s, lang="en"): assert lang == "en", "excited voice: English only so far"; import voice_emote as E; s.S = E.Server(D + "models/cosyvoice3-q8_0.gguf", "cosyvoice3", "tts", "--request-option", "template_name=instruct", "--request-option", "instruct=" + HAPPY); s.me = {"voice_ref": D + "ref/me_both.wav", "reference_text": open(D + "ref/me_both.txt", encoding="utf-8").read().strip()}
    def __enter__(s): s.S.__enter__(); return s
    def __exit__(s, *a): s.S.__exit__(*a)
    def __call__(s, text, out, seed):
        s.S({"input": text, "seed": seed, **s.me}, out + ".raw.wav"); faster(out + ".raw.wav", out, text, 200)
def dies_with_me(p):   # if this program is killed or crashes, Windows ends the voice server too: left alone it keeps the graphics card
    import ctypes; from ctypes import wintypes as w
    class B(ctypes.Structure): _fields_ = [("a", ctypes.c_int64), ("b", ctypes.c_int64), ("flags", w.DWORD), ("c", ctypes.c_size_t), ("d", ctypes.c_size_t), ("e", w.DWORD), ("f", ctypes.c_size_t), ("g", w.DWORD), ("h", w.DWORD)]
    class E(ctypes.Structure): _fields_ = [("basic", B), ("io", ctypes.c_uint64 * 6), ("memory", ctypes.c_size_t * 4)]
    k = ctypes.WinDLL("kernel32"); k.CreateJobObjectW.restype = w.HANDLE; k.SetInformationJobObject.argtypes = [w.HANDLE, ctypes.c_int, ctypes.c_void_p, w.DWORD]; k.AssignProcessToJobObject.argtypes = [w.HANDLE, w.HANDLE]
    j = k.CreateJobObjectW(None, None); e = E(); e.basic.flags = 0x2000; k.SetInformationJobObject(j, 9, ctypes.byref(e), ctypes.sizeof(e)); k.AssignProcessToJobObject(j, int(p._handle)); return j   # the handle stays open as long as this program runs
class Server:
    def __init__(s, lang="en", ref=None, model=None): s.lang, s.ref = LANG[lang]; s.ref = ref or s.ref; own = D + f"models/tuned-{s.ref}.gguf"; s.light = os.environ.get("VOICE_LIGHT", "1" if os.environ.get("LS_CPU") and (lang == "en" or small_memory()) else "") == "1"; s.model = model or (own if os.path.exists(own) else D + f"models/qwen3-tts-q{4 if s.light else 6}k.gguf")   # trained once on this person (trials 41 and 43, doc 90): helps in Spanish, not in English
    def __enter__(s):
        q = socket.socket(); q.bind(("127.0.0.1", 0)); s.port = q.getsockname()[1]; q.close(); s.t = time.time()
        s.p = subprocess.Popen([D + tv_paths.exe("bin/cuda/audiocpp_server"), "--no-ui", "--host", "127.0.0.1", "--port", str(s.port), "--backend", "cpu" if os.environ.get("LS_CPU") else "cuda", "--threads", "8", "--model", s.model, "--family", "qwen3_tts", "--model-id", "me", "--task", "clon", "--mode", "streaming", "--session-option", "qwen3_tts.stream_decoder=stateful",
            "--request-option", "stream_chunk_policy=fixed", "--request-option", "stream_frames_per_event=12", *(["--request-option", "x_vector_only_mode=true"] if os.environ.get("VOICE_PRINT") or s.light else []), *([y for k in ("kv_cache_type", "speech_decoder_weight_type", "speech_encoder_weight_type", "conv_weight_type") for y in ("--session-option", f"qwen3_tts.{k}=f16")] if s.light else [])], stdin=subprocess.DEVNULL, stdout=open(D + "server.log", "w"), stderr=subprocess.STDOUT, **tv_paths.beside(D + "bin/cuda/x")); s.text = open(D + f"ref/{s.ref}.txt", encoding="utf-8").read().strip()
        s.job = tv_paths.WIN and dies_with_me(s.p)
        for _ in range(240):
            if s.p.poll() is not None: sys.exit("voice server stopped: " + open(D + "server.log", errors="replace").read()[-800:])
            try: urllib.request.urlopen(f"http://127.0.0.1:{s.port}/health", timeout=2); return s
            except OSError: time.sleep(.25)
        sys.exit("voice server did not start")
    def __exit__(s, *_): s.p.terminate(); s.p.wait(20)
    def __call__(s, text, out, seed, ref=None):   # ref: another recording for this line only
        b = json.dumps({"model": "me", "input": text, "language": s.lang, "voice_ref": D + f"ref/{ref or s.ref}.wav", "reference_text": open(D + f"ref/{ref}.txt", encoding="utf-8").read().strip() if ref else s.text, "seed": seed, "response_format": "pcm", "stream_format": "audio"}).encode()
        try: r = urllib.request.urlopen(urllib.request.Request(f"http://127.0.0.1:{s.port}/v1/audio/speech", b, {"Content-Type": "application/json"}), timeout=300)
        except urllib.error.HTTPError as e: sys.exit("voice server: " + e.read().decode()[:600])
        x = r.read(); w = wave.open(out, "wb"); w.setparams((1, 2, int(r.headers.get("X-Audio-Sample-Rate", 24000)), 0, "NONE", "")); w.writeframes(x); w.close()
RUN = "Wait, this is actually crazy. "
def cut_run(K, f, say):   # takes the run-up off, at the quietest spot before the line
    import numpy as np, word_times as X
    z = X.times(K.P, K.M, f, RUN + say); m = len(RUN.split()); w = wave.open(f); p = w.getparams(); y = np.frombuffer(w.readframes(p.nframes), np.int16).astype(float); w.close(); sr = p.framerate; h = sr // 100
    b, e = max(0, int((z[m - 1][2] - .06) * sr)), int((z[m][1] + .04) * sr); r = [(y[j:j + 2 * h] ** 2).mean() for j in range(b, max(b + 1, e - h), h)]; y = y[b + int(np.argmin(r)) * h:]; w = wave.open(f, "wb"); w.setparams(p); w.writeframes(y.round().astype(np.int16).tobytes()); w.close()
def lively(files, move=None):   # middle pitch (Hz) and pitch span (semitones) of each file, by the measure the blind test was picked with
    c = "import sys, json; sys.path.insert(0, sys.argv[1]); import voice_%s as M; from concurrent.futures import ProcessPoolExecutor as E\nif __name__ == '__main__': print(json.dumps(%s for z in E(3).map(M.one, [(f, 0, None) for f in sys.argv[2:]])]))" % (("prosody", "[[float(z[5]), float(z[6])]") if not move else ("gap", f"[[float(z[2]), sum((float(z[i]) - a) / b for i, a, b in zip((3, 6, 7), {move['mean']}, {move['sd']})) / 3]"))
    f = os.path.join(D, "lively_job.py"); open(f, "w").write(c); r = subprocess.run([tv_paths.PY, f, R + "eval", *files], capture_output=True, text=True, stdin=subprocess.DEVNULL, env=dict(os.environ, **{k + "_NUM_THREADS": "1" for k in ("OPENBLAS", "MKL", "OMP", "NUMBA")}))   # one thread per helper: six with all threads reserved 7.4 GB they never used, now 0.5 GB, same answers, same time (30 December)
    if r.returncode: sys.exit("pitch measure failed: " + r.stderr[-600:])
    return dict(zip(files, json.loads(r.stdout.splitlines()[-1])))
def pick(takes, Z, least=.75, own=None):   # takes: (likeness, file); own: middle pitch of the person's sample (a voice that is too high in every take must not pass, doc 79)
    m = sorted(Z[f][0] for _, f in takes); m = own or (m[len(m) // 2] + m[(len(m) - 1) // 2]) / 2; h = [f for l, f in takes if l >= least and abs(Z[f][0] / m - 1) < .15]; return max(h, key=lambda f: Z[f][1]) if h else max(takes)[1]   # none clearly the owner: the one most like them
sec = lambda f: (lambda w: w.getnframes() / w.getframerate())(wave.open(f))
class Later:   # a module that is loaded when it is first needed: the checker's code alone holds 0.6 GB while the voice is speaking
    def __init__(s, name): s.name = name
    def __getattr__(s, n): import importlib; return getattr(importlib.import_module(s.name), n)
class Turns:   # no graphics card (LS_CPU): the voice model and the word checker take turns in memory, never both (doc 103)
    def __init__(s, make, leave=None): s.make, s.leave, s.x = make, leave, None
    def get(s): s.x = s.x or s.make(); return s.x
    def __getattr__(s, n): return getattr(s.get(), n)
    def __call__(s, *a): return s.get()(*a)
    def stop(s):
        if s.x is not None and s.leave: s.leave(s.x)
        s.x = None; import gc; gc.collect()
    def __enter__(s): return s
    def __exit__(s, *_): s.stop()
if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("dir"); a.add_argument("--takes", type=int); a.add_argument("--offer"); a = a.parse_args(); t0 = time.time(); S = json.load(open(a.dir + "/story.json", encoding="utf-8")); level = S.get("level", "normal"); voice = S.get("voice") or {"by": "ours"}; by = voice["by"]
    if by not in ("ours", "elevenlabs", "me"): sys.exit(f"unknown voice: {by}")
    a.takes = a.takes or (int(voice.get("takes", 2)) if by == "elevenlabs" else {"light": 1, "normal": 4, "best": 8}[level]); open_takes = 4 if level == "light" else 12; lang = S.get("lang", "en"); ref = S.get("sample"); mood = S.get("mood"); st = S; S = S["scenes"]; mv = D + "ref/me_move.json"; first = set(st.get("hooks") or [S[0]["id"]]) if lang == "en" and mood != "happy" and os.path.exists(mv) and by == "ours" else set(); hot = st.get("opening_sample") if first else None; os.makedirs(a.dir + "/takes", exist_ok=True)
    for s in S:
        if s.get("voice") and not os.path.exists(f"{a.dir}/{s['id']}.wav"): shutil.copy(s["voice"], f"{a.dir}/{s['id']}.wav")
        if s.get("take") and os.path.exists(f"{a.dir}/{s['take']}") and not os.path.exists(f"{a.dir}/{s['id']}.wav"): shutil.copy(f"{a.dir}/{s['take']}", f"{a.dir}/{s['id']}.wav")   # the person chose this one by ear
    todo = [s for s in S if s.get("say") and not os.path.exists(f"{a.dir}/{s['id']}.wav")]
    offer = None
    if a.offer:   # three new ways of saying one line, for the person to choose from: nothing of the video is touched
        if by == "me": sys.exit("their own recording: nothing to choose from")
        offer = a.dir + "/offer/" + a.offer; os.makedirs(offer, exist_ok=True); rnd = len(glob.glob(offer + "/*-1.wav")) + 1
        todo = [dict(s, again=s.get("again", 0) + 100 + rnd) for s in S if s["id"] == a.offer and s.get("say")]; a.takes, open_takes = 3, 5; a.dir = offer; os.makedirs(offer + "/takes", exist_ok=True)
    if not todo: sys.exit(0)
    new = {s["id"] for s in todo}
    if by == "me":
        os.environ.setdefault("CHECK_DEV", "cpu"); import voice_take as V, voice_other as O; K = V.Check(lang); O.recording(K, voice, [s for s in S if s.get("say")], a.dir, lang); todo = []
    elif by == "elevenlabs": import voice_other as O
    from contextlib import nullcontext
    low = bool(os.environ.get("LS_CPU")) and by == "ours"; made = lambda: Happy(lang) if mood == "happy" else Server(lang, ref)
    with nullcontext() if by == "me" else O.ElevenLabs(voice, lang) if by == "elevenlabs" else Turns(lambda: made().__enter__(), lambda x: x.__exit__()) if low else made() as srv:   # the checker loads while the voice model does
        if low: os.environ.setdefault("CHECK_DEV", "cpu")   # no card: known already, and only asking for it loads 0.4 GB
        if "CHECK_DEV" not in os.environ:   # the checks run on the graphics card when there is room (trial 37, doc 87: same verdict on 397 of 398 takes, 3 to 4 times faster)
            import torch; os.environ["CHECK_DEV"] = "cuda" if torch.cuda.is_available() and torch.cuda.mem_get_info()[0] > 2.5 * 2 ** 30 else "cpu"; print("checks on", os.environ["CHECK_DEV"], flush=True)
        if low: V = Later("voice_take")
        else: import voice_take as V
        whole = D + f"ref/{ref}_full.wav"; check = lambda: V.Check(lang, whole if ref and os.path.exists(whole) else D + f"ref/{ref}.wav" if ref and (lang == "es" or not ref.startswith("me_")) else None); K = K if by == "me" else Turns(check) if low else check(); TH = {}; ear = None
        if lang == "es" and todo: A = Later("p69_accent") if low else __import__("p69_accent"); ear = Turns(lambda: A.Ear()) if low else A.Ear()
        print(f"ready {time.time() - t0:.0f} s", flush=True)
        from concurrent.futures import ThreadPoolExecutor
        near = {}; good, seen, ex = {s["id"]: [] for s in todo}, {s["id"]: 0 for s in todo}, ThreadPoolExecutor(1)
        def look(s, k, f, m):
            t = time.time()
            if s["id"] in first and k % 2 == 0: cut_run(K, f, s["say"])
            if sec(f) < .35: print(s["id"], k, "WRONG: empty", flush=True); return s["id"], None   # nothing was said: a bad take, no reason to stop (30 December)
            V.fade(f); ok, like, h = K(f, s["say"], *([D + f"ref/{hot}.wav"] if hot and s["id"] in first else []))
            if ear: q = A.places(A.letters(s["say"]), ear(V.C.wav(f)))[0]; TH[f] = sum(z[:1] in ("θ", "ð") for z in q) / len(q) if q else 1.
            print(s["id"], k, f"made {m:.1f} s, checked {time.time() - t:.1f} s, {sec(f):.2f} s long", "right" if ok else "WRONG: " + h, f"{like:.2f}", *([f"Spain {TH[f]:.2f}"] if ear else []), flush=True); ok or near.setdefault(s["id"], []).append((difflib.SequenceMatcher(None, K.N(h).split(), K.N(s["say"]).split()).ratio(), like, f, h)); return s["id"], (like, f) if ok and (like >= (.6 if sec(f) > 1.6 else .3) or by != "ours") else None   # about a second of voice says little about whose it is: the same voice gave 0.33 to 0.54
        while True:   # rounds: every line that still lacks good takes gets its next ones; the same takes are judged as one after another
            jobs = []; low and K.stop(); low and ear and ear.stop()
            for s in todo:
                i = s["id"]; n = min(a.takes - len(good[i]), max(8, a.takes + 4) - seen[i]) if i not in first else open_takes - seen[i]
                seen_to = seen[i] + n
                for k in range(seen[i] + 1, seen_to + 1): f = f"{a.dir}/takes/{i}_{k}.wav"; t = time.time(); srv((RUN if i in first and k % 2 == 0 else "") + (s.get("say_as", s["say"]) if by == "elevenlabs" else s["say"]), f, k + 1000 * s.get("again", 0), *([hot] if hot and i in first else [])); jobs.append((lambda *q: q if low else ex.submit(look, *q))(s, k, f, time.time() - t)); seen[i] = k; low and (k % 4 == 0 or k == seen_to) and srv.stop()   # the voice program holds more memory with every take, so it starts afresh after four, and for each line
            if not jobs: break
            low and srv.stop()
            for j in jobs:
                i, g = look(*j) if low else j.result()
                if g: good[i].append(g)
        if st.get("kind") == "own":   # their own script is never sent back: the take with the fewest wrong words, and the person is told to listen to that line
            sure = {}
            for i, g in good.items():
                q = sorted((x for x in near.get(i, []) if x[1] >= .6 or by != "ours"), reverse=True)
                if not g and q and q[0][0] >= .5: g.append((q[0][1], q[0][2])); sure[i] = q[0][3]; print(i, f"not sure, best of {len(q)}: heard '{q[0][3]}'", flush=True)
            json.dump(sure, open(a.dir + "/unsure.json", "w", encoding="utf-8"), ensure_ascii=False)
        if offer:
            names = []
            for k, (like, f) in enumerate(sorted(good[a.offer], reverse=True)[:3], 1):
                q = f"{offer}/{rnd}-{k}.wav"; v = float(st.get("speed") or 1); subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", f, *(["-af", f"atempo={v:.3f}"] if v != 1 else []), q], check=True, stdin=subprocess.DEVNULL); names.append(os.path.basename(q))
            if not names: sys.exit("no good take")
            json.dump(names, open(offer + "/takes.json", "w")); print(f"offered {len(names)} in {time.time() - t0:.0f} s", flush=True); sys.exit(0)
        t1 = time.time(); mine = D + f"ref/{ref or LANG[lang][1]}.wav"; Z = lively([mine] + ([D + f"ref/{hot}.wav"] if hot else []) + [f for i, g in good.items() for _, f in g if i not in first]) if (a.takes > 1 or first) and any(good.values()) else {}; Z.update(lively([f for i in first if i in good for _, f in good[i]], json.load(open(mv))) if any(good.get(i) for i in first) else {}); slow = lambda q, s: len(s['say'].split()) / sec(q[1]) * 60 <= 240   # faster than this sounds rushed
        import ending   # the last line of the video must come to rest (owner, 30 December)
        for s in todo:
            g = good[s["id"]]
            if g: g = [q for q in g if slow(q, s)] or g; g = [q for q in g if TH[q[1]] >= min(.7, max(TH[x[1]] for x in g))] if ear else g; keep = ending.calm([q[1] for q in g], s["say"]) if s is S[-1] else [q[1] for q in g]; g = [q for q in g if q[1] in keep]; f = pick(g, Z, -1 if by != "ours" else .6 if ear else .75, None if by != "ours" else Z[D + f"ref/{hot}.wav" if hot and s["id"] in first else mine][0]) if Z else g[0][1]; shutil.copy(f, f"{a.dir}/{s['id']}.wav"); print(s["id"], "kept", os.path.basename(f), *([f"{'push' if s['id'] in first else 'pitch span'} {Z[f][1]:.1f}, first take {Z[g[0][1]][1]:.1f}"] if Z else []))   # good lines stay, also when another one fails
        print(f"picked in {time.time() - t1:.0f} s", flush=True)
        if todo and not all(good.values()): sys.exit("no good take for " + ", ".join(k for k, g in good.items() if not g) + ": the lines above show what was heard; say it in other words")
    v = float(st.get("speed") or 1)
    if v != 1 and by != "me":   # a little calmer or faster, pitch kept; before the words get their times
        for i in new: f = f"{a.dir}/{i}.wav"; subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", f, "-af", f"atempo={v:.3f}", f + ".v.wav"], check=True, stdin=subprocess.DEVNULL); os.replace(f + ".v.wav", f)
    import word_times as T; q = a.dir + "/words.json"; was = json.load(open(q, encoding="utf-8")) if os.path.exists(q) else {}; out = {s["id"]: was[s["id"]] if s["id"] in was and s["id"] not in new else T.times(K.P, K.M, f"{a.dir}/{s['id']}.wav", s["say"], lang) for s in S if s.get("say")}   # lines that stay keep their times, or a cut could move by a frame and need a new face; json.dump(out, open(a.dir + "/words.json", "w", encoding="utf-8"), indent=0)
    print(f"all lines {time.time() - t0:.0f} s", flush=True)

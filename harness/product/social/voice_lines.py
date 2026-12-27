"""Social clip, step 1: the spoken lines.  latentsync16 python, graphics card.   voice_lines.py DIR [--takes 1]
DIR/story.json: {"scenes": [{"id": "s2", "say": "...", ...}]}; a scene with "voice" uses that finished file instead.
The voice model stays loaded for all lines (server mode of the same program, only reachable from this computer).  Per line the takes are made one by one until --takes of them have all words right and pass the likeness gate;
a take is checked while the next one is being spoken; the one with the middle length is kept (no very hurried or slow outlier).  At the end the same checker writes words.json (word_times.py)."""
import argparse, json, os, shutil, socket, subprocess, sys, time, urllib.request, wave
R = "C:/Users/anaim/ai-research-for-video-/harness/"; sys.path[:0] = [R + "eval", R + "product", R + "product/social"]; D = "C:/Users/anaim/ai-video-work/voice/"
class Server:
    def __enter__(s):
        q = socket.socket(); q.bind(("127.0.0.1", 0)); s.port = q.getsockname()[1]; q.close(); s.t = time.time()
        s.p = subprocess.Popen([D + "bin/cuda/audiocpp_server.exe", "--no-ui", "--host", "127.0.0.1", "--port", str(s.port), "--backend", "cuda", "--threads", "8", "--model", D + "models/qwen3-tts-q6k.gguf", "--family", "qwen3_tts", "--model-id", "me", "--task", "clon", "--mode", "streaming", "--session-option", "qwen3_tts.stream_decoder=stateful",
            "--request-option", "stream_chunk_policy=fixed", "--request-option", "stream_frames_per_event=12"], stdin=subprocess.DEVNULL, stdout=open(D + "server.log", "w"), stderr=subprocess.STDOUT); s.text = open(D + "ref/me_both.txt", encoding="utf-8").read().strip()
        for _ in range(240):
            if s.p.poll() is not None: sys.exit("voice server stopped: " + open(D + "server.log", errors="replace").read()[-800:])
            try: urllib.request.urlopen(f"http://127.0.0.1:{s.port}/health", timeout=2); return s
            except OSError: time.sleep(.25)
        sys.exit("voice server did not start")
    def __exit__(s, *_): s.p.terminate(); s.p.wait(20)
    def __call__(s, text, out, seed):
        b = json.dumps({"model": "me", "input": text, "language": "English", "voice_ref": D + "ref/me_both.wav", "reference_text": s.text, "seed": seed, "response_format": "pcm", "stream_format": "audio"}).encode()
        try: r = urllib.request.urlopen(urllib.request.Request(f"http://127.0.0.1:{s.port}/v1/audio/speech", b, {"Content-Type": "application/json"}), timeout=300)
        except urllib.error.HTTPError as e: sys.exit("voice server: " + e.read().decode()[:600])
        x = r.read(); w = wave.open(out, "wb"); w.setparams((1, 2, int(r.headers.get("X-Audio-Sample-Rate", 24000)), 0, "NONE", "")); w.writeframes(x); w.close()
sec = lambda f: (lambda w: w.getnframes() / w.getframerate())(wave.open(f))
if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("dir"); a.add_argument("--takes", type=int, default=1); a = a.parse_args(); t0 = time.time(); S = json.load(open(a.dir + "/story.json", encoding="utf-8"))["scenes"]; os.makedirs(a.dir + "/takes", exist_ok=True)
    for s in S:
        if s.get("voice") and not os.path.exists(f"{a.dir}/{s['id']}.wav"): shutil.copy(s["voice"], f"{a.dir}/{s['id']}.wav")
    todo = [s for s in S if s.get("say") and not os.path.exists(f"{a.dir}/{s['id']}.wav")]
    if not todo: sys.exit(0)
    with Server() as srv:   # the checker loads while the voice model does
        import voice_take as V; K = V.Check(); print(f"ready {time.time() - t0:.0f} s", flush=True)
        from concurrent.futures import ThreadPoolExecutor
        good, seen, ex = {s["id"]: [] for s in todo}, {s["id"]: 0 for s in todo}, ThreadPoolExecutor(1)
        def look(s, k, f, m):
            t = time.time(); V.fade(f); ok, like, h = K(f, s["say"]); print(s["id"], k, f"made {m:.1f} s, checked {time.time() - t:.1f} s, {sec(f):.2f} s long", "right" if ok else "WRONG: " + h, f"{like:.2f}", flush=True); return s["id"], (sec(f), f) if ok and like >= .6 else None
        while True:   # rounds: every line that still lacks good takes gets its next ones; the same takes are judged as one after another
            jobs = []
            for s in todo:
                i = s["id"]; n = min(a.takes - len(good[i]), 8 - seen[i])
                for k in range(seen[i] + 1, seen[i] + n + 1): f = f"{a.dir}/takes/{i}_{k}.wav"; t = time.time(); srv(s["say"], f, k); jobs.append(ex.submit(look, s, k, f, time.time() - t)); seen[i] = k
            if not jobs: break
            for j in jobs:
                i, g = j.result()
                if g: good[i].append(g)
        for s in todo:
            g = sorted(good[s["id"]])
            if g: shutil.copy(g[len(g) // 2][1], f"{a.dir}/{s['id']}.wav")   # good lines stay, also when another one fails
        if not all(good.values()): sys.exit("no good take for " + ", ".join(k for k, g in good.items() if not g) + ": the lines above show what was heard; say it in other words")
    import word_times as T; out = {s["id"]: T.times(K.P, K.M, f"{a.dir}/{s['id']}.wav", s["say"]) for s in S if s.get("say")}; json.dump(out, open(a.dir + "/words.json", "w", encoding="utf-8"), indent=0)
    print(f"all lines {time.time() - t0:.0f} s", flush=True)

"""Social clip, step 1: the spoken lines.  latentsync16 python, graphics card.   voice_lines.py DIR [--takes 1]
DIR/story.json: {"scenes": [{"id": "s2", "say": "...", ...}]}; a scene with "voice" uses that finished file instead.
The voice model stays loaded for all lines (server mode of the same program, only reachable from this computer).  Per line the takes are made one by one until --takes of them have all words right and pass the likeness gate;
the one with the middle length is kept (no very hurried or slow outlier)."""
import argparse, json, os, shutil, socket, subprocess, sys, time, urllib.request, wave
R = "C:/Users/anaim/ai-research-for-video-/harness/"; sys.path[:0] = [R + "eval", R + "product"]; D = "C:/Users/anaim/ai-video-work/voice/"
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
        for s in todo:
            good = []
            for k in range(1, 9):
                f = f"{a.dir}/takes/{s['id']}_{k}.wav"; t = time.time(); srv(s["say"], f, k); m = time.time() - t; V.fade(f); ok, like, h = K(f, s["say"])
                print(s["id"], k, f"made {m:.1f} s, checked {time.time() - t - m:.1f} s, {sec(f):.2f} s long", "right" if ok else "WRONG: " + h, f"{like:.2f}", flush=True)
                if ok and like >= .6: good.append((sec(f), f))
                if len(good) >= a.takes: break
            if not good: sys.exit("no good take for " + s["id"])
            good.sort(); shutil.copy(good[len(good) // 2][1], f"{a.dir}/{s['id']}.wav")
    print(f"all lines {time.time() - t0:.0f} s", flush=True)

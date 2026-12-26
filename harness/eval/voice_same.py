"""Trial 20 (doc 64): the owner's own lines, said by each system.  voice_same.py SYSTEM ... [--seeds 1 6]   latentsync16 python; graphics card for the voice, processor for the check.
Per line the first take with all words right is kept as same/SYSTEM_LINE.wav; no other picking. Lines and texts are private: voice/same/lines.json"""
import argparse, json, os, subprocess, sys, time
R = "C:/Users/anaim/ai-research-for-video-/harness/"; D = "C:/Users/anaim/ai-video-work/voice/"; sys.path[:0] = [R + "eval", R + "product"]
import voice_take as V
a = argparse.ArgumentParser(); a.add_argument("sys", nargs="+"); a.add_argument("--seeds", type=int, nargs=2, default=(1, 8)); a.add_argument("--lines", nargs="*"); a = a.parse_args(); L = json.load(open(D + "same/lines.json", encoding="utf-8")); K = V.Check(); M = D + "models/"
SY = dict(qwen=["qwen3_tts", "qwen3-tts-q6k.gguf", ["--language", "English", "--mode", "streaming", "--request-option", "stream_chunk_policy=fixed", "--request-option", "stream_frames_per_event=12", "--session-option", "qwen3_tts.stream_decoder=stateful"]],
    cosy=["cosyvoice3", "cosyvoice3-q8_0.gguf", ["--request-option", "template_name=zero_shot"]],
    vox=["voxcpm2", "voxcpm2-q8_0.gguf", ["--request-option", "ultimate_clone=true", "--session-option", "voxcpm2.audiovae_encoder_sample_capacity=640000"]], index=["index_tts2", "index-tts2_5-q8_0.gguf", []])
for s in a.sys:
    fam, mod, opt = SY[s]
    for n in a.lines or L:
        ref, text = L[n]; o = D + f"same/{s}_{n}.wav"
        if os.path.exists(o): continue
        for k in range(a.seeds[0], a.seeds[1] + 1):
            t = time.time(); q = D + f"same/try_{s}_{n}_{k}.wav"; c = [D + "bin/cuda/audiocpp_cli.exe", "--task", "clon", "--family", fam, "--model", M + mod, "--backend", "cuda", "--text", text, "--voice-ref", D + f"ref/{ref}.wav", "--reference-text", open(D + f"ref/{ref}.txt", encoding="utf-8").read().strip(), *opt, *(["--request-option", f"seed={k}"] if s == "cosy" else ["--seed", str(k)]), "--out", q]
            r = subprocess.run(c, stdin=subprocess.DEVNULL, capture_output=True, text=True, errors="replace", timeout=400)
            if r.returncode: sys.exit(f"{s} {n}: program stopped: " + "\n".join(x for x in (r.stdout + r.stderr).splitlines() if "ggml_cuda" not in x)[-600:])
            ok, like, h = K(q, text); print(f"{s} {n} seed {k}: {time.time() - t:.0f} s, words {'right' if ok else 'WRONG'}, like {like:.2f}", flush=True)
            if ok: V.fade(q); os.replace(q, o); break
        else: print(f"{s} {n}: NO take with all words right", flush=True)

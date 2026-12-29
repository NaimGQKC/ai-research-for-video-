"""Trial 46 (doc 97): an acted take, moved to the person's pitch and pace, then turned into their voice.   move (musetalk python) | convert (latentsync16 python)
Then: ROUND=4 p90_tune.py make now=MODEL.gguf vc0= vp=   and   ROUND=4 p90_tune.py table now vc0 vp"""
import json, os, subprocess, sys, wave
R = "C:/Users/anaim/ai-research-for-video-/harness/"; sys.path[:0] = [R + "eval", R + "product", R + "product/social"]; import voice_emote as E, tv_paths
T = E.W + "t46/"; os.makedirs(T, exist_ok=True); K = list(E.LINES); PITCH, PACE = 113, 195
if __name__ != "__main__": pass   # the helpers of the pool load this file too
elif sys.argv[1] == "move":
    import voice_prosody as G; from concurrent.futures import ProcessPoolExecutor
    F = [(i, k, f"{E.T}we_{n}_{k}.wav") for i, n in enumerate(K) for k in E.SEEDS]
    with ProcessPoolExecutor(6) as ex: Z = list(ex.map(G.one, [(f, 0, None) for _, _, f in F]))
    for (i, k, f), z in zip(F, Z):
        w = wave.open(f); sr = w.getframerate(); sec = w.getnframes() / sr; r = PITCH / z[5]; v = min(1.4, max(1.0, PACE / (len(E.LINES[K[i]].split()) / sec * 60)))
        subprocess.run([tv_paths.FFMPEG, "-y", "-v", "error", "-i", f, "-af", f"asetrate={sr * r:.0f},aresample={sr},atempo={v / r:.4f}", f"{T}moved_{i}_{k}.wav"], check=True); print(i, k, f"pitch {z[5]:.0f} Hz x {r:.2f}, pace x {v:.2f}")
else:
    with E.Server(E.D + "models/cosyvoice3-q8_0.gguf", "cosyvoice3", "vc") as s:
        for i, n in enumerate(K):
            for k in E.SEEDS: s.convert(f"{E.T}we_{n}_{k}.wav", f"{T}vc0_{i}_{k}.wav", E.D + "ref/me_lively.wav"); s.convert(f"{T}moved_{i}_{k}.wav", f"{T}vp_{i}_{k}.wav", E.D + "ref/me_lively.wav")
    print("60 converted")

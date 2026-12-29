"""How much memory do the two heavy steps need with no graphics card?  (doc 103)  latentsync16 python, ffmpeg on the PATH, nothing else heavy running.
  python cpu_mem.py voice [NAME ...]   one ~9 s line with each voice setting; the most memory the program held and asked for, and how far the sound moved from the plain setting
  python cpu_mem.py lips               16 frames (one block, one pass) of the mouth step with the graphics card hidden"""
import os, sys, json, time, wave, ctypes, subprocess
from ctypes import wintypes
import numpy as np
W = "C:/Users/anaim/ai-video-work/"; R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace("\\", "/") + "/"
TEXT = "My grandma never measured anything. Flour, water, salt, and a look on her face that said, don't ask me how much."
S = "qwen3_tts."
VOICE = dict(plain={}, saver={S + "mem_saver": "true"}, arenas={S + "talker_graph_arena_mb": "64", S + "speech_decoder_graph_arena_mb": "64", S + "speech_encoder_graph_arena_mb": "64", S + "speaker_encoder_graph_arena_mb": "64"},
             small_weights={S + "speech_decoder_weight_type": "f16", S + "speech_encoder_weight_type": "f16", S + "conv_weight_type": "f16"}, q4={}, kv16={S + "kv_cache_type": "f16"}, act16={S + "activation_type": "f16"})


class PMC(ctypes.Structure):
    _fields_ = [("cb", wintypes.DWORD), ("faults", wintypes.DWORD)] + [(n, ctypes.c_size_t) for n in ("peak_ws", "ws", "q1", "q2", "q3", "q4", "commit", "peak_commit")]


def peaks(p):   # of a finished child: Windows keeps them while the handle is open
    c = PMC(); c.cb = ctypes.sizeof(c); f = ctypes.windll.psapi.GetProcessMemoryInfo; f.argtypes = [wintypes.HANDLE, ctypes.POINTER(PMC), wintypes.DWORD]
    assert f(int(p._handle), ctypes.byref(c), c.cb); return c.peak_ws / 1e9, c.peak_commit / 1e9


def sound(f):
    w = wave.open(f); return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float)


def voice(names):
    D = W + "voice/"; O = D + "mem_cpu/"; os.makedirs(O, exist_ok=True)
    for n in names or VOICE:
        parts = n.split("+"); model = D + (f"models/tuned-{next((q[4:] for q in parts if q.startswith('ref_')), 'me_both')}.gguf" if "tuned" in parts else "models/qwen3-tts-12hz-0.6b-base-q8_0.gguf" if "b06" in parts else "models/qwen3-tts-q4k.gguf" if "q4" in parts else "models/qwen3-tts-q6k.gguf"); who = next((q[4:] for q in parts if q.startswith("ref_")), "me_both"); ref = open(D + f"ref/{who}.txt", encoding="utf-8").read().strip(); opts = {S + "stream_decoder": "stateful", **{k: v for q in parts for k, v in VOICE.get(q, {}).items()}}   # ref_NAME: another (shorter) voice sample; A+B: both settings
        c = [D + "bin/slim/audiocpp_cli.exe", "--task", "clon", "--family", "qwen3_tts", "--model", model, "--backend", "cpu", "--threads", "8", "--text", TEXT, "--voice-ref", D + f"ref/{who}.wav", "--reference-text", ref, "--language", "English",
             "--seed", "1", "--mode", "streaming", "--request-option", "stream_chunk_policy=fixed", "--request-option", "stream_frames_per_event=12", "--out", O + n + ".wav"]
        if "window" in parts: opts.pop(S + "stream_decoder")   # the sound is turned into a wave a window at a time, not with a kept history
        if "offline" in parts: i = c.index("--mode"); c[i + 1:i + 6] = ["offline"]   # not streamed: all the sound codes first, then the wave
        for k, v in opts.items(): c += ["--session-option", f"{k}={v}"]
        if "xonly" in parts: c += ["--request-option", "x_vector_only_mode=true"]   # voice print only: the sample is not read as sound codes
        t = time.time(); log = open(O + n + ".log", "w"); p = subprocess.Popen(c, stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT); e = p.wait(900); held, asked = peaks(p)
        line = f"{n:14} exit {e}  {time.time() - t:4.0f} s  most held {held:.2f} GB  most asked for {asked:.2f} GB"
        if e == 0 and who == "me_both" and os.path.exists(O + "plain.wav"):
            a, b = sound(O + n + ".wav"), sound(O + "plain.wav"); k = min(len(a), len(b)); d = a[:k] - b[:k]
            line += f"  length {len(a) / 24000:.1f} s  difference from plain {10 * np.log10((d @ d + 1e-9) / (b[:k] @ b[:k])):.0f} dB"
        print(line, flush=True)


def lips():
    D = W + "cpu_mem/"; os.makedirs(D, exist_ok=True); src = W + "ladder/big4/"
    for f, extra in (("all_in.mp4", ["-frames:v", "16", "-an", "-c:v", "libx264", "-crf", "12"]), ("all_in.wav", ["-t", "0.64"])):
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src + f, *extra, D + f], check=True, stdin=subprocess.DEVNULL)
    job = json.load(open(src + "lips.json"))[0]; [job.pop(k, None) for k in ("store", "store_at", "store_key")]
    job.update(name="soc_cpumem_all", steps=1, plan={"ts": [999], "solver": "dpm"}, video=D + "all_in.mp4", audio=D + "all_in.wav", ref_map=[min(x, 15) for x in job["ref_map"][:16]]); json.dump([job], open(D + "lips.json", "w"))
    E = dict(os.environ, PYTHONUTF8="1", PYTHONWARNINGS="ignore", LS_FACE="free", LS_CPU="1", CUDA_VISIBLE_DEVICES="-1", PYTHONPATH=W + "LatentSync16",
             LS_VAE=W + "small/vae16", LS_CONFIG="configs/unet/stage2_512.yaml", LS_CKPT="checkpoints/latentsync_unet.pt", LS_SMALL=W + "small/unet_q8.pt")
    t = time.time(); p = subprocess.Popen([sys.executable, "-u", R + "eval/profile_latentsync.py", D + "lips.json"], cwd=W + "LatentSync16", env=E, stdin=subprocess.DEVNULL, stdout=open(D + "log.txt", "w"), stderr=subprocess.STDOUT)
    e = p.wait(3600); held, asked = peaks(p)
    for l in open(D + "log.txt", errors="replace"):
        if l.startswith("PROFILE") or "Error" in l or "Traceback" in l: print(l.rstrip()[:220])
    print(f"lips on the processor: exit {e}  {time.time() - t:.0f} s  most held {held:.2f} GB  most asked for {asked:.2f} GB", flush=True)


if __name__ == "__main__":
    voice(sys.argv[2:]) if sys.argv[1] == "voice" else lips()

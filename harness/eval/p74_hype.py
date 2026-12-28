"""P74 (doc 79): an excited English sample of the owner's voice, made without a new recording.   latentsync16 python, graphics card.   p74_hype.py
The voice model copies the mood of its sample (doc 72).  Ten excited sentences that are in no test are spoken by CosyVoice3 ("very happy") and Chatterbox (strong emotion), both free to use, from the owner's samples;
of the clips with every word right and likeness 0.75 the four with the most melody, different sentences, at least 170 words a minute, become ref/me_hype.wav."""
import os, shutil, subprocess, sys, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import voice_emote as E
X = ["Okay, stop scrolling, because this is absolutely insane!", "Wait, are you serious? They did all of that in one single night?", "I could not believe my eyes, so I went back and checked it again!", "Nobody talks about this, and it drives me crazy!", "Guess what happened next? The whole street came out to watch!",
     "This is the best thing I have seen all year, and it is completely free!", "And then he looks at me and says, you have got to be kidding!", "Do not do this, I am begging you, please do not do this!", "Here is the crazy part. It worked on the very first try!", "Come on, tell me that is not the coolest thing ever!"]
D = E.D; O = D + "t31/seed/"; os.makedirs(O, exist_ok=True); F = {}
def me(r): return {"voice_ref": f"{D}ref/{r}.wav", "reference_text": open(f"{D}ref/{r}.txt", encoding="utf-8").read().strip()}
with E.Server(D + "models/cosyvoice3-q8_0.gguf", "cosyvoice3", "tts", "--request-option", "template_name=instruct", "--request-option", "instruct=" + E.SAY["ch"]) as s:
    for k, x in enumerate(X):
        for n in (1, 2): f = F[k, "c", n] = f"{O}c_{k}_{n}.wav"; os.path.exists(f) or s({"input": x, "seed": n, **me("me_both")}, f)
print("CosyVoice done", flush=True); os.makedirs(O + "t", exist_ok=True); [open(f"{O}t/{k}.txt", "w", encoding="utf-8").write(x) for k, x in enumerate(X)]
for n in (1, 2):
    d = f"{O}h{n}"
    if len(glob.glob(d + "/**/*.wav", recursive=True)) != len(X): shutil.rmtree(d, ignore_errors=True); subprocess.run([D + "bin/cuda/audiocpp_cli.exe", "--backend", "cuda", "--task", "clon", "--family", "chatterbox", "--model", D + "models/chatter_es", "--language", "en", "--seed", str(n), "--request-option", "exaggeration=0.9", "--session-option", "chatterbox.multilingual_t3=v3", "--voice-ref", D + "ref/me_lively.wav", "--batch-text-dir", O + "t", "--out-dir", d], check=True, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL)
    for k, f in enumerate(sorted(glob.glob(d + "/**/*.wav", recursive=True))): F[k, "h", n] = f
print("Chatterbox done", flush=True)
import voice_take as V, voice_lines as L; K = V.Check(); Z = L.lively(list(F.values())); P = []
for (k, a, n), f in F.items():
    ok, like, h = K(f, X[k]); w = len(X[k].split()) / L.sec(f) * 60; P.append((Z[f][1], k, a, n, ok, like, w, Z[f][0], f)); print(f"{a}{n} {k} melody {Z[f][1]:.1f} middle {Z[f][0]:.0f} Hz like {like:.2f} {w:.0f} words/min", "right" if ok else "WRONG " + h[:50], flush=True)
use = []
for p in sorted(P, reverse=True):
    if p[4] and p[5] >= .75 and p[6] >= 170 and p[1] not in [u[1] for u in use] and len(use) < 4: use.append(p)
print("sample:", [f"{p[2]}{p[3]}_{p[1]}" for p in use]); assert len(use) >= 3
B = D + "ref/me_hype.wav"; n = len(use); subprocess.run(["ffmpeg", "-y", "-v", "error", *sum([["-i", p[-1]] for p in use], []), "-filter_complex", "".join(f"[{i}]loudnorm=I=-18:TP=-2,aresample=24000,apad=pad_dur=0.2[a{i}];" for i in range(n)) + "".join(f"[a{i}]" for i in range(n)) + f"concat=n={n}:v=0:a=1", "-ar", "24000", "-ac", "1", B], check=True, stdin=subprocess.DEVNULL)
open(B[:-3] + "txt", "w", encoding="utf-8").write(" ".join(X[p[1]] for p in use)); print("written", L.sec(B), "s")

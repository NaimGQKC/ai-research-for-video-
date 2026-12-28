"""Trial 33 (doc 79): a voice that speaks like the owner's real recordings, not one that acts.   latentsync16 python.
p76_natural.py make ARM..  (graphics card)    |    p76_natural.py pick ARM..   (musetalk python, processor)      takes: voice/t33/ARM_LINE_N.wav"""
import json, os, subprocess, sys
R = "C:/Users/anaim/ai-research-for-video-/harness/"; sys.path[:0] = [R + "eval", R + "product", R + "product/social"]; W = "C:/Users/anaim/ai-video-work/"; T = W + "voice/t33/"; os.makedirs(T, exist_ok=True)
SAY = dict(a="So people used to order their house from a catalog. Like, an actual house. And it showed up by train.", b="You'd pick one you liked, and Sears would ship you the whole thing, in over thirty thousand pieces.", c="Every piece of wood was cut and numbered, like furniture in a box. And then you'd build it yourself, with your friends.",
           d="They sold more than seventy thousand of these. But then the records got destroyed. So you could be living in one right now, and you'd have no idea.", e="So go check your beams for numbers. And if you know someone with an old house, send them this.")
REF = dict(nb="me_both", nl="me_lively"); N = 6
def make(arms):
    from concurrent.futures import ThreadPoolExecutor; import voice_lines as V; import voice_take as C; K = None; out = json.load(open(T + "said.json")) if os.path.exists(T + "said.json") else {}
    for a in arms:
        with V.Server("en", REF[a]) as s, ThreadPoolExecutor(1) as ex:
            K = K or C.Check("en"); J = []
            def look(k, f, t): C.fade(f); ok, like, h = K(f, t); return k, ok, float(like), h
            for l, t in SAY.items():
                for n in range(N): f = f"{T}{a}_{l}_{n}.wav"; s(t, f, 3300 + n); J.append(ex.submit(look, f"{a}_{l}_{n}", f, t))
            for j in J: k, ok, like, h = j.result(); out[k] = [ok, like]; print(k, "right" if ok else "WRONG: " + h[:70], f"{like:.2f}", flush=True)
    json.dump(out, open(T + "said.json", "w"))
def pick(arms):
    import wave; import numpy as np; import voice_prosody as M; from concurrent.futures import ProcessPoolExecutor as E; S = json.load(open(T + "said.json")); F = [k for k in S if k.split("_")[0] in arms]
    with E(4) as ex: Z = dict(zip(F, ex.map(M.one, [(T + k + ".wav", 0, None) for k in F], chunksize=4)))
    for a in arms:
        P = []
        for l, t in SAY.items():
            C = []
            for n in range(N):
                k = f"{a}_{l}_{n}"; w = wave.open(T + k + ".wav"); wpm = len(t.split()) / (w.getnframes() / w.getframerate()) * 60; z = Z[k]; hz, span, pause = z[5], z[6], z[2]; ok, like = S[k]; C.append((sum([not ok, like < .75, not 100 <= hz <= 125, pause >= 6, wpm < 190]), abs(span - 12.5), k, ok, like, hz, span, pause, wpm))
            C.sort(); P.append(C[0]); print(l, *[f"[{c[0]} missed: {c[5]:.0f} Hz span {c[6]:.1f} pauses {c[7]:.0f} % {c[8]:.0f} wpm like {c[4]:.2f}]" for c in C[:3]], C[0][2])
        print(a, "kept takes inside all limits:", sum(p[0] == 0 for p in P), "of 5, mean span", round(float(np.mean([p[6] for p in P])), 1), flush=True); json.dump({p[2].split("_")[1]: p[2] for p in P}, open(T + f"pick_{a}.json", "w"))
if __name__ == "__main__": globals()[sys.argv[1]](sys.argv[2:])

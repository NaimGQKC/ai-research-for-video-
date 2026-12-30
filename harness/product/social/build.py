"""Social clip, step 4: the edit.  musetalk python, processor only.   build.py DIR time [HOOK]   |   build.py DIR OUT.mp4 [HOOK]
"time" needs the voice, words.json and plan.json, not the lips: it writes tl.json and mix.wav, so that overlay.mjs can draw text and graphics (ov.mkv) while the graphics card still works on the lips.  The second form cuts the pictures, lays ov.mkv over them and writes the finished file in one go.
HOOK: story["hooks"] = ["a", "a2", ...] lists opening lines that replace each other; the one named here is used, the others are left out (default: the first).
DIR/story.json: scenes (spoken lines) and shots: {"at": [line, word number], "show": "face" | "voice" | "lips" | "laptop" | "rows" | "pic" | "art" | "split" (picture above, face below), "zoom": [from, to], "sfx": ["thud", "boom", "pop", "whoosh"] or [], ...}"""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import tv_paths
import bed
import json, os, subprocess, sys, wave
import cv2, numpy as np
D, MODE = sys.argv[1:3]; DRAW = MODE != "time"; W = tv_paths.WORK; ST = json.load(open(D + "/story.json", encoding="utf-8")); WT = json.load(open(D + "/words.json", encoding="utf-8")); FPS, SR, OW, OH = 25, 48000, 1080, 1920; LEAD, TAIL = .12, ST.get("tail", .10); rng = np.random.default_rng(3); FF = "ffmpeg"
HK = ST.get("hooks", []); PICK = sys.argv[3] if len(sys.argv) > 3 else (HK or [None])[0]; assert not HK or PICK in HK; TAG = f"_{PICK}" if HK else ""; no = set(HK) - {PICK}; ST["scenes"] = [s for s in ST["scenes"] if s["id"] not in no]; ST["shots"] = [h for h in ST["shots"] if h["at"][0] not in no]
FACE = ("face", "split")
def sound(f): return np.frombuffer(subprocess.run([FF, "-v", "error", "-i", f, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], check=True, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE).stdout, np.float32).copy()
def lev(x, q): n = SR // 20; return np.quantile(np.sqrt((x[:len(x) // n * n].reshape(-1, n) ** 2).mean(1) + 1e-12), q)
PLAN = json.load(open(D + "/plan.json")) if os.path.exists(D + "/plan.json") else {}   # written by lips.py
ST.setdefault("clips", {}).update({l: dict(file=f"{D}/{l}_face.mp4", source=f"{D}/{l}_in.mp4", **{"from": v["a"]}) for l, v in PLAN.items()}); FIRST = next(iter(PLAN), None) or next((h["at"][0] for h in ST["shots"] if h["show"] in FACE), None)
ST.setdefault("marks", W + f"seam/dump/{ST.get('person', 'me45f')}.npz"); ST.setdefault("room", W + "voice/ref/vid24.wav"); ST.setdefault("sample", W + "voice/ref/me_both.wav")
# --- timeline: every line starts on a frame, 0.12 s after its scene does (the lip clips are made with the same lead)
t = 0; LN = {}
for s in ST["scenes"]:
    x = sound(f"{D}/{s['id']}.wav"); x *= 10 ** (-17 / 20) / lev(x, .95); n = int(np.ceil((LEAD + len(x) / SR + s.get("tail", TAIL)) * FPS)); LN[s["id"]] = dict(f0=t, n=n, x=x); t += n
N = t; print(f"{N / FPS:.2f} s, {N} frames")
SH = ST["shots"]
at = lambda q: LN[q[0]]["f0"] / FPS + LEAD + WT[q[0]][q[1]][1]
for h in SH: l, k = h["at"]; h["f0"] = LN[l]["f0"] if k == 0 else LN[l]["f0"] + int(round((LEAD + WT[l][k][1] - .04) * FPS)); h["line"] = l
for a, b in zip(SH, SH[1:] + [dict(f0=N)]): a["f1"] = b["f0"]; assert a["f1"] > a["f0"], a
for h in SH:   # the lip clip that covers this shot, and where the shot starts in it
    o = h["f0"] - LN[h["line"]]["f0"]; c = [(l, x["c0"] - x["s0"]) for l, v in PLAN.items() for x in v.get("parts", [dict(line=v.get("line", l), s0=v.get("s0", 0), s1=v.get("s0", 0) + v["need"], c0=0)]) if h["show"] in FACE and x["line"] == h["line"] and x["s0"] <= o and o + h["f1"] - h["f0"] <= x["s1"]]
    h.setdefault("clip", c[0][0] if c else h["line"] if h["show"] in FACE and not PLAN else FIRST); assert h["show"] not in FACE or h["clip"] in ST["clips"], ("no lip clip covers", h); h["off"] = o + (c[0][1] if c else 0)
# --- sound: the lines, their hiss carried through every hole (bed.py), a few soft effects
for q in ST.get("voice_fx", []):   # a few words in another pitch, or through an ffmpeg filter, as a joke or a quote; only where no face is on screen
    v, a, b = LN[q["line"]]["x"], *(int(WT[q["line"]][q[k]][j] * SR) for k, j in (("from", 1), ("to", 2))); b = min(b, len(v)); r = q.get("pitch", 1); sg = subprocess.run([FF, "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", q.get("filter") or f"asetrate={int(SR * r)},aresample={SR},atempo={1 / r:.5f}", "-f", "f32le", "-"], input=v[a:b].tobytes(), stdout=subprocess.PIPE, check=True).stdout
    y = np.zeros(b - a, np.float32); z = np.frombuffer(sg, np.float32)[:b - a]; y[:len(z)] = z; m = SR // 100; w = np.ones(b - a, np.float32); w[:m] = np.linspace(0, 1, m); w[-m:] = w[:m][::-1]; v[a:b] = v[a:b] * (1 - w) + y * w
    f = LN[q["line"]]["f0"] + LEAD * FPS; assert not any(h["show"] in FACE and h["f0"] < f + b / SR * FPS and h["f1"] > f + a / SR * FPS for h in SH), "voice_fx over a face"
mix = np.zeros(N * SR // FPS, np.float32)
for v in LN.values(): a = int((v["f0"] / FPS + LEAD) * SR); b = min(a + len(v["x"]), len(mix)); mix[a:b] += v["x"][:b - a]
mix, _ = bed.bed(mix, [v["x"] for v in LN.values()], SR, rng)   # one unbroken background: the voice's own hiss, also in the fades at a sentence's edges
def put(x, at, db): i = max(0, int(at * SR)); x = x[:len(mix) - i]; mix[i:i + len(x)] += (x / np.abs(x).max() * 10 ** (db / 20)).astype(np.float32)
def whoosh(d=.34):
    m = int(d * SR); u = np.linspace(0, 1, m); x = rng.standard_normal(m); y = np.zeros(m); s1 = s2 = 0.
    for i in range(m): f = 2 * np.sin(np.pi * (300 + 2600 * np.sin(np.pi * u[i])) / SR); s1 += f * s2; s2 += f * (x[i] - s1 - .9 * s2); y[i] = s2
    return y * np.sin(np.pi * u) ** 2
def tick(): u = np.arange(int(.05 * SR)) / SR; return np.sin(2 * np.pi * (1500 * u - 9000 * u * u)) * np.exp(-u * 90)
def thud(): u = np.arange(int(.28 * SR)) / SR; return np.sin(2 * np.pi * (50 * u + 40 / 18 * (1 - np.exp(-18 * u)))) * np.exp(-u * 13) * np.minimum(1, u / .004)
def boom(): u = np.arange(int(1.3 * SR)) / SR; x = np.cumsum(rng.standard_normal(len(u))); x -= np.convolve(x, np.ones(900) / 900, "same"); return (x / np.abs(x).max() + 1.1 * np.sin(2 * np.pi * (34 * u + 6 * (1 - np.exp(-9 * u))))) * np.exp(-u * 3.6) * np.minimum(1, u / .003)
def key(): m = int(.022 * SR); return rng.standard_normal(m) * np.exp(-np.arange(m) / SR * rng.uniform(260, 420))
def click(): return np.concatenate([key(), np.zeros(int(.05 * SR), np.float32), key() * .6])
def bell(): u = np.arange(int(.7 * SR)) / SR; return sum(np.sin(2 * np.pi * f * u) * np.exp(-u * d) * k for f, d, k in ((880, 7, 1), (1318.5, 9, .7), (2637, 16, .25))) * np.minimum(1, u / .003)
def buzz(): u = np.arange(int(.40 * SR)) / SR; return np.sign(np.sin(2 * np.pi * 88 * u)) * (np.sin(2 * np.pi * 176 * u) * .5 + .5) * np.minimum(1, u / .02) * np.minimum(1, (.40 - u) / .05)
def ring(): u = np.arange(int(.62 * SR)) / SR; return (np.sin(2 * np.pi * 440 * u) + np.sin(2 * np.pi * 554.4 * u) + .5 * np.sin(2 * np.pi * 1108.7 * u)) * (.6 + .4 * np.sin(2 * np.pi * 17 * u)) * np.minimum(1, u / .01) * np.minimum(1, (.62 - u) / .08)
def swipe(): m = int(.13 * SR); x = np.convolve(rng.standard_normal(m), [.25, .5, .25], "same"); return x * np.sin(np.pi * np.linspace(0, 1, m)) ** 2   # a marker or a pen on paper
def pop(): u = np.arange(int(.09 * SR)) / SR; return np.sin(2 * np.pi * (420 * u + 2600 * u * u)) * np.exp(-u * 45) * np.minimum(1, u / .002)
FX = dict(thud=(thud, -17), boom=(boom, -9), pop=(pop, -19)); turn = 0   # the same whoosh at every cut is the best known mark of a template: three lengths in turn, at every second change of picture kind only, or what the shot asks for
for p, h in zip([None] + SH, SH):
    fx = h.get("sfx"); auto = fx is None and p and h["show"] != p["show"]; turn += bool(auto)
    if (auto and turn % 2) or "whoosh" in (fx or []): d = (.24, .46, .34)[turn // 2 % 3]; put(whoosh(d), h["f0"] / FPS - d / 2, -22)
    [put(FX[x][0](), h["f0"] / FPS + .04, FX[x][1]) for x in fx or [] if x in FX]
def letters(h, M, end):   # the time of every letter of a typed text: a word is written while it is said, with a hand that is not quite even
    T, k = [], 0; r = np.random.default_rng(5); W_ = h["text"].replace("\n", " \n ").split(" "); W_ = [w for w in W_ if w]; n = sum(w != "\n" for w in W_); assert len(M) == n, ("one spoken word for each written word", n, len(M))
    for w in W_:
        if w == "\n": T.pop(); T.append(T[-1] + .05); continue
        a = max(M[k] - .08, T[-1] + .03 if T else 0); b = min(M[k] + .10 + .045 * len(w), (M[k + 1] - .1) if k + 1 < n else end - .68); k += 1; c = np.linspace(a, max(b, a + .028 * len(w)), len(w) + 1) + r.uniform(-.010, .010, len(w) + 1); T += sorted(float(x) for x in c)
    return T[:-1]
for h in SH:   # what an acted scene does, and the sounds of it (scenes.js draws it)
    M = [at(q) for q in h.get("mark", [])]; a, b = h["f0"] / FPS, h["f1"] / FPS; k = h.get("art")
    if k in ("search", "note"): h["ch"] = letters(h, M, b - (.5 if k == "search" else -.35)); h["sent"] = max(h["ch"][-1] + .15, b - .35); [put(key(), x, -29 + rng.uniform(-3, 2)) for x in h["ch"]]; k == "search" and put(click(), h["sent"], -21)
    if k == "chat":
        q = 0
        for x in h["lines"]: put(pop() if x["me"] else bell(), M[q] - .06, -23 if x["me"] else -22); x["me"] and [put(key(), y + .03, -31) for y in M[q + 1:q + x["n"]]]; q += x["n"]
    if k == "paper": put(thud(), a + .10, -22); [put(swipe(), x - .03, -33) for x in M[::2]]
    if k == "calendar":
        n = 1 if h.get("ring") is not None else h["n"]; z = min(M[0] + (1.6 if n > 7 else 1.1), b - .3); h["ev"] = [float(x) for x in (np.linspace(M[0], max(z, M[0] + .2), n) if n > 1 else [M[0]])]; [put(swipe(), x, -30) for x in h["ev"][::max(1, n // 12)]]
    if k == "clock": h["ev"] = [max(a + .3, M[0] - 1.3), max(M[0] + .3, min(M[-1] + .05, b - .35))]; [put(tick(), x, -29) for x in np.arange(h["ev"][0], h["ev"][1], .09)]   # it starts to run before the number is said and stops on its unit; put(thud(), h["ev"][1], -20)
    if k == "tag": put(whoosh(.3), a - .05, -26); "was" in h and put(swipe(), M[0] - .22, -25); put(thud(), M[0], -15)
    if k == "todo": [put(swipe(), x, -27) for x in M]
    if k == "email": h["ch"] = letters(h, M, b); h["sent"] = max(h["ch"][-1] + .20, b - .40); [put(key(), x, -29 + rng.uniform(-3, 2)) for x in h["ch"]]; put(click(), h["sent"], -21); put(whoosh(.40), h["sent"] + .08, -22)
    if k == "notice": put(buzz(), M[-2], -23); put(bell(), M[-2], -21); [put(tick(), x, -27) for x in M[:-2]]
    if k == "listing": [put(tick(), x, -28) for x in np.arange(M[1], M[2], .055)]; put(thud(), M[2], -15)
    if k == "call": yes = M[1] if len(M) > 1 else b; [put(ring(), x, -25) for x in np.arange(a - .15, yes - .4, 1.0)]; yes < b and put(click(), yes, -20)
    if h["show"] == "face" and h.get("punch") and h["f0"] + 12 <= at(h["punch"]) * FPS <= h["f1"] - 12: put(thud(), at(h["punch"]) - .04, -20)
WS = [dict(line=l, i=i, w=w, a=LN[l]["f0"] / FPS + LEAD + a, b=LN[l]["f0"] / FPS + LEAD + b) for l in LN for i, (w, a, b) in enumerate(WT[l])]
ck = {tuple(x) for x in ST.get("strike", [])}; hot = {tuple(x) for x in ST.get("hot", [])}
for w in WS:
    w["strike"], w["hot"] = (w["line"], w["i"]) in ck, (w["line"], w["i"]) in hot
for w in WS:
    if w["strike"] and not any(v["strike"] and v["line"] == w["line"] and v["i"] == w["i"] + 1 for v in WS): put(tick(), w["b"], -20)
if DRAW: mix = None
def level():
  w = wave.open(D + f"/mix_raw{TAG}.wav", "wb"); w.setparams((1, 2, SR, 0, "NONE", "")); w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
  q = json.loads("{" + subprocess.run([FF, "-hide_banner", "-i", D + f"/mix_raw{TAG}.wav", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True, stdin=subprocess.DEVNULL).stderr.rsplit("{", 1)[1].split("}")[0] + "}")
  g = min(-14 - float(q["input_i"]), 12); subprocess.run([FF, "-y", "-v", "error", "-i", D + f"/mix_raw{TAG}.wav", "-af", f"volume={g:.2f}dB,alimiter=limit=0.84:level=0:attack=2:release=60", "-ar", str(SR), "-c:a", "pcm_s16le", D + f"/mix{TAG}.wav"], check=True, stdin=subprocess.DEVNULL); print("loudness", q["input_i"], "peak", q["input_tp"], f"gain {g:.1f} dB")
if not DRAW: level()
# --- pictures
LM = np.load(ST["marks"])["real_lm"].astype(float)
def frames(f): c = cv2.VideoCapture(f); o = []; [o.append(c.read()[1]) for _ in range(int(c.get(7)))]; assert o, f; return o
CL = {}
def clip(n):   # while only the timeline is made there are no lip clips yet: their length is known from the plan
    c = ST["clips"][n]
    if n not in CL: CL[n] = (frames(c["file"]) if DRAW else [None] * (PLAN[n]["need"] if n in PLAN else int(cv2.VideoCapture(c["file"]).get(7))), LM[c["from"]:], frames(c["source"]) if DRAW and c.get("source") else None)
    return CL[n]
def smooth(x, k=25): p = np.pad(x, ((k // 2, k // 2), (0, 0)), "edge"); return np.stack([np.convolve(p[:, j], np.ones(k) / k, "valid") for j in range(x.shape[1])], 1)
def crop(f, cx, cy, w, ow, oh, ax=.5, ay=.5, sharp=.35):
    h = w * oh / ow; H, W0 = f.shape[:2]; x = np.clip(cx - ax * w, 0, W0 - w); y = np.clip(cy - ay * h, 0, H - h); M = np.array([[ow / w, 0, -x * ow / w], [0, oh / h, -y * oh / h]]); o = cv2.warpAffine(f, M, (ow, oh), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    if sharp: o = cv2.addWeighted(o, 1 + sharp, cv2.GaussianBlur(o, (0, 0), 2.2), -sharp, 0)
    return o, (x, y, ow / w)
def dim(f, k=.42): s = cv2.resize(f, (108, 192), interpolation=cv2.INTER_AREA); s = cv2.GaussianBlur(s, (0, 0), 7); return (cv2.resize(s, (OW, OH), interpolation=cv2.INTER_CUBIC) * k + np.array([16, 10, 8]) * (1 - k) * .6).clip(0, 255).astype(np.uint8)
pkk = lambda x, m: [float(v) for v in (lambda q: q / q.max())(np.abs(x[:len(x) // m * m]).reshape(m, -1).max(1))]
ease = lambda u: 1 - (1 - np.clip(u, 0, 1)) ** 3
enc = subprocess.Popen([FF, "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{OW}x{OH}", "-r", str(FPS), "-i", "-", "-i", D + f"/ov{TAG}.mkv", "-i", D + f"/mix{TAG}.wav", "-filter_complex", "[0][1]overlay=format=auto,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[v]", "-map", "[v]", "-map", "2:a", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-frames:v", str(N), MODE], stdin=subprocess.PIPE) if DRAW else None; info = []
BLACK = bytes(OW * OH * 3)
def out(o): enc.stdin.write(o if isinstance(o, bytes) else o.tobytes())
for h in SH:
    n = h["f1"] - h["f0"]; k = h["show"]; off = h["off"]; ex = {}
    if k == "face":
        F, L, _ = clip(h["clip"]); C = smooth(L[:len(F), 30]); z0, z1 = h.get("zoom", [1, 1.04]); pz = int(round((at(h["punch"]) - .04) * FPS)) - h["f0"] if h.get("punch") else None; pz = pz if pz and 12 <= pz <= n - 12 else None   # a step closer on the word that turns the story; never a flash
        for i in range(n if DRAW else 0):
            j = min(off + i, len(F) - 1); u = i / max(1, n - 1); z = (z0 + (z1 - z0) * u + (.15 if pz is not None and i >= pz else 0)) * (1 + .035 * (1 - ease(i / 5)) * (h["f0"] > 0)); out(crop(F[j], *C[j], 720 / z, OW, OH, ay=.44)[0])
    elif k == "split":
        F, L, _ = clip(h["clip"]); C = smooth(L[:len(F), 30]); z0, z1 = h.get("zoom", [1, 1.05]); top = np.zeros((OH // 2, OW, 3), np.uint8)
        for i in range(n if DRAW else 0): j = min(off + i, len(F) - 1); z = z0 + (z1 - z0) * i / max(1, n - 1); out(np.vstack([top, crop(F[j], *C[j], 720 / z, OW, OH // 2, ay=.52)[0]]))
        ex["m"] = [at(q) for q in h.get("mark", [])]
    elif k == "lips":
        F, L, S = clip(h["clip"]); a, st = h.get("start", 10), h.get("hold", 2); m = smooth(L[:len(F), 48:68].mean(1), 9); ex["box"], ex["num"] = [], []
        for i in range(n):
            j = min(a + i // st, len(F) - 1); w = h.get("width", 430); p = []; H0, W0 = 1280, 720; g = OW / w; x, y = np.clip(m[j][0] - w / 2, 0, W0 - w), np.clip(m[j][1] - w * 4 / 9, 0, H0 - w * 8 / 9)
            for src in (S, F) if DRAW else (): o, (x, y, g) = crop(src[j], *m[j], w, OW, OH // 2, sharp=.5); p.append(o)
            b = L[j, 48:68]; ex["box"].append([float(v) for v in ((b[:, 0].min() - x) * g, (b[:, 1].min() - y) * g, (b[:, 0].max() - x) * g, (b[:, 1].max() - y) * g)]); ex["num"].append(j + 1); DRAW and out(np.vstack(p))
    else:
        if k in ("pic", "art"): [out(BLACK) for _ in range(n if DRAW else 0)]; ex["m"] = [at(q) for q in h.get("mark", [])]; info.append({**{x: h[x] for x in h if x != "at"}, **ex}); continue   # drawn whole by overlay.html
        F, L, _ = clip(h["clip"]); R = h.get("screen")
        for i in range(n if DRAW else 0):
            o = dim(F[min(20 + i, len(F) - 1)])
            if R: x, y, w0, h0 = R; j = min(i, len(F) - 1); s = cv2.resize(F[j], (w0, int(w0 * F[j].shape[0] / F[j].shape[1])), interpolation=cv2.INTER_AREA); s = s[:h0]; o[y:y + s.shape[0], x:x + w0] = s
            out(o)
        if k == "voice":
            v = LN[h["line"]]["x"]; e = int(((h["f1"] - LN[h["line"]]["f0"]) / FPS - LEAD) * SR); ex["real"], ex["copy"] = pkk(sound(ST["sample"]), 150), pkk(v[:e], 60); ex["t0"] = LEAD; ex["t1"] = e / SR + LEAD
        if k == "rows":
            ex["rows"] = [dict(t=r["t"], v=r["v"], good=r.get("good", 0), a=at(r["at"]), b=at(r["say"]), p=pkk(sound(r["wave"]) if r.get("wave") else LN[r["at"][0]]["x"], 46)) for r in ST["rows"]]
    info.append({**{x: h[x] for x in h if x != "at"}, **ex})
if DRAW:
    enc.stdin.close(); assert enc.wait() == 0; got = int(subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", MODE], capture_output=True, text=True).stdout.strip().strip(",")); assert got == N, (got, N); import mark; mark.mark(MODE); print("finished", N, "frames", MODE); sys.exit(0)
env = np.sqrt((mix[:N * (SR // FPS)].reshape(N, -1) ** 2).mean(1)); env = np.clip(env / np.quantile(env, .97), 0, 1).round(3).tolist()
def own_bg():   # one frame of the person's own clip, far out of focus: stands behind every card that has no photo; made once per person
    who = ST.get("person", "me45f"); f = W + f"store/{who}_bg.jpg"
    if not os.path.exists(f):
        os.makedirs(W + "store", exist_ok=True); x = cv2.VideoCapture(str(np.load(ST["marks"])["video"])).read()[1]; h, w = x.shape[:2]; k = min(w, h * 9 // 16); x = cv2.resize(x[:, (w - k) // 2:(w + k) // 2], (270, 480), interpolation=cv2.INTER_AREA); cv2.imwrite(f, cv2.GaussianBlur(x, (0, 0), 11))
    return {"own_bg": f}
json.dump(dict(n=N, fps=FPS, amp=env, images=own_bg() | ST.get("images", {}), words=WS, shots=info, facts=ST.get("facts", []), lang=ST.get("lang", "en")), open(D + f"/tl{TAG}.json", "w")); print("timeline", N, "frames;", [(h["show"], h["f0"], h["f1"]) for h in SH])

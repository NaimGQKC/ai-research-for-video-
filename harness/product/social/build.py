"""Social clip, step 4: the edit.  musetalk python, processor only.   build.py DIR      (after voice_lines.py, word_times.py and the lips of the face lines)
DIR/story.json: scenes (spoken lines) and shots: {"at": [line, word number], "show": "face" | "voice" | "lips" | "laptop" | "rows" | "pic" | "art", "zoom": [from, to], ...}
Writes base.mp4 (pictures without text), mix.wav, tl.json; overlay.mjs draws the text and graphics on top and writes the finished file."""
import json, os, subprocess, sys, wave
import cv2, numpy as np
D = sys.argv[1]; W = "C:/Users/anaim/ai-video-work/"; ST = json.load(open(D + "/story.json", encoding="utf-8")); WT = json.load(open(D + "/words.json", encoding="utf-8")); FPS, SR, OW, OH = 25, 48000, 1080, 1920; LEAD, TAIL = .12, ST.get("tail", .10); rng = np.random.default_rng(3); FF = "ffmpeg"
def sound(f): return np.frombuffer(subprocess.run([FF, "-v", "error", "-i", f, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], check=True, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE).stdout, np.float32).copy()
def lev(x, q): n = SR // 20; return np.quantile(np.sqrt((x[:len(x) // n * n].reshape(-1, n) ** 2).mean(1) + 1e-12), q)
PLAN = json.load(open(D + "/plan.json")) if os.path.exists(D + "/plan.json") else {}   # written by lips.py
ST.setdefault("clips", {}).update({l: dict(file=f"{D}/{l}_face.mp4", source=f"{D}/{l}_in.mp4", **{"from": v["a"]}) for l, v in PLAN.items()}); FIRST = next(iter(PLAN), None) or next((h["at"][0] for h in ST["shots"] if h["show"] == "face"), None)
ST.setdefault("marks", W + f"seam/dump/{ST.get('person', 'me45')}.npz"); ST.setdefault("room", W + "voice/ref/vid24.wav"); ST.setdefault("sample", W + "voice/ref/me_both.wav")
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
    o = h["f0"] - LN[h["line"]]["f0"]; c = [(l, x["c0"] - x["s0"]) for l, v in PLAN.items() for x in v.get("parts", [dict(line=v.get("line", l), s0=v.get("s0", 0), s1=v.get("s0", 0) + v["need"], c0=0)]) if h["show"] == "face" and x["line"] == h["line"] and x["s0"] <= o and o + h["f1"] - h["f0"] <= x["s1"]]
    h.setdefault("clip", c[0][0] if c else h["line"] if h["show"] == "face" and not PLAN else FIRST); assert h["show"] != "face" or h["clip"] in ST["clips"], ("no lip clip covers", h); h["off"] = o + (c[0][1] if c else 0)
# --- sound: the lines, the street's own noise in the gaps, a few soft effects
for q in ST.get("voice_fx", []):   # a few words in another pitch, or through an ffmpeg filter, as a joke or a quote; only where no face is on screen
    v, a, b = LN[q["line"]]["x"], *(int(WT[q["line"]][q[k]][j] * SR) for k, j in (("from", 1), ("to", 2))); b = min(b, len(v)); r = q.get("pitch", 1); sg = subprocess.run([FF, "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", q.get("filter") or f"asetrate={int(SR * r)},aresample={SR},atempo={1 / r:.5f}", "-f", "f32le", "-"], input=v[a:b].tobytes(), stdout=subprocess.PIPE, check=True).stdout
    y = np.zeros(b - a, np.float32); z = np.frombuffer(sg, np.float32)[:b - a]; y[:len(z)] = z; m = SR // 100; w = np.ones(b - a, np.float32); w[:m] = np.linspace(0, 1, m); w[-m:] = w[:m][::-1]; v[a:b] = v[a:b] * (1 - w) + y * w
    f = LN[q["line"]]["f0"] + LEAD * FPS; assert not any(h["show"] == "face" and h["f0"] < f + b / SR * FPS and h["f1"] > f + a / SR * FPS for h in SH), "voice_fx over a face"
mix = np.zeros(N * SR // FPS, np.float32); gap = np.ones_like(mix)
for v in LN.values(): a = int((v["f0"] / FPS + LEAD) * SR); b = min(a + len(v["x"]), len(mix)); mix[a:b] += v["x"][:b - a]; gap[a:b] = 0
r = sound(ST["room"]); n = 2048; F = r[:len(r) // n * n].reshape(-1, n) * np.hanning(n); e = (F ** 2).mean(1); A = np.abs(np.fft.rfft(F[e < np.quantile(e, .06)], axis=1)).mean(0); z = rng.standard_normal(len(mix) + n).astype(np.float32); tone = np.zeros(len(mix) + 2 * n, np.float32)
for i in range(0, len(mix), n // 2): tone[i:i + n] += np.fft.irfft(np.fft.rfft(z[i:i + n] if len(z[i:i + n]) == n else rng.standard_normal(n)) * A).astype(np.float32) * np.hanning(n).astype(np.float32)
ln = np.median([lev(v["x"], .04) for v in LN.values()]); tone = tone[:len(mix)] * (ln / (tone[:len(mix)].std() + 1e-9)); k = int(.03 * SR); gap = np.convolve(gap, np.ones(k) / k, "same"); mix += tone * gap
def put(x, at, db): i = max(0, int(at * SR)); x = x[:len(mix) - i]; mix[i:i + len(x)] += (x / np.abs(x).max() * 10 ** (db / 20)).astype(np.float32)
def whoosh(d=.34):
    m = int(d * SR); u = np.linspace(0, 1, m); x = rng.standard_normal(m); y = np.zeros(m); s1 = s2 = 0.
    for i in range(m): f = 2 * np.sin(np.pi * (300 + 2600 * np.sin(np.pi * u[i])) / SR); s1 += f * s2; s2 += f * (x[i] - s1 - .9 * s2); y[i] = s2
    return y * np.sin(np.pi * u) ** 2
def tick(): u = np.arange(int(.05 * SR)) / SR; return np.sin(2 * np.pi * (1500 * u - 9000 * u * u)) * np.exp(-u * 90)
def thud(): u = np.arange(int(.28 * SR)) / SR; return np.sin(2 * np.pi * (50 * u + 40 / 18 * (1 - np.exp(-18 * u)))) * np.exp(-u * 13) * np.minimum(1, u / .004)
for p, h in zip([None] + SH, SH):
    if p and (h["show"] != p["show"]): put(whoosh(), h["f0"] / FPS - .17, -21); put(thud(), h["f0"] / FPS, -17)
WS = [dict(line=l, i=i, w=w, a=LN[l]["f0"] / FPS + LEAD + a, b=LN[l]["f0"] / FPS + LEAD + b) for l in LN for i, (w, a, b) in enumerate(WT[l])]
ck = {tuple(x) for x in ST.get("strike", [])}; hot = {tuple(x) for x in ST.get("hot", [])}
for w in WS:
    w["strike"], w["hot"] = (w["line"], w["i"]) in ck, (w["line"], w["i"]) in hot
for w in WS:
    if w["strike"] and not any(v["strike"] and v["line"] == w["line"] and v["i"] == w["i"] + 1 for v in WS): put(tick(), w["b"], -20)
w = wave.open(D + "/mix_raw.wav", "wb"); w.setparams((1, 2, SR, 0, "NONE", "")); w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
q = json.loads("{" + subprocess.run([FF, "-hide_banner", "-i", D + "/mix_raw.wav", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True, stdin=subprocess.DEVNULL).stderr.rsplit("{", 1)[1].split("}")[0] + "}")
g = min(-14 - float(q["input_i"]), 12); subprocess.run([FF, "-y", "-v", "error", "-i", D + "/mix_raw.wav", "-af", f"volume={g:.2f}dB,alimiter=limit=0.84:level=0:attack=2:release=60", "-ar", str(SR), "-c:a", "pcm_s16le", D + "/mix.wav"], check=True, stdin=subprocess.DEVNULL); print("loudness", q["input_i"], "peak", q["input_tp"], f"gain {g:.1f} dB")
# --- pictures
LM = np.load(ST["marks"])["real_lm"].astype(float)
def frames(f): c = cv2.VideoCapture(f); o = []; [o.append(c.read()[1]) for _ in range(int(c.get(7)))]; assert o, f; return o
CL = {}
def clip(n):
    if n not in CL: c = ST["clips"][n]; CL[n] = (frames(c["file"]), LM[c["from"]:], frames(c["source"]) if c.get("source") else None)
    return CL[n]
def smooth(x, k=25): p = np.pad(x, ((k // 2, k // 2), (0, 0)), "edge"); return np.stack([np.convolve(p[:, j], np.ones(k) / k, "valid") for j in range(x.shape[1])], 1)
def crop(f, cx, cy, w, ow, oh, ax=.5, ay=.5, sharp=.35):
    h = w * oh / ow; H, W0 = f.shape[:2]; x = np.clip(cx - ax * w, 0, W0 - w); y = np.clip(cy - ay * h, 0, H - h); M = np.array([[ow / w, 0, -x * ow / w], [0, oh / h, -y * oh / h]]); o = cv2.warpAffine(f, M, (ow, oh), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    if sharp: o = cv2.addWeighted(o, 1 + sharp, cv2.GaussianBlur(o, (0, 0), 2.2), -sharp, 0)
    return o, (x, y, ow / w)
def dim(f, k=.42): s = cv2.resize(f, (108, 192), interpolation=cv2.INTER_AREA); s = cv2.GaussianBlur(s, (0, 0), 7); return (cv2.resize(s, (OW, OH), interpolation=cv2.INTER_CUBIC) * k + np.array([16, 10, 8]) * (1 - k) * .6).clip(0, 255).astype(np.uint8)
pkk = lambda x, m: [float(v) for v in (lambda q: q / q.max())(np.abs(x[:len(x) // m * m]).reshape(m, -1).max(1))]
ease = lambda u: 1 - (1 - np.clip(u, 0, 1)) ** 3
enc = subprocess.Popen([FF, "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{OW}x{OH}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "10", "-pix_fmt", "yuv420p", D + "/base.mp4"], stdin=subprocess.PIPE); info = []
for h in SH:
    n = h["f1"] - h["f0"]; k = h["show"]; off = h["off"]; ex = {}
    if k == "face":
        F, L, _ = clip(h["clip"]); C = smooth(L[:len(F), 30]); z0, z1 = h.get("zoom", [1, 1.04])
        for i in range(n):
            j = min(off + i, len(F) - 1); u = i / max(1, n - 1); z = (z0 + (z1 - z0) * u) * (1 + .035 * (1 - ease(i / 5)) * (h["f0"] > 0)); enc.stdin.write(crop(F[j], *C[j], 720 / z, OW, OH, ay=.44)[0].tobytes())
    elif k == "lips":
        F, L, S = clip(h["clip"]); a, st = h.get("start", 10), h.get("hold", 2); m = smooth(L[:len(F), 48:68].mean(1), 9); ex["box"], ex["num"] = [], []
        for i in range(n):
            j = min(a + i // st, len(F) - 1); w = h.get("width", 430); p = []
            for src in (S, F): o, (x, y, g) = crop(src[j], *m[j], w, OW, OH // 2, sharp=.5); p.append(o)
            b = L[j, 48:68]; ex["box"].append([float(v) for v in ((b[:, 0].min() - x) * g, (b[:, 1].min() - y) * g, (b[:, 0].max() - x) * g, (b[:, 1].max() - y) * g)]); ex["num"].append(j + 1); o = np.vstack(p); enc.stdin.write(o.tobytes())
    else:
        if k in ("pic", "art"): enc.stdin.write(bytes(OW * OH * 3) * n); ex["m"] = [at(q) for q in h.get("mark", [])]; info.append({**{x: h[x] for x in h if x != "at"}, **ex}); continue   # drawn whole by overlay.html
        F, L, _ = clip(h["clip"]); R = h.get("screen")
        for i in range(n):
            o = dim(F[min(20 + i, len(F) - 1)])
            if R: x, y, w0, h0 = R; j = min(i, len(F) - 1); s = cv2.resize(F[j], (w0, int(w0 * F[j].shape[0] / F[j].shape[1])), interpolation=cv2.INTER_AREA); s = s[:h0]; o[y:y + s.shape[0], x:x + w0] = s
            enc.stdin.write(o.tobytes())
        if k == "voice":
            v = LN[h["line"]]["x"]; e = int(((h["f1"] - LN[h["line"]]["f0"]) / FPS - LEAD) * SR); ex["real"], ex["copy"] = pkk(sound(ST["sample"]), 150), pkk(v[:e], 60); ex["t0"] = LEAD; ex["t1"] = e / SR + LEAD
        if k == "rows":
            ex["rows"] = [dict(t=r["t"], v=r["v"], good=r.get("good", 0), a=at(r["at"]), b=at(r["say"]), p=pkk(sound(r["wave"]) if r.get("wave") else LN[r["at"][0]]["x"], 46)) for r in ST["rows"]]
    info.append({**{x: h[x] for x in h if x != "at"}, **ex})
enc.stdin.close(); assert enc.wait() == 0
env = np.sqrt((mix[:N * (SR // FPS)].reshape(N, -1) ** 2).mean(1)); env = np.clip(env / np.quantile(env, .97), 0, 1).round(3).tolist()
json.dump(dict(n=N, fps=FPS, amp=env, images=ST.get("images", {}), words=WS, shots=info, facts=ST.get("facts", [])), open(D + "/tl.json", "w")); print("base", N, "frames;", [(h["show"], h["f0"], h["f1"]) for h in SH])

"""Social clip, step 3: the lips of the lines that show the face.  musetalk python.   lips.py plan DIR   |   lips.py paste DIR LINE   |   redo DIR CLIP OFF FRAMES X Y SEED, splice DIR (both for fix.py)      (the drawing itself: harness/eval/profile_latentsync.py on DIR/lips.json)
plan: only the stretches of a line where the face is on screen are drawn (words.json is needed when a cut falls inside a line); clip names: "e" from the start of line e, "e-37" from its frame 37.
plan: chooses for every face clip the calmest stretch of the person's footage that is not used yet (or story["from"][clip]) and cuts it to a length that wastes no frames: the lip model works in blocks of 16 whose borders move by 8, and adds 2 frames."""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import tv_paths
import json, os, subprocess, sys
R = tv_paths.REPO + "harness/"; sys.path[:0] = [R + "product/seam", R + "product", R + "eval"]
import cv2, numpy as np
import p32_render as p
def lag(x, y):   # shift of x against y in ms, from their cross-correlation
    n = 1 << int(np.ceil(np.log2(len(x) + len(y)))); c = np.fft.irfft(np.fft.rfft(x, n) * np.conj(np.fft.rfft(y, n)), n); k = int(c.argmax()); return (k - n if k > n // 2 else k) / 16
def voice16(l): return np.frombuffer(subprocess.run([p.FF, "-v", "error", "-i", f"{D}/{l}.wav", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
STORE = os.environ.get("LS_STORE", "1") == "1"   # P72: keep per person what does not depend on the words (doc 78); LS_STORE=0 turns it off
cmd, D = sys.argv[1:3]; ST = json.load(open(D + "/story.json", encoding="utf-8")) if cmd != "learn" else {"person": D}; TS = {"1": [999], "2": [999, 500], "3": [999, 500, 24], "4": [999, 645, 343, 24]}[os.environ.get("LS_PASSES") or str(ST.get("passes") or "") or ("4" if ST.get("level") == "best" and not os.environ.get("LS_CPU") else "2")]   # 2 passes and smoothing everywhere since 30 December: blind, the owner saw no difference to 4 on six people (doc 103); "best" with a graphics card keeps 4.  The owner would post 1 pass too, but saw 2 fix something on the lips and finds it worth the time (29 Dec, doc 103)
z = np.load(f"{p.DUMP}/{ST.get('person', 'me45f')}.npz"); LM = z["real_lm"].astype(float); N = len(LM); AF = "loudnorm=I=-16:TP=-1.5,adelay=120:all=1,apad=whole_dur={d}"
OPEN = (lambda G: np.linalg.norm(G[:, 13:16] - G[:, [19, 18, 17]], axis=2).mean(1) / np.linalg.norm(G[:, 0] - G[:, 6], axis=1))(LM[:, 48:68])
def examples(a, b): al = np.where(OPEN >= np.quantile(OPEN, .8))[0]; return [(lambda f: int(f[np.argmin(abs(f - k))]) - a)(al[abs(al - k) >= 15]) for k in range(a, b)]   # the example frame of a frame is chosen from the whole footage, so it is the same in every video
def job(a, n, v, s, ref, name, **k): return dict(steps=len(TS), plan={"ts": TS, "solver": "dpm"}, guidance=1.5, seq_cfg=True, vae_slicing=True, frames=16, cache_face=True, mask_paste=True, faces_only=True, ref_once=True, fast_save=True, cut_decode=True, video=v, audio=s, ref_map=ref, windows="shift", name=name, **k)
def keeps(a): return dict(store=f"{p.W}store/{ST.get('person', 'me45f')}.pt", store_at=a, store_key=f"v2 512 seed1247 low3b {z['video']} {os.path.getsize(str(z['video']))}")
def calm(c, n, room=1.15):   # start of the calmest stretch; a stretch that earlier videos already stored wins if it is at most 15 % more restless (doc 87)
    f = f"{p.W}store/{ST.get('person', 'me45f')}.pt"
    if not STORE or not os.path.exists(f): return int(np.argmin(c))
    import torch; m = np.zeros(N); m[[int(k[2:]) for k in torch.load(f, map_location="cpu", weights_only=True)["d"] if k[:2] == "m:" and int(k[2:]) < N]] = 1; have = np.convolve(m, np.ones(n) / n, "valid"); ok = np.flatnonzero(c <= c.min() * room); return int(min(ok, key=lambda i: (-round(have[i], 2), c[i])))
dur = lambda f: float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)
if cmd == "learn":   # lips.py learn PERSON: once, when a person's clip arrives: everything about it that no video changes goes into their store, so already their first video gets the shorter time; then profile_latentsync.py on the printed file (doc 87)
    n = (N + 10) // 16 * 16 - 10; q = f"{p.W}store/{D}_learn"; subprocess.run([p.FF, "-y", "-v", "error", "-f", "lavfi", "-i", "anullsrc=r=16000:cl=mono", "-t", f"{n / 25}", q + ".wav"], check=True)
    subprocess.run([p.FF, "-y", "-v", "error", "-i", str(z["video"]), "-vf", f"select=between(n\\,0\\,{n - 1}),setpts=N/25/TB", "-an", "-r", "25", "-c:v", "libx264", "-crf", "8", "-pix_fmt", "yuv420p", q + ".mp4"], check=True); ref = [min(max(x, 0), n - 1) for x in examples(0, n)]; json.dump([job(0, n, q + ".mp4", q + ".wav", ref, "learn_" + D, first_dump="learn", **keeps(0))], open(q + ".json", "w")); print(q + ".json")
elif cmd == "plan":
    tail = {s["id"]: s.get("tail", ST.get("tail", .1)) for s in ST["scenes"]}; WT = json.load(open(D + "/words.json", encoding="utf-8")) if any(h["at"][1] for h in ST["shots"]) else {}; full = {l: int(np.ceil((.12 + dur(f"{D}/{l}.wav") + tail[l]) * 25)) for l in tail}; SEG = {}; run = None
    at = lambda h: int(round((.12 + WT[h["at"][0]][h["at"][1]][1] - .04) * 25)) if h["at"][1] else 0   # the same frame as in build.py
    for h, nx in zip(ST["shots"], ST["shots"][1:] + [None]):
        l = h["at"][0]; s0 = at(h); s1 = at(nx) if nx and nx["at"][0] == l else full[l]
        if h["show"] not in ("face", "split"): run = None; continue
        if run and SEG[run]["line"] == l and SEG[run]["s1"] == s0: SEG[run]["s1"] = s1
        else: run = l if s0 == 0 else f"{l}-{s0}"; SEG[run] = dict(line=l, s0=s0, s1=s1)
    w = np.linalg.norm(LM[:, 0] - LM[:, 16], axis=1); nose = LM[:, 30]; yaw = (nose[:, 0] - LM[:, 0, 0]) / (LM[:, 16, 0] - LM[:, 0, 0])
    mv = np.r_[0, np.linalg.norm(np.diff(nose, axis=0), axis=1)] / w * 100; cost = mv + 12 * np.clip(abs(yaw - .45) - .06, 0, None); used = np.zeros(N, bool); out, plan = [], {}
    if os.path.exists(D + "/plan_old.json"):   # one line was changed: faces that are already drawn stay, only the rest is drawn, on footage no other part uses
        for c, v in json.load(open(D + "/plan_old.json")).items():
            hit = [l for l, g in SEG.items() if any(x["line"] == g["line"] and x["s0"] <= g["s0"] and g["s1"] <= x["s1"] for x in v["parts"])]
            if hit: plan[c] = v; used[v["a"]:v["a"] + v["n"]] = True; [SEG.pop(l) for l in hit]
        print("kept", {c: [x["line"] for x in v["parts"]] for c, v in plan.items()}, "to draw", list(SEG))
    need = {l: g["s1"] - g["s0"] for l, g in SEG.items()}
    parts = {l: [dict(line=g["line"], s0=g["s0"], s1=g["s1"], c0=0)] for l, g in SEG.items()}
    if SEG and (os.path.exists(D + "/plan_old.json") or ST.get("one_take", True) and len(SEG) > 1):   # all face parts behind each other on one unbroken stretch of footage: fewer leftover frames, one start
        ps, c0 = [], 0
        for l, g in SEG.items(): ps.append(dict(line=g["line"], s0=g["s0"], s1=g["s1"], c0=c0)); c0 += g["s1"] - g["s0"]
        k = "all" if not os.path.exists(D + "/plan_old.json") else next(f"fix{i}" for i in range(1, 99) if not os.path.exists(f"{D}/fix{i}_face.mp4")); parts = {k: ps}; need = {k: c0}
    for l in sorted(parts, key=lambda l: -need[l]):   # the longest clip chooses first
        n = -(-(need[l] + 10) // 16) * 16 - 10; q = parts[l][0]; pre = min(q["s0"], n - need[l]); q["s0"] -= pre; need[l] += pre; [x.update(c0=x["c0"] + pre) for x in parts[l][1:]]; c = np.convolve(cost, np.ones(n) / n, "valid"); u = np.convolve(used, np.ones(n), "valid") > .5; a = ST.get("from", {}).get(l); cc = np.where(u | (np.arange(len(u)) % 16 > 0 if STORE else False), 1e9, c); a = calm(cc, n) if a is None else a; b = a + n; assert b <= N and (l in ST.get("from", {}) or not u[a]), "not enough footage"
        used[a:b] = True; v, s = f"{D}/{l}_in.mp4", f"{D}/{l}_in.wav"; buf = np.zeros(n * 640, np.float32)   # 16 kHz, 640 samples a frame
        for i, x in enumerate(parts[l]):
            e = n if i == len(parts[l]) - 1 else parts[l][i + 1]["c0"]; y = np.frombuffer(subprocess.run([p.FF, "-v", "error", "-i", f"{D}/{x['line']}.wav", "-af", AF.format(d=(x["s0"] + n) / 25), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)[x["s0"] * 640:][:(e - x["c0"]) * 640]; buf[x["c0"] * 640:][:len(y)] = y; w = np.r_[np.zeros(1920), voice16(x["line"])][x["s0"] * 640:][:len(y)]; assert abs(lag(y, w)) < 10, f"sound of {l} is {lag(y, w):.0f} ms off the voice"   # a sync score of the face clip cannot see this: it carries the same sound
        subprocess.run([p.FF, "-y", "-v", "error", "-f", "f32le", "-ar", "16000", "-ac", "1", "-i", "-", s], input=buf.tobytes(), check=True)
        subprocess.run([p.FF, "-y", "-v", "error", "-i", str(z["video"]), "-vf", f"select=between(n\\,{a}\\,{b - 1}),setpts=N/25/TB", "-an", "-r", "25", "-c:v", "libx264", "-crf", "8", "-pix_fmt", "yuv420p", v], check=True); assert int(cv2.VideoCapture(v).get(7)) == n
        L = LM[a:b, 48:68]; g = np.linalg.norm(L[:, 13:16] - L[:, [19, 18, 17]], axis=2).mean(1) / np.linalg.norm(L[:, 0] - L[:, 6], axis=1); ok = np.where(g >= np.quantile(g, .8))[0]; far = lambda k: (lambda f: int(f[np.argmin(abs(f - k))]) if len(f) else int(ok[np.argmax(abs(ok - k))]))(ok[abs(ok - k) >= 15]); ref = [far(k) for k in range(n)]; keep = {}
        if STORE:   # only near the ends, where it lies outside this piece, the piece's own choice stays
            fix = examples(a, b); ref = [x if 0 <= x < n else y for x, y in zip(fix, ref)]; keep = keeps(a)
        plan[l] = dict(parts=parts[l], a=a, n=n, need=need[l]); out.append(job(a, n, v, s, ref, f"soc_{os.path.basename(D)}_{l}", **keep)); print(l, "frames", a, "to", b, "needed", need[l], f"calm {cost[a:b].mean():.2f}")
    out.sort(key=lambda c: -len(c["ref_map"])); json.dump(out, open(D + "/lips.json", "w")); json.dump(plan, open(D + "/plan.json", "w")); os.path.exists(D + "/plan_old.json") and os.remove(D + "/plan_old.json")
elif cmd == "redo":   # fix.py: draw FRAMES frames of clip CLIP again, from its frame OFF, with another random start; its frames X..Y are then replaced
    l = sys.argv[3]; off, m, x, y, seed = map(int, sys.argv[4:9]); PL = json.load(open(D + "/plan.json")); a = PL[l]["a"] + off; name = f"redo{seed - 1247}"; v, s = f"{D}/{name}_in.mp4", f"{D}/{name}_in.wav"
    subprocess.run([p.FF, "-y", "-v", "error", "-i", str(z["video"]), "-vf", f"select=between(n\\,{a}\\,{a + m - 1}),setpts=N/25/TB", "-an", "-r", "25", "-c:v", "libx264", "-crf", "8", "-pix_fmt", "yuv420p", v], check=True)
    subprocess.run([p.FF, "-y", "-v", "error", "-i", f"{D}/{l}_in.wav", "-af", f"atrim=start_sample={off * 640}:end_sample={(off + m) * 640},asetpts=N/SR/TB,apad=whole_len={m * 640}", s], check=True)
    G = OPEN[a:a + m]; ok = np.where(G >= np.quantile(G, .8))[0]; far = lambda k: (lambda f: int(f[np.argmin(abs(f - k))]) if len(f) else int(ok[np.argmax(abs(ok - k))]))(ok[abs(ok - k) >= 15]); ref = [far(k) for k in range(m)]
    if STORE: ref = [i if 0 <= i < m else j for i, j in zip(examples(a, a + m), ref)]
    C = [c for c in json.load(open(D + "/lips.json")) if not c["name"].endswith("_" + name)]; C.append(job(a, m, v, s, ref, f"soc_{os.path.basename(D)}_{name}", seed=seed)); json.dump(C, open(D + "/lips.json", "w"))
    PL[name] = dict(parts=[], a=a, n=m, need=m, into=l, at=off, x=x, y=y); json.dump(PL, open(D + "/plan.json", "w")); os.path.exists(f"{D}/{name}_face.mp4") and os.remove(f"{D}/{name}_face.mp4")
elif cmd == "splice":   # the redrawn frames go into their clip, eased over 4 frames at both ends; the clip as it was is kept beside it
    import shutil
    def frames(f):   # the stored pixels as they are (brightness and colour planes): going through screen colours and back darkens the whole clip a little each time
        c = cv2.VideoCapture(f); w, h = int(c.get(3)), int(c.get(4)); c.release()
        x = subprocess.run([p.FF, "-v", "error", "-i", f, "-f", "rawvideo", "-pix_fmt", "yuv420p", "-"], check=True, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE).stdout
        return np.frombuffer(x, np.uint8).reshape(-1, w * h * 3 // 2).copy(), w, h
    PL = json.load(open(D + "/plan.json")); C = json.load(open(D + "/lips.json"))
    for name, P in [(k, v) for k, v in PL.items() if "into" in v]:
        l, off, x, y = P["into"], P["at"], P["x"], P["y"]; (A, w0, H), (B, _, _) = frames(f"{D}/{l}_face.mp4"), frames(f"{D}/{name}_face.mp4"); assert len(A) >= y and len(B) >= y - off, (name, len(A), len(B))
        shutil.copy(f"{D}/{l}_face.mp4", f"{D}/{l}_face_before_{name}.mp4")
        for i in range(x, y):
            w = min(1, (i - x + 1) / 4 if x else 1, (y - i) / 4 if y < len(A) else 1); A[i] = np.round(B[i - off] * w + A[i] * (1 - w)).astype(np.uint8)
        subprocess.run([p.FF, "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "yuv420p", "-s", f"{w0}x{H}", "-r", "25", "-i", "-", "-i", f"{D}/{l}_in.wav", "-c:v", "libx264", "-crf", "12", "-threads", "2", "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "48000", "-shortest", f"{D}/{l}_face.mp4"], input=A.tobytes(), check=True)
        del PL[name]; C = [c for c in C if not c["name"].endswith("_" + name)]; print("patched", l, "frames", x, "to", y)
    json.dump(PL, open(D + "/plan.json", "w")); json.dump(C, open(D + "/lips.json", "w"))
else:
    l = sys.argv[3]; P = json.load(open(D + "/plan.json"))[l]; r = np.load(p.W + f"runs/soc_{os.path.basename(D)}_{l}/raw.npz"); F, M = r["faces"], r["mats"]; n = P["need"]; assert len(F) >= n; F = F[:n]; import fast_paste, few_frames, itertools, ruined; H, w0 = next(few_frames.film_bgr(f"{D}/{l}_in.mp4", 1)).shape[:2]
    J = [c for c in json.load(open(D + "/lips.json")) if c["name"] == f"soc_{os.path.basename(D)}_{l}"]
    bad = ruined.pictures(F)   # rubbish instead of a mouth is never shown: what was saved for this person is worked out again, and the second try of run.py draws the clip anew
    if bad: J and J[0].get("store") and ruined.forget(J[0]["store"]); sys.exit(f"the mouth came out ruined in {len(bad)} of {n} pictures, first {bad[0]}")
    if os.environ.get("LS_STEADY", "1") == "1" and J and ST.get("smooth", J[0]["steps"] <= 2):   # 2 passes twitch more than 4 (30 clips); with this smoothing the owner saw no difference to 4 on 6 people, order hidden (30 Dec, doc 103)
        import importlib.util; q = importlib.util.spec_from_file_location("steady_pictures", R + "product/steady.py"); S = importlib.util.module_from_spec(q); q.loader.exec_module(S); F = S.steady(F[:n]); print("smoothed", l, n)   # product/seam has another steady.py
    helper = lambda f, *x: subprocess.run([tv_paths.LIPS_PY, R + "product/" + f, *x], check=True, env=dict(os.environ, PYTHONPATH=R + "product")); RAW = p.W + f"runs/soc_{os.path.basename(D)}_{l}/raw.npz"
    if os.environ.get("LS_GRAIN", "1") == "1":   # the drawing wipes stubble and pores smooth; the filmed grain below the lip goes back on (doc 103)
        q = f"{D}/{l}_grain"; np.save(q + "_in.npy", F); F = None; helper("stubble.py", f"{D}/{l}_in.mp4", q + "_in.npy", RAW, str(n), q + ".npy"); F = np.load(q + ".npy"); os.remove(q + "_in.npy"); os.remove(q + ".npy")
    import occluders; keep = None   # a microphone, hair or a hand in front of the mouth stays as filmed; the drawing model, shown the mouth from another moment, would rub it out
    if os.path.exists(occluders.MODEL):
        q = f"{D}/{l}_keep.npy"; helper("occluders.py", f"{D}/{l}_in.mp4", RAW, str(n), q); keep = np.load(q)
    else: print("objects in front of the face are not kept: missing", occluders.MODEL)
    def pasted(size=12, lm=z["real_lm"][P["a"]:P["a"] + n]):   # a few pictures at a time: a whole clip of them takes 2.8 MB a picture, several times over (30 December)
        film = few_frames.film_bgr(f"{D}/{l}_in.mp4", n)
        for a in range(0, n, size):
            s = slice(a, a + size); src = list(itertools.islice(film, len(F[s]))); V = fast_paste.paste(src, F[s], M[s], lm[s], p.REGION, p.face_only)
            yield from V if keep is None else occluders.put_back(V, src, M[s], keep[s], lm[s, 48:60])
    p.write(f"{D}/{l}_face.mp4", pasted(), (w0, H), f"{D}/{l}_in.wav", 14); print("face clip", l, n)

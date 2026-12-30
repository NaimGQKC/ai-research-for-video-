"""Trial 49 (doc 106, experiment 1): does a real excited recording of the person make their copy more excited?
voice_mood.py make SAMPLE.. | table SAMPLE.. | blind SAMPLE SAMPLE        takes: voice/t49/SAMPLE_LINE_SEED.wav        the app's normal voice, one change: the sample"""
import os, sys; H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/"; sys.path[:0] = [H + "eval", H + "product", H + "product/social"]
import json, secrets, subprocess, wave, numpy as np, tv_paths, voice_emote as E, voice_lines as X
D = tv_paths.WORK + "voice/"; T = D + "t49/"; SEEDS = (1, 2, 3); LINES = dict(list(E.LINES.items())[:10]); os.makedirs(T, exist_ok=True)
if __name__ == "__main__":
    c, A = sys.argv[1], sys.argv[2:]
    if c == "make":
        for a in A:
            with X.Server("en", a) as s:
                for l, say in LINES.items():
                    for q in SEEDS: f = f"{T}{a}_{l}_{q}.wav"; os.path.exists(f) or s(say, f, q)
            print(a, "made", flush=True)
    elif c == "table":
        import voice_take as V; K = V.Check("en"); O = json.load(open(T + "table.json")) if os.path.exists(T + "table.json") else {}
        for a in A:
            f = {f"{l}_{q}": f"{T}{a}_{l}_{q}.wav" for l in LINES for q in SEEDS}; own = D + f"ref/{a}.wav"; Z = X.lively([own, *f.values()]); r = {k: K(p, LINES[k.rsplit('_', 1)[0]])[:2] for k, p in f.items()}
            O[a] = {k: dict(file=p, right=bool(r[k][0]), like=float(r[k][1]), pitch=Z[p][0], span=Z[p][1], wpm=len(LINES[k.rsplit('_', 1)[0]].split()) / X.sec(p) * 60) for k, p in f.items()}; g = lambda n: np.mean([v[n] for v in O[a].values()])
            print(f"{a}: right {sum(v['right'] for v in O[a].values())} of {len(f)}, likeness {g('like'):.3f}, middle pitch {g('pitch'):.0f} Hz (sample {Z[own][0]:.0f}), span {g('span'):.1f} (sample {Z[own][1]:.1f}), words a minute {g('wpm'):.0f}", flush=True); json.dump(O, open(T + "table.json", "w"))
    elif c == "blind":   # first take of each line that passes, in both arms; shortest lines first until 3 pairs; order drawn by lot, key kept apart
        O = json.load(open(T + "table.json")); ok = lambda a, l: next((O[a][f"{l}_{q}"]["file"] for q in SEEDS if O[a][f"{l}_{q}"]["right"] and O[a][f"{l}_{q}"]["wpm"] <= 240), None); P = sorted(((ok(A[0], l), ok(A[1], l), l) for l in LINES if ok(A[0], l) and ok(A[1], l)), key=lambda p: X.sec(p[0]) + X.sec(p[1])); key, lst, t = [], [], 0.
        P = [p for p in P if min(X.sec(p[0]), X.sec(p[1])) >= 2][:3]; sr = 24000; out = []
        for n, (x, y, l) in enumerate(P, 1):
            o = [(A[0], x), (A[1], y)]; secrets.randbelow(2) and o.reverse(); key.append(dict(pair=n, line=l, first=o[0][0], second=o[1][0]))
            for k, (_, f) in enumerate(o):
                z = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-af", "loudnorm=I=-16:TP=-1.5", "-ar", str(sr), "-ac", "1", "-f", "s16le", "-"], capture_output=True, check=True, stdin=subprocess.DEVNULL).stdout, np.int16); lst.append((t, t + len(z) / sr, f"{n}{'ab'[k]}")); out += [z, np.zeros(int(.6 * sr), np.int16)]; t += len(z) / sr + .6
        w = wave.open(T + "blind.wav", "wb"); w.setparams((1, 2, sr, 0, "NONE", "")); w.writeframes(np.concatenate(out).tobytes()); w.close(); json.dump(key, open(T + "KEY_private.json", "w")); s = lambda v: f"0:{int(v // 60):02d}:{v % 60:05.2f}"
        open(T + "blind.ass", "w").write("[Script Info]\nPlayResX: 720\nPlayResY: 720\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, Alignment\nStyle: a,Arial,260,&H00FFFFFF,5\n[Events]\nFormat: Start, End, Style, Text\n" + "".join(f"Dialogue: {s(b)},{s(e + .5)},a,{x}\n" for b, e, x in lst)); print(f"{len(P)} pairs, {t:.0f} s")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"color=black:s=720x720:r=25:d={t:.2f}", "-i", "blind.wav", "-vf", "ass=blind.ass", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", "excited_test.mp4"], cwd=T, check=True, stdin=subprocess.DEVNULL)

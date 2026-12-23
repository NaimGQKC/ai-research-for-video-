"""P35 (CPU): videos for scoring (mix, auto) and the blind pairs mix against ls.  python p35_render.py ID...   |   python p35_render.py list"""
import json, os, random, sys
import cv2, numpy as np
import p32_render as p
from lab import load, mouth_box
OUT, BLIND = p.W + "p35/vid", p.W + "review/p35_mix"
def pick():   # all 16 footage windows without en_sudha, one clip each; a clip not shown in P32 is preferred within a window
    rng = random.Random(43); seen = {i for _, i, _, _ in p.pick()}; win = {}
    for i in p.ids():
        if "sudha" in i: continue
        z = np.load(f"{p.DUMP}/{i}.npz"); win.setdefault((str(z["video"]), int(z["start"])), []).append(i)
    o = [rng.choice(sorted([i for i in v if i not in seen] or v)) for _, v in sorted(win.items())]; rng.shuffle(o); return [(n, i, *rng.sample(["mix", "ls"], 2), i in seen) for n, i in enumerate(o, 1)]
if __name__ == "__main__":
    if sys.argv[1] == "list": print(json.dumps([[n, i, "seen in P32" if s else "new to the rater"] for n, i, _, _, s in pick()])); sys.exit()
    os.makedirs(OUT, exist_ok=True); os.makedirs(BLIND, exist_ok=True); P = {i: (n, a, b) for n, i, a, b, _ in pick()}
    for i in sys.argv[1:]:
        D = load(p.DUMP, i); n = len(D["res"]); V = {"mix": p.render_ls(D, i, "p35_mix"), "ls": p.render_ls(D, i)}; H, w0 = D["frames"][0].shape[:2]; h = int(round(H * 640 / w0 / 2) * 2); wav = p.W + f"p32/in/{i}.wav"
        p.write(f"{OUT}/mix_{i}.mp4", (cv2.resize(x, (640, h), interpolation=cv2.INTER_AREA) for x in V["mix"]), (640, h), wav, 14)
        if i in P:
            m, *o = P[i]; lm = np.median(D["real_lm"], axis=0); top, bot = lm[27, 1], lm[8, 1]; s = (bot - top) * 1.5; x1, y1 = int(lm[48:68, 0].mean() - s / 2), int(top - .15 * s); q = int(s)
            def panel(f, t):
                c = cv2.resize(cv2.copyMakeBorder(f, 500, 500, 500, 500, cv2.BORDER_REPLICATE)[y1 + 500:y1 + q + 500, x1 + 500:x1 + q + 500], (640, 640), interpolation=cv2.INTER_CUBIC); cv2.putText(c, t, (12, 40), 0, 1.2, (0, 0, 0), 5); cv2.putText(c, t, (12, 40), 0, 1.2, (255, 255, 255), 2); return c
            p.write(f"{BLIND}/pair_{m:02d}.mp4", [np.hstack([panel(V[o[0]][k], f"{m}A"), np.zeros((640, 8, 3), np.uint8), panel(V[o[1]][k], f"{m}B")]) for k in range(n)], (1288, 640), wav, 18); open(f"{BLIND}/KEY_{m:02d}.csv", "w").write(f"{m},{i},{o[0]},{o[1]}\n")
        x1, y1, x2, y2 = mouth_box(D); R = []
        for a, v in (("orig", D["frames"]), ("mix", V["mix"]), ("ls", V["ls"])):
            t = [cv2.resize(v[k][y1:y2, x1:x2], (240, 174), interpolation=cv2.INTER_CUBIC) for k in np.linspace(3, n - 4, 7).astype(int)]; cv2.putText(t[0], f"{a} {i}", (4, 14), 0, .42, (255, 255, 255), 1); R.append(np.hstack(t))
        cv2.imwrite(p.W + f"p35/still_{i}.png", np.vstack(R)); print("RENDERED", i, flush=True)

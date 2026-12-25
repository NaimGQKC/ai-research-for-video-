"""Blind pair of the owner's own clip: 20 passes against the small version, both pasted inside the face outline.  me_blind.py OUTDIR RUN1 RUN2 FROM TO   -> OUTDIR/me_pair.mp4, key in OUTDIR/KEY_me.csv (private, not printed)."""
import os, secrets, sys, cv2, numpy as np
import p32_render as p
out, r1, r2 = sys.argv[1:4]; a, b = map(int, sys.argv[4:6]); W = p.W; os.makedirs(out, exist_ok=True); z = np.load(f"{p.DUMP}/me45.npz"); lm = z["real_lm"][a:b]; n = b - a
c = cv2.VideoCapture(W + f"long/{r2}_in.mp4"); src = [c.read()[1] for _ in range(n)]; D = dict(frames=src, res=np.zeros(n), real_lm=lm); o = np.load; V = {}
for r in (r1, r2):
    q = o(W + f"runs/{r}/raw.npz"); g = {"faces": q["faces"], "mats": q["mats"]}; np.load = lambda *_, **__: g; V[r] = p.render_ls(D, "x", "x", face=True); np.load = o
H, w = src[0].shape[:2]; L = np.median(lm, axis=0); s = int((L[8, 1] - L[27, 1]) * 2.6); x = int(np.clip(L[30, 0] - s / 2, 0, max(0, w - s))); y = int(np.clip(L[27, 1] - .33 * s, 0, max(0, H - s))); s = min(s, w, H); S = [r1, r2]
if secrets.randbelow(2): S.reverse()
def panel(f, t): f = cv2.resize(f[y:y + s, x:x + s], (720, 720), interpolation=cv2.INTER_AREA if s > 720 else cv2.INTER_CUBIC); cv2.putText(f, t, (14, 46), 0, 1.4, (0, 0, 0), 6); cv2.putText(f, t, (14, 46), 0, 1.4, (255, 255, 255), 2); return f
snd = W + "long/me_me45a_snd.wav"; p.write(out + "/me_pair.mp4", [np.hstack([panel(V[S[0]][k], "A"), np.zeros((720, 8, 3), np.uint8), panel(V[S[1]][k], "B")]) for k in range(n)], (1448, 720), snd, 17)
open(out + "/KEY_me.csv", "w").write(f"A,{S[0]}\nB,{S[1]}\n"); d = np.array([np.abs(V[r1][k].astype(np.int16) - V[r2][k])[y:y + s, x:x + s].mean() for k in range(n)]); print("size", (w, H), "crop", s, "difference mean", d.mean().round(3), "max", d.max().round(3), "at", int(d.argmax())); print(round(os.path.getsize(out + "/me_pair.mp4") / 2 ** 20, 1), "MiB")
K = np.linspace(4, n - 5, 6).astype(int).tolist() + [int(d.argmax())]; cv2.imwrite(out + "/sheet.jpg", np.vstack([np.hstack([cv2.resize(v[k][y:y + s, x:x + s], (270, 270)) for k in K]) for v in (src, V[r1], V[r2])]))

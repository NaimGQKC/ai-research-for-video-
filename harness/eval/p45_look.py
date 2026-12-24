"""P45: per clip the frame where the texture changed the picture most, before above after; and the 20 blind clips, balanced over people.  p45_look.py OUTPREFIX"""
import glob, os, random, sys
import cv2, numpy as np
W = "C:/Users/anaim/ai-video-work/"; I = sorted(os.path.basename(os.path.dirname(f))[len("p45_skin_"):] for f in glob.glob(W + "runs/p45_skin_n38_*/raw.npz")); assert len(I) == 28; T = []
for i in I:
    a, b = [np.load(W + f"runs/{r}{i}/raw.npz")["faces"] for r in ("p41_shift_", "p45_skin_")]; h, w = a.shape[1:3]; d = [np.percentile(np.abs(x.astype(int) - y), 99.9) for x, y in zip(a, b)]; k = int(np.argmax(d)); c = lambda f: cv2.resize(f[int(h * .52):int(h * .95), int(w * .2):int(w * .8)][:, :, ::-1], (270, 250), interpolation=cv2.INTER_CUBIC).copy()
    t = np.vstack([c(a[k]), c(b[k])]); cv2.putText(t, f"{i[4:]} {k} {d[k]:.0f}", (4, 14), 0, .42, (255, 255, 255), 1); T.append(t)
for q in range(2): cv2.imwrite(sys.argv[1] + f"{q}.png", np.vstack([np.hstack(T[q * 14 + r * 7:q * 14 + r * 7 + 7]) for r in range(2)]))
per = {}; [per.setdefault(i[4:-2], []).append(i) for i in I]; g = random.Random(4500); pool = {p: g.sample(v, len(v)) for p, v in sorted(per.items())}; out = []
while len(out) < 20: [out.append(pool[p].pop()) for p in g.sample(sorted(pool), len(pool)) if pool[p] and len(out) < 20]
open(W + "p31/p45_ids.txt", "w").write(" ".join(out)); print({p: sum(x[4:-2] == p for x in out) for p in per})

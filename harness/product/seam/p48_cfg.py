"""P48 (doc 56): example frames that are wide open AND sharp.  p48_cfg.py OUT.json ID...   copies the P41 20-pass entry, changes only ref_map.  --package: copies the P54 entry (7 passes) instead, runs are named p56_sharp_ID.
Candidates = the widest-open 40 % of the clip's frames at least 15 frames away; among them the sharper half; of those the nearest in time."""
import json, sys
import cv2, numpy as np
import p32_render as p
from lab import load
cv2.setNumThreads(1); PK = "--package" in sys.argv; out, *I = [a for a in sys.argv[1:] if a != "--package"]; B = {x["name"]: x for f in ("p54", "p54h") for x in json.load(open(p.W + f"p31/{f}.json"))} if PK else {}; C = {x["name"]: x for f in ("p41", "p41h") for x in json.load(open(p.W + f"p31/{f}.json"))}; O = []
for i in I:
    x = C["p41_shift_" + i]; D = load(p.DUMP, i); z = np.load(p.W + f"runs/p41_shift_{i}/raw.npz"); F, M = z["faces"], z["mats"]; N = len(x["ref_map"]); n = min(len(D["res"]), len(M), N); h, w = F.shape[1:3]; m = cv2.resize(p.REGION, (w, h)); m[:int(h * .53)] = 0; m = m > .5; u = w / 512
    def hp(k): g = cv2.cvtColor(cv2.warpAffine(D["frames"][k], M[k], (w, h)), cv2.COLOR_BGR2GRAY).astype(np.float32); return np.abs(cv2.GaussianBlur(g, (0, 0), .8 * u) - cv2.GaussianBlur(g, (0, 0), 3 * u))[m].mean() / g[m].mean() * 100
    S = np.array([hp(k) for k in range(n)]); L = D["real_lm"][:n].astype(float); G = np.linalg.norm(L[:, 61:64] - L[:, [67, 66, 65]], axis=2).mean(1) / np.linalg.norm(L[:, 60] - L[:, 64], axis=1); R = []
    for k in range(N):
        k_ = min(k, n - 1); far = np.where(abs(np.arange(n) - k_) >= 15)[0]; c = far[G[far] >= np.quantile(G[far], .6)]; c = c[S[c] >= np.median(S[c])]; R.append(int(c[np.argmin(abs(c - k_))]))
    old = [min(v, n - 1) for v in x["ref_map"]]; print(f"{i}: sharp old {S[old].mean():.2f} new {S[R].mean():.2f} footage {S.mean():.2f} | open old {G[old].mean():.3f} new {G[R].mean():.3f} footage {G.mean():.3f} | examples used {len(set(R))}"); O.append(dict(B.get("p54_c7q8_" + i, x) if PK else x, name=("p56_sharp_" if PK else "p48_sharp_") + i, ref_map=R))
json.dump(O, open(p.W + "p31/" + out, "w"))

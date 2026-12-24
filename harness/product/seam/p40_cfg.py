"""P40 job list (doc 47): `far` and `ls` for 5 windows of 6 people, interleaved, one window per person per round.  p40_cfg.py OUT.json"""
import json, os, sys
import numpy as np
W = "C:/Users/anaim/ai-video-work/"; C = {c["name"]: c for f in ("p38", "p38b") if os.path.exists(W + f"p31/{f}.json") for c in json.load(open(W + f"p31/{f}.json"))}; o = []
def far_map(i, gap=15, top=.8):   # nearest open frame at least `gap` frames away, so a frame is never its own example
    L = np.load(W + f"seam/dump/{i}.npz")["real_lm"].astype(float)[:, 48:68]; g = np.linalg.norm(L[:, 13:16] - L[:, [19, 18, 17]], axis=2).mean(1) / np.linalg.norm(L[:, 0] - L[:, 6], axis=1); ok = np.where(g >= np.quantile(g, top))[0]; r = []
    for k in range(len(g)): d = abs(ok - k); f = ok[d >= gap]; r.append(int(f[np.argmin(abs(f - k))]) if len(f) else int(ok[np.argmax(d)]))
    return r
for j in range(5):
    for p in ("tw_raphael", "en_omar", "en_kendra", "ig_valentine", "en_william", "presenter"):
      try:
        i = f"n38_{p}_{j}"; ls = C[f"p38_ls_{i}"]; m = far_map(i); assert len(m) == len(ls["ref_map"]) and os.path.exists(ls["video"]) and os.path.exists(ls["audio"]); d = min(abs(a - k) for k, a in enumerate(m)); assert d >= 5, (i, d)
        far = dict(ls, name=f"p40_far_{i}", ref_map=m); assert {k for k in ls if ls[k] != far[k]} == {"name", "ref_map"}; o += [far, ls]; print(i, "frames", len(m), "nearest example", d)
      except Exception as e: print("SKIPPED", p, j, repr(e)[:200])
json.dump(o, open(sys.argv[1], "w")); print(len(o), "runs")

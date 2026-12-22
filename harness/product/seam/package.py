"""P30: the whole set of mouth fixes in one place.  render_pk(D) -> frames"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import colour_arms as ca, detail, lip_match as lm
def render_pk(D, corner=10, lip=0.5, gain=1.0):
    n = len(D["res"]); sc = [(b[2] - b[0]) / 256 for b in D["boxes"]]; a = lambda k: (D["frames"][k], D["res"][k], [int(v) for v in D["boxes"][k]], D["real_lm"][k], 7, "s"); kw = lambda k: dict(g68=D["glm"][k], disp=D["s_disp"][k], corner=corner)
    ca.MEAS["LOG"] = []; [ca.MEAS["tight"](*a(k), **kw(k)) for k in range(n)]; S = ca.smooth(ca.MEAS["LOG"]); out = []
    for k in range(n): ca.USE["SHIFT"] = [S[k]]; out.append(ca.USE["tight"](*a(k), **kw(k)))
    ks = range(0, n, 4); sh = lm.clip_shift([D["frames"][k] for k in ks], [D["real_lm"][k] for k in ks], [out[k] for k in ks], [D["glm"][k] for k in ks])
    gr = float(np.median([detail.skin_grain(D["frames"][k], D["real_lm"][k].astype(float), sc[k]) for k in ks]))
    return [detail.apply(lm.apply(out[k], D["glm"][k], sc[k], sh, lip), D["glm"][k], sc[k], gain=gain, grain=gr, seed=k) for k in range(n)]

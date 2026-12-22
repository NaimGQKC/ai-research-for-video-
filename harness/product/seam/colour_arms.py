"""P29 arms (CPU, saved dumps): s7 = as now; sk = colour match from bright skin only, shift smoothed over time; sk5 = sk + lip colour moved half way to the person's own.
render(D, arms) -> {arm: [frames]}. Also returns the per-frame colour shift, to check flicker."""
import os, sys
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paste_core as pc, lip_match as lm
LINE = "    if ring.sum() > 50: gf = gf + np.clip(full[ring].mean(0) - gf[ring].mean(0), -25, 25)\n"
SRC = open(pc.__file__, encoding="utf-8").read(); assert SRC.count(LINE) == 1
def build(line):
    ns = {}; exec(compile(SRC.replace(LINE, line), "paste_core_variant", "exec"), ns); return ns
NOW = build("    sh_ = np.clip(full[ring].mean(0) - gf[ring].mean(0), -25, 25) if ring.sum() > 50 else np.zeros(3); LOG.append(sh_); gf = gf + sh_\n")
MEAS = build("""    Y = cv2.cvtColor(full.astype(np.uint8), cv2.COLOR_BGR2GRAY); YG = cv2.cvtColor(np.clip(gf, 0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY); sh_ = np.zeros(3)
    if ring.sum() > 50:
        ok = ring & (Y >= np.percentile(Y[ring], 60)) & (YG >= np.percentile(YG[ring], 40)); ok = ok if ok.sum() > 50 else ring
        sh_ = np.clip(np.median(full[ok], 0) - np.median(gf[ok], 0), -25, 25)
    LOG.append(sh_); return None
""")
USE = build("    gf = gf + SHIFT[0]\n")
def smooth(S, sigma=3):
    r = 3 * sigma; w = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2); w /= w.sum(); P = np.pad(np.asarray(S), ((r, r), (0, 0)), "edge")
    return np.stack([np.convolve(P[:, c], w, "valid") for c in range(3)], 1)
def render(D, arms=("s7", "sk", "sk5"), strength=0.5):
    n = len(D["res"]); a = lambda k: (D["frames"][k], D["res"][k], [int(v) for v in D["boxes"][k]], D["real_lm"][k], 7, "s"); kw = lambda k: dict(g68=D["glm"][k], disp=D["s_disp"][k]); out, logs = {}, {}
    if "s7" in arms: NOW["LOG"] = []; out["s7"] = [NOW["tight"](*a(k), **kw(k)) for k in range(n)]; logs["s7"] = np.array(NOW["LOG"])
    if "sk" in arms or "sk5" in arms:
        MEAS["LOG"] = []; [MEAS["tight"](*a(k), **kw(k)) for k in range(n)]; S = smooth(MEAS["LOG"]); sk = []
        for k in range(n): USE["SHIFT"] = [S[k]]; sk.append(USE["tight"](*a(k), **kw(k)))
        out["sk"] = sk; logs["sk"] = S
        if "sk5" in arms:
            ks = range(0, n, 4); sh = lm.clip_shift([D["frames"][k] for k in ks], [D["real_lm"][k] for k in ks], [sk[k] for k in ks], [D["glm"][k] for k in ks])
            out["sk5"] = [lm.apply(sk[k], D["glm"][k], (D["boxes"][k][2] - D["boxes"][k][0]) / 256, sh, strength) for k in range(n)]; logs["lip"] = sh
    return out, logs

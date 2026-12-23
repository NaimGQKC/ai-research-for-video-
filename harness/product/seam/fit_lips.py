"""P33: get rid of the leftover rim of the REAL lips around the pasted mouth (the "overlap" the owner saw).
Cause: the paste edge runs along the real lip line, so where the real lips reach further than the drawn ones their rim stays visible.
  render(D, "pk")    package as in P30
  render(D, "wide")  same, but the paste reaches further around the REAL lips (blurry model skin covers the rim)
  render(D, "auto")  "fit" with the upper-lip depth chosen per clip (the version under test in P33)
  render(D, "fit")   the real frame is bent so that the real lip outline lands just inside the drawn one; then only the drawn mouth is pasted. Skin and beard stay real.
rim(frames, contour, s): strength of a line running along the lips just outside them (0 = none)."""
import os, sys
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import colour_arms as ca, detail, lip_match as lm
from package import render_pk
from paste_core import smooth_seq
JAW, LIP = list(range(4, 13)), list(range(48, 60))
HULL = "    hm = np.maximum(hull(glm - sh, rshape, grow), hull(rlm[48:68] - sh, rshape, grow))\n"; assert ca.SRC.count(HULL) == 1
def _wide(ns_line, g):   # same colour variants as colour_arms, with a bigger margin on the real lips only
    keep = ca.SRC; ca.SRC = ca.SRC.replace(HULL, HULL.replace("sh, rshape, grow))", f"sh, rshape, max(3, int({g} * s) | 1)))")).replace("pad = grow", f"pad = int({g} * s) + grow")
    try: return ca.build(ns_line)
    finally: ca.SRC = keep

def inset(c, d):   # move a closed outline d px towards its inside (12 outer lip points)
    n = np.roll(c, -1, 0) - np.roll(c, 1, 0); n = np.stack([n[:, 1], -n[:, 0]], 1); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-6)
    if ((c - c.mean(0)) * n).sum() < 0: n = -n
    return c - n * d

def bend(ori, rl, jaw, lips, s):
    """Thin-plate bend of the real frame: output point P takes its pixel from P + V. jaw: real minus wanted (9 pts); lips: wanted outline (12 pts)."""
    P = np.concatenate([rl[JAW] - jaw, lips]); V = np.concatenate([jaw, rl[LIP] - lips]); n = np.linalg.norm(V, axis=1, keepdims=True); V = V * np.minimum(1, 30 * s / np.maximum(n, 1e-6))
    hold = np.concatenate([rl[[0, 1, 2, 14, 15, 16]], rl[27:48], rl[[6, 8, 10]] + [0, 70 * s], rl[[2, 14]] + [0, 90 * s]]); P = np.concatenate([P, hold]); V = np.concatenate([V, np.zeros((len(hold), 2))])
    U = lambda r2: 0.5 * r2 * np.log(r2 + 1e-9); sc = 100 * s; Q = P / sc; m = len(Q); K = U(((Q[:, None] - Q[None]) ** 2).sum(-1)) + 1e-3 * np.eye(m); A = np.hstack([np.ones((m, 1)), Q])
    co = np.linalg.solve(np.block([[K, A], [A.T, np.zeros((3, 3))]]), np.vstack([V, np.zeros((3, 2))])); pts = np.concatenate([rl[JAW], rl[LIP], lips]); H, W = ori.shape[:2]; e = int(60 * s)
    x1, y1 = np.maximum((pts.min(0) - e).astype(int), 0); x2, y2 = np.minimum((pts.max(0) + e).astype(int), [W - 1, H - 1]); gx, gy = np.meshgrid(np.arange(x1, x2, 3), np.arange(y1, y2, 3)); G = np.stack([gx.ravel(), gy.ravel()], 1) / sc
    F = U(((G[:, None] - Q[None]) ** 2).sum(-1)) @ co[:m] + np.hstack([np.ones((len(G), 1)), G]) @ co[m:]; F = cv2.resize(F.reshape(gy.shape + (2,)).astype(np.float32), (x2 - x1, y2 - y1), interpolation=cv2.INTER_LINEAR)
    face = np.zeros((y2 - y1, x2 - x1), np.float32); cv2.fillConvexPoly(face, cv2.convexHull((rl[list(range(17)) + [27, 31, 35]] - [x1, y1]).astype(np.int32)), 1.0); face = cv2.GaussianBlur(cv2.dilate(face, np.ones((int(30 * s) | 1,) * 2, np.uint8)), (0, 0), 8 * s)
    r = int(20 * s) + 1; b = np.zeros_like(face); b[(0 if y1 <= 0 else r):(None if y2 >= H - 1 else -r), (0 if x1 <= 0 else r):(None if x2 >= W - 1 else -r)] = 1; F *= (face * cv2.GaussianBlur(b, (0, 0), r / 3))[..., None]
    xx, yy = np.meshgrid(np.arange(x1, x2, dtype=np.float32), np.arange(y1, y2, dtype=np.float32)); out = ori.copy(); out[y1:y2, x1:x2] = cv2.remap(ori, xx + F[..., 0], yy + F[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT); return out

def finish(D, out, sc, lip=0.5, gain=1.0):   # lip colour, sharpening, grain: exactly as in package.py
    n = len(out); ks = range(0, n, 4); sh = lm.clip_shift([D["frames"][k] for k in ks], [D["real_lm"][k] for k in ks], [out[k] for k in ks], [D["glm"][k] for k in ks])
    gr = float(np.median([detail.skin_grain(D["frames"][k], D["real_lm"][k].astype(float), sc[k]) for k in ks]))
    return [detail.apply(lm.apply(out[k], D["glm"][k], sc[k], sh, lip), D["glm"][k], sc[k], gain=gain, grain=gr, seed=k) for k in range(n)]

def render(D, arm, ins=3.0, wide=19, up=None):   # up: extra-deep inset for the upper lip (its true edge can sit above the tracked one)
    if arm == "pk": return render_pk(D)
    if arm == "auto":   # one upper-lip depth per clip (constant, so no flicker): the one that leaves the weakest line, judged on every 8th frame
        q = pick_up(D); print("upper-lip depth", q, flush=True); return render(D, "fit", up=q[0])
    n = len(D["res"]); sc = [(b[2] - b[0]) / 256 for b in D["boxes"]]
    d = np.full((12, 1), ins); d[1:6] = ins if up is None else up
    if arm == "wide":
        M = _wide(ca_line("MEAS"), wide); U = _wide(ca_line("USE"), wide); a = lambda k: (D["frames"][k], D["res"][k], [int(v) for v in D["boxes"][k]], D["real_lm"][k], 7, "s"); kw = lambda k: dict(g68=D["glm"][k], disp=D["s_disp"][k], corner=10)
    else:
        M, U = ca.MEAS, ca.USE; R = smooth_seq(D["real_lm"].astype(float)); Gs = smooth_seq(D["glm"].astype(float)); fr = [bend(D["frames"][k], R[k], D["s_disp"][k][:9], inset(Gs[k][LIP], d * sc[k]), sc[k]) for k in range(n)]; rl = D["real_lm"].astype(float).copy(); rl[:, 48:68] = D["glm"][:, 48:68]
        a = lambda k: (fr[k], D["res"][k], [int(v) for v in D["boxes"][k]], rl[k], 7, None); kw = lambda k: dict(g68=D["glm"][k], corner=4)
    M["LOG"] = []; [M["tight"](*a(k), **kw(k)) for k in range(n)]; S = ca.smooth(M["LOG"]); out = []
    for k in range(n): U["SHIFT"] = [S[k]]; out.append(U["tight"](*a(k), **kw(k)))
    return finish(D, out, sc)

def pick_up(D, ups=(3, 7, 11)):
    I = np.arange(0, len(D["res"]), 8); E = {k: (D[k][I] if isinstance(D[k], np.ndarray) and D[k].ndim and len(D[k]) == len(D["res"]) else D[k]) for k in D}; E["frames"] = [D["frames"][k] for k in I]; sc = [(b[2] - b[0]) / 256 for b in E["boxes"]]
    v = {u: float(np.mean([rim(f, g[LIP].astype(float), z) for f, g, z in zip(render(E, "fit", up=u), E["glm"], sc)])) for u in ups}; return min(v, key=v.get), {u: round(x, 2) for u, x in v.items()}

def ca_line(name):   # the colour-step source line of colour_arms.MEAS / USE
    t = open(ca.__file__, encoding="utf-8").read()
    if name == "USE": return "    gf = gf + SHIFT[0]\n"
    return t.split('MEAS = build("""')[1].split('""")')[0]

def rim(img, c, s, lo=3.5, hi=15.0):
    """Polar strip just outside the outline c (12 points): a line that runs ALONG the lips survives the averaging along the outline, hairs and noise do not."""
    o = c.mean(0); a = np.arctan2(c[:, 1] - o[1], c[:, 0] - o[0]); q = np.argsort(a); th = np.linspace(-np.pi, np.pi, 180, endpoint=False); r0 = np.interp(th, a[q], np.linalg.norm(c - o, axis=1)[q], period=2 * np.pi); rr = np.arange(lo - 3, hi + 3, .5)
    x = (o[0] + np.cos(th)[:, None] * (r0[:, None] + rr * s)).astype(np.float32); y = (o[1] + np.sin(th)[:, None] * (r0[:, None] + rr * s)).astype(np.float32); L = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32); T = cv2.remap(L, x, y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    T = np.vstack([T[-20:], T, T[:20]]); T = cv2.GaussianBlur(T, (0, 0), sigmaX=.01, sigmaY=5)[20:-20]
    d = cv2.GaussianBlur(T, (0, 0), sigmaX=1.6, sigmaY=.01) - cv2.GaussianBlur(T, (0, 0), sigmaX=5, sigmaY=.01); keep = (rr >= lo) & (rr <= hi); up = np.abs(np.sin(th)) > .5   # above and below, not the corners
    return float(np.abs(d[up][:, keep]).max(1).mean())

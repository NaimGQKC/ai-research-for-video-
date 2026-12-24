"""P45 (CPU): put the person's own fine skin and lip texture back on the made mouth.
Known tricks joined: frequency separation (photo retouching) and mesh warping.  From the REAL frame of the same moment only the fine detail is taken (blur below `sig` px at 512), moved to where the same skin sits in the made face
(MediaPipe mesh, made against real), and it replaces the made fine detail.  Shading, colour, lip shape and teeth stay as made.
   texture(src, F, M, mesh, sig, amount) -> faces;   skin.py FROMPREFIX TOPREFIX SIG AMOUNT ID=VIDEO..."""
import os, sys
from concurrent.futures import ProcessPoolExecutor
import cv2, numpy as np
from scipy.interpolate import LinearNDInterpolator
from scipy.spatial import Delaunay
W = "C:/Users/anaim/ai-video-work/runs/"
OVAL = [10, 338, 297, 332, 284, 251, 389, 356, 454, 323, 361, 288, 397, 365, 379, 378, 400, 377, 152, 148, 176, 149, 150, 136, 172, 58, 132, 93, 234, 127, 162, 21, 54, 103, 67, 109]
INN = [78, 95, 88, 178, 87, 14, 317, 402, 318, 324, 308, 415, 310, 311, 312, 13, 82, 81, 80, 191]
E0, LIM = float(os.environ.get("E0", .03)), .12; FINE = int(os.environ.get("FINE", 1))
def smooth(p, s=1.0):
    k = np.arange(len(p)); p = p.reshape(len(p), -1).copy()
    for j in range(p.shape[1]): v = ~np.isnan(p[:, j]); p[:, j] = np.interp(k, k[v], p[v, j])
    r = int(3 * s + 1); g = np.exp(-.5 * (np.arange(-r, r + 1) / s) ** 2); g /= g.sum(); q = np.pad(p, ((r, r), (0, 0)), "edge"); return np.stack([np.convolve(q[:, j], g, "valid") for j in range(p.shape[1])], 1).reshape(len(p), -1, 2).astype(np.float32)
def texture(src, F, M, a, b, sig=2.0, amount=1.0, st=float(os.environ.get("ST", 1))):
    h, w = F.shape[1:3]; u = w / 512; q = 4; dd = smooth(b - a, st); a = smooth(a); b = a + dd; yy, xx = np.mgrid[:h, :w].astype(np.float32); gy, gx = np.mgrid[0:h:q, 0:w:q]; rim = np.array([[x, y] for x in np.linspace(0, w - 1, 9) for y in (0, h - 1)] + [[x, y] for y in np.linspace(0, h - 1, 9)[1:-1] for x in (0, w - 1)], np.float32); out, res = [], []
    from p32_render import REGION
    zone = cv2.GaussianBlur((cv2.resize(REGION, (w, h)) > .5).astype(np.float32), (0, 0), 6 * u); bl = lambda x: cv2.GaussianBlur(x, (0, 0), sig * u)
    for k in range(len(F)):
        if k >= len(src): out.append(F[k]); continue
        real = cv2.cvtColor(cv2.warpAffine(src[k], M[k], (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE), cv2.COLOR_BGR2GRAY).astype(np.float32); f = F[k].astype(np.float32); y = cv2.cvtColor(F[k], cv2.COLOR_RGB2GRAY).astype(np.float32)
        P = np.vstack([a[k], rim]); d = np.vstack([b[k] - a[k], rim * 0]); fl = LinearNDInterpolator(Delaunay(P), d, 0.)(np.stack([gx, gy], -1).reshape(-1, 2)).reshape(gy.shape + (2,)).astype(np.float32); fl = cv2.GaussianBlur(cv2.resize(fl, (w, h), interpolation=cv2.INTER_LINEAR), (0, 0), 3 * u)
        if FINE:   # the mesh is a few pixels off: line up marks that both pictures show (moles, beard edge) with a small, smooth optical-flow step
            nm = lambda x: np.clip(128 + 400 * (cv2.GaussianBlur(x, (0, 0), 1.2 * u) - cv2.GaussianBlur(x, (0, 0), 9 * u)) / (cv2.GaussianBlur(x, (0, 0), 9 * u) + 12), 0, 255).astype(np.uint8); r1 = cv2.remap(real, xx + fl[..., 0], yy + fl[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            g = cv2.calcOpticalFlowFarneback(nm(y), nm(r1), None, .5, 3, int(25 * u) | 1, 4, 7, 1.5, 0); g *= np.minimum(1, 7 * u / (np.linalg.norm(g, axis=2, keepdims=True) + 1e-3)); g = cv2.GaussianBlur(g, (0, 0), 5 * u); res.append(g)
            if len(res) > 1: g = .5 * g + .5 * res[-2]   # steadier from frame to frame
            res[-1] = g; fl = np.dstack([cv2.remap(fl[..., q_], xx + g[..., 0], yy + g[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) for q_ in (0, 1)]) + g
        mv = lambda x: cv2.remap(x, xx + fl[..., 0], yy + fl[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); lo = bl(real); t = mv((real - lo) / (lo + 12)) * (bl(y) + 12)   # relative detail, so darker or lighter made skin gets matching contrast
        e = lambda r: np.ones((2 * int(r * u) + 1,) * 2, np.uint8)
        def mouth(p, r):   # the opening AND the line where the lips meet, corners included, grown by r px of 512
            m = np.zeros((h, w), np.uint8); c = p[INN].round().astype(np.int32); cv2.fillPoly(m, [c], 1); cv2.polylines(m, [c], True, 1, 2); [cv2.circle(m, tuple(int(v) for v in p[j]), int(9 * u), 1, -1) for j in (61, 291)]; return cv2.dilate(m, e(r))
        hole = mouth(a[k], 7); hr = (mv(mouth(b[k], 7).astype(np.float32)) > .2).astype(np.uint8)
        X, Y = xx + fl[..., 0], yy + fl[..., 1]; J = np.abs(np.gradient(X, axis=1) * np.gradient(Y, axis=0) - np.gradient(X, axis=0) * np.gradient(Y, axis=1)); fit = cv2.GaussianBlur(np.clip(2.2 - 2.2 * np.abs(np.log2(J + 1e-3)), 0, 1).astype(np.float32), (0, 0), 3 * u)   # 1 where skin keeps its size (within 1.45x), 0 where it is stretched or squeezed 2x
        def edge(x):   # strong borders (jaw against sky, shadow lines, lip outline): relative slope per pixel of 512; there both pictures keep out
            v = cv2.GaussianBlur(x, (0, 0), 1.6 * sig * u); return cv2.dilate(np.hypot(cv2.Sobel(v, cv2.CV_32F, 1, 0, scale=1 / 8), cv2.Sobel(v, cv2.CV_32F, 0, 1, scale=1 / 8)) * u / (v + 25), e(2))
        soft = cv2.GaussianBlur(1 / (1 + (np.maximum(edge(y), mv(edge(real))) / E0) ** 4), (0, 0), 2 * u); face = np.zeros((h, w), np.uint8); cv2.fillPoly(face, [a[k][OVAL].round().astype(np.int32)], 1); face = cv2.GaussianBlur(cv2.erode(face, e(8)).astype(np.float32), (0, 0), 4 * u)
        t = np.clip(t, -LIM * (bl(y) + 12), LIM * (bl(y) + 12)); keep = soft * face * fit * zone * (1 - cv2.GaussianBlur((hole | hr).astype(np.float32), (0, 0), 3 * u)); out.append((f + (amount * keep * (t - (y - bl(y))))[..., None]).clip(0, 255).astype(np.uint8))
    return np.stack(out)
def job(j):
    src, dst, sig, amt, i, vid = j; cv2.setNumThreads(1); z = np.load(W + src + i + "/raw.npz"); m = np.load(W + src + i + "/mesh.npz"); c = cv2.VideoCapture(vid); S = [c.read()[1] for _ in range(len(m["made"]))]; os.makedirs(W + dst + i, exist_ok=True); np.savez_compressed(W + dst + i + "/raw.npz", faces=texture(S, z["faces"], z["mats"], m["made"], m["real"], sig, amt), mats=z["mats"]); return i
if __name__ == "__main__":
    a, b, s, t, *I = sys.argv[1:]
    with ProcessPoolExecutor(4) as ex: [print("SKIN", i, flush=True) for i in ex.map(job, [(a, b, float(s), float(t), *x.split("=")) for x in I])]

"""Softness and moving shadows of finished runs, in the model's own aligned face picture (CPU).
   shade_check.py dump CONFIG.json[,CONFIG.json] RUN...   -> p41/shade/RUN.npz  (slow: reads the video once)
   shade_check.py show RUN...                             -> one line per run  (seconds)
 zoom  = how much the source is enlarged to reach the model's picture (>1: fewer pixels than the model works with)
 detR, detG = fine detail around the mouth, real / made (grey levels), share = made / real
 flick = frame-to-frame change of (made - real) smooth shading on the cheeks: tracking jitter is in both and cancels, so this is what the model adds.  Part of it is right: a different sentence moves the cheeks differently.
 top1  = the same, worst 1 % of frames;  contrast = spread of the real cheek shading;  still/move = share of detail in the calmest / fastest third of frames"""
import json, os, sys, cv2, numpy as np
W = "C:/Users/anaim/ai-video-work/"; OUT = W + "p41/shade/"; S = (105, 140); cv2.setNumThreads(2)
G = lambda f: cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32); bl = lambda g, s: cv2.GaussianBlur(g, (0, 0), s)
def dump(name, cfg):
    z = np.load(W + f"runs/{name}/raw.npz"); F, M = z["faces"], z["mats"]; h, w = F.shape[1:3]; u = w / 420; cap = cv2.VideoCapture(cfg["video"]); n = min(len(F), int(cap.get(7))); LR, LG, dR, dG = [], [], [], []
    y0, y1, x0, x1 = [int(q) for q in (.58 * h, .86 * h, .28 * w, .72 * w)]; hp = lambda g: float(abs(bl(g, .8 * u) - bl(g, 2.5 * u))[8:-8, 8:-8].mean())
    for k in range(n):
        f = cap.read()[1]; m = M[k]; r = G(cv2.warpAffine(f, m, (w, h), flags=cv2.INTER_AREA if np.linalg.det(m[:, :2]) < 1 else cv2.INTER_LANCZOS4)); g = G(F[k][:, :, ::-1])
        LR.append(cv2.resize(r, S, interpolation=cv2.INTER_AREA)); LG.append(cv2.resize(g, S, interpolation=cv2.INTER_AREA)); dR.append(hp(r[y0:y1, x0:x1])); dG.append(hp(g[y0:y1, x0:x1]))
    np.savez_compressed(OUT + name, R=np.stack(LR).astype(np.float16), G=np.stack(LG).astype(np.float16), dR=dR, dG=dG, M=M[:n]); print("DUMP", name, n, flush=True)
def region():
    m = cv2.resize(cv2.imread(W + "LatentSync16/latentsync/utils/mask.png"), S, interpolation=cv2.INTER_AREA)[..., 0] / 255; yy, xx = np.mgrid[:S[1], :S[0]] / np.array([S[1], S[0]]).reshape(2, 1, 1); return (m < .1) & (yy > .45) & (yy < .8) & (((xx > .12) & (xx < .30)) | ((xx > .70) & (xx < .88)))
def show(name, c):
    z = np.load(OUT + name + ".npz"); R, V = [np.stack([bl(x, 2.25) for x in z[q].astype(np.float32)]) for q in "RG"]; D = V - R; f = np.abs(np.diff(D, axis=0))[:, c].mean(1); M = z["M"]; inv = [cv2.invertAffineTransform(m) for m in M]; s = np.array([np.sqrt(np.linalg.det(m[:, :2])) for m in M]); q = np.array([i @ [210, 280, 1] for i in inv]); mv = np.r_[0, np.linalg.norm(np.diff(q, axis=0), axis=1)] * s; sh = z["dG"] / z["dR"]; o = np.argsort(mv); t = len(o) // 3; w = np.argsort(-f)[:5] + 1
    print(f"{name[-24:]:24s} zoom={np.median(s):.2f} detR={np.median(z['dR']):.2f} detG={np.median(z['dG']):.2f} share={np.median(sh):.2f} still/move={np.median(sh[o[:t]]):.2f}/{np.median(sh[o[-t:]]):.2f} detG still/move={np.median(z['dG'][o[:t]]):.2f}/{np.median(z['dG'][o[-t:]]):.2f} | contrast={R[:, c].std(1).mean():.1f} flick={f.mean():.2f} top1={np.quantile(f, .99):.2f} moved={np.corrcoef(f, mv[1:])[0, 1]:+.2f} off={D[:, c].mean():+.1f} worst={sorted(int(k) for k in w)}", flush=True)
if __name__ == "__main__":
    if sys.argv[1] == "dump":
        cfg = {c["name"]: c for f in sys.argv[2].split(",") for c in json.load(open(f))}; [dump(r, cfg[r]) for r in sys.argv[3:] if not os.path.exists(OUT + r + ".npz")]
    else: c = region(); [show(r, c) for r in sys.argv[2:]]

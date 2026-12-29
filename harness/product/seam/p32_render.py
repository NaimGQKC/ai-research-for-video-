"""P32 (CPU): both models on the SAME original frames, encoded the same way.  python p32_render.py ID...
Writes 640-px pk_/ls_/source_ videos for scoring and, for the 14 clips picked by pick(), a shuffled side-by-side pair (key in KEY_n.csv, private)."""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import tv_paths
import csv, os, random, re, subprocess, sys
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lab import load
from package import render_pk
cv2.setNumThreads(2); W = tv_paths.WORK; FF = tv_paths.FFMPEG; DUMP = W + "seam/dump"; VID, BLIND = W + "p32/vid", W + "review/p32_two_models"; PW = PH = 640
_m = cv2.resize(cv2.cvtColor(cv2.imread(os.environ.get("LS_MASK") or W + "LatentSync16/latentsync/utils/mask.png"), cv2.COLOR_BGR2RGB), (512, 512), interpolation=cv2.INTER_LANCZOS4) / 255.0
REGION = (1 - _m[..., 0]).astype(np.float32)   # same mask as profile_latentsync.py
face_of = lambda i: "presenter" if re.match("(en|es)(re|ph)", i) else i.rsplit("_", 1)[0]

def ids(): return [r["id"] for r in csv.DictReader(open(W + "seam/jobs_held.tsv", encoding="utf-8"), delimiter="\t") if r["id"] != "en_william_1"]

def pick():   # 14 pairs, no footage window twice, as even over the 5 faces as 14 allows
    rng = random.Random(40); win = {}
    for i in ids():
        z = np.load(f"{DUMP}/{i}.npz"); win.setdefault(face_of(i), {}).setdefault((str(z["video"]), int(z["start"])), []).append(i)
    pool = {f: [rng.choice(v) for v in rng.sample(list(w.values()), len(w))] for f, w in win.items()}; order = rng.sample(sorted(pool), len(pool)); out = []
    while len(out) < 14: [out.append(pool[f].pop()) for f in order if pool[f] and len(out) < 14]
    rng.shuffle(out); return [(n, i, *rng.sample(["pk", "ls"], 2)) for n, i in enumerate(out, 1)]

def face_only(lm, shape, chin=.06, soft=.012):
    """1 inside the real face outline (68-point landmarks), so that background, neck and clothes beside the jaw keep their own pixels.  The chin side gets a little room (`chin` of the face width), the cheeks none."""
    L = lm.astype(np.float64); w = np.ptp(L[:17, 0]) + 1e-6; J = L[:17].copy(); c = L[27:36].mean(0); d = J - c; d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-6; k = np.arange(17); room = np.clip(1 - np.abs(k - 8) / 5, 0, 1) * chin; J += d * (room * w)[:, None]
    top = L[17:27][::-1] - [0, .25 * w]; m = np.zeros(shape[:2], np.float32); cv2.fillPoly(m, [np.vstack([J, top]).round().astype(np.int32)], 1.0); s = max(1.0, soft * w); return cv2.GaussianBlur(cv2.erode(m, np.ones((3, 3), np.uint8), iterations=max(1, int(s))), (0, 0), s)

def render_ls(D, i, run="p32_ls", face=False):
    z = np.load(W + f"runs/{run}_{i}/raw.npz"); F, M, out = z["faces"], z["mats"], []; assert len(F) >= len(D["res"])
    for k_, (ori, f, a) in enumerate(zip(D["frames"], F, M)):   # same steps as _restore_masked; the 2 extra mirrored frames at the end fall away
        h, w = ori.shape[:2]; inv = cv2.invertAffineTransform(a); g = cv2.warpAffine(f.astype(np.float32), inv, (w, h), flags=cv2.INTER_LANCZOS4)[:, :, ::-1]
        m = cv2.warpAffine(cv2.resize(REGION, (f.shape[1], f.shape[0])), inv, (w, h)); k = max(3, int((m.sum() ** 0.5) // 12) * 2 + 1); m = cv2.GaussianBlur(m, (k, k), 0); m = (m * face_only(D['real_lm'][k_], m.shape) if face else m)[..., None]
        out.append((m * g + (1 - m) * ori).clip(0, 255).astype(np.uint8))
    return out

def write(path, frames, size, wav, crf, loops=1):
    p = subprocess.Popen([FF, "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{size[0]}x{size[1]}", "-r", "25", "-i", "-", "-stream_loop", str(loops - 1), "-i", wav, "-c:v", "libx264", "-crf", str(crf), "-threads", "2", "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "48000", "-shortest", path], stdin=subprocess.PIPE)
    for f in frames: p.stdin.write(np.ascontiguousarray(f).tobytes())
    p.stdin.close(); p.wait(); assert p.returncode == 0

if __name__ == "__main__":
    os.makedirs(VID, exist_ok=True); os.makedirs(BLIND, exist_ok=True); P = {i: (n, a, b) for n, i, a, b in pick()}
    for i in sys.argv[1:]:
        D = load(DUMP, i); V = {"source": D["frames"], "pk": render_pk(D), "ls": render_ls(D, i)}; H, w0 = D["frames"][0].shape[:2]; h = int(round(H * 640 / w0 / 2) * 2); wav = W + f"p32/in/{i}.wav"
        for arm, f in V.items(): write(f"{VID}/{arm}_{i}.mp4", (cv2.resize(x, (640, h), interpolation=cv2.INTER_AREA) for x in f), (640, h), wav, 14)
        if i in P:
            n, *o = P[i]; lm = np.median(D["real_lm"], axis=0); top, bot = lm[27, 1], lm[8, 1]; s = (bot - top) * 1.5; x1, y1 = int(lm[48:68, 0].mean() - s / 2), int(top - .15 * s); q = int(s)
            def panel(f, t):
                c = cv2.resize(cv2.copyMakeBorder(f, 500, 500, 500, 500, cv2.BORDER_REPLICATE)[y1 + 500:y1 + q + 500, x1 + 500:x1 + q + 500], (PW, PH), interpolation=cv2.INTER_CUBIC)
                cv2.putText(c, t, (12, 40), 0, 1.2, (0, 0, 0), 5); cv2.putText(c, t, (12, 40), 0, 1.2, (255, 255, 255), 2); return c
            pair = [np.hstack([panel(V[o[0]][k], f"{n}A"), np.zeros((PH, 8, 3), np.uint8), panel(V[o[1]][k], f"{n}B")]) for k in range(len(D["res"]))]
            write(f"{BLIND}/pair_{n:02d}.mp4", pair, (PW * 2 + 8, PH), wav, 16); open(f"{BLIND}/KEY_{n:02d}.csv", "w").write(f"{n},{i},{o[0]},{o[1]}\n")
        print("RENDERED", i, len(D["res"]), flush=True)

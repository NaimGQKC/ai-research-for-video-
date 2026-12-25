"""P58: several versions of one section of the owner's clip, one after the other, full size, compressed once.  me_three.py OUTDIR PART FROM LEN RUN...
FROM = first frame of PART inside the me45 dump.  Section = the LEN frames with the most head movement in the footage.  Order shuffled, key in OUTDIR/KEY.csv (not printed)."""
import os, secrets, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
import cv2, numpy as np
import p32_render as p
out, part, a, n = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); RUN = sys.argv[5:]; W = p.W
def job(x):
    r, k0, t = x; cv2.setNumThreads(1); q = np.load(W + f"runs/{r}/raw.npz"); F, M = q["faces"][k0:k0 + n], q["mats"][k0:k0 + n]; c = cv2.VideoCapture(W + f"long/{part}_in.mp4"); [c.grab() for _ in range(k0)]; S = [c.read()[1] for _ in range(n)]
    D = dict(frames=S, res=np.zeros(n), real_lm=np.load(p.DUMP + "/me45.npz")["real_lm"][a + k0:a + k0 + n]); np.load = lambda *_, **__: {"faces": F, "mats": M}; V = p.render_ls(D, "x", "x", face=True)
    for f in V: cv2.putText(f, t, (24, 90), 0, 3, (0, 0, 0), 14); cv2.putText(f, t, (24, 90), 0, 3, (255, 255, 255), 5)
    np.save(out + f"/_{t}.npy", np.array(V)); return t
if __name__ == "__main__":
    os.makedirs(out, exist_ok=True); N = len(np.load(W + f"runs/{RUN[0]}/raw.npz")["mats"]); L = np.load(p.DUMP + "/me45.npz")["real_lm"][a:a + N, 27:48].astype(float).mean(1); N = min(N, len(L)); v = np.r_[0, np.linalg.norm(np.diff(L[:N], axis=0), axis=1)]; m = np.convolve(v, np.ones(n), "valid"); k0 = int(m.argmax()); print("section", k0, k0 + n, "of", N, "movement", round(m.max() / n, 2), "whole", round(v.mean(), 2))
    S = RUN[:]; secrets.SystemRandom().shuffle(S); T = [str(k + 1) for k in range(len(S))]
    with ProcessPoolExecutor(3) as ex: list(ex.map(job, [(r, k0, t) for r, t in zip(S, T)]))
    V = [np.load(out + f"/_{t}.npy", mmap_mode="r") for t in T]; h, w = V[0].shape[1:3]; gap = [np.zeros((h, w, 3), np.uint8)] * 15; fr = sum([list(x) + gap for x in V], []); snd = out + "/_s.wav"; k = len(T)
    fc = "".join(f"[0:a]atrim={k0 / 25}:{(k0 + n) / 25},asetpts=PTS-STARTPTS,apad=pad_dur=0.6[a{j}];" for j in range(k)) + "".join(f"[a{j}]" for j in range(k)) + f"concat=n={k}:v=0:a=1[o]"
    subprocess.run([p.FF, "-y", "-v", "error", "-i", W + f"long/{part}_snd.wav", "-filter_complex", fc, "-map", "[o]", "-ar", "48000", snd], check=True); p.write(out + "/versions.mp4", fr, (w, h), snd, 17); open(out + "/KEY.csv", "w").write("".join(f"{t},{r}\n" for t, r in zip(T, S)))
    q = [int(x) for x in np.linspace(8, n - 8, 7)]; R = {r: V[S.index(r)] for r in RUN}; Lm = np.load(p.DUMP + "/me45.npz")["real_lm"][a + k0:a + k0 + n].astype(int); cut = lambda f, l: cv2.resize(f[max(0, l[30, 1] - 60):l[8, 1] + 60, max(0, l[2, 0] - 10):l[14, 0] + 10], (260, 230)); cv2.imwrite(out + "/sheet.jpg", np.vstack([np.hstack([cut(R[r][j], Lm[j]) for j in q]) for r in RUN]))
    del V, R, fr; import gc; gc.collect(); [os.remove(out + f"/_{t}.npy") for t in T]; print(round(os.path.getsize(out + "/versions.mp4") / 2 ** 20, 1), "MiB")

"""Where does the drawn face change back and forth more than the filmed one?   python flicker_map.py OUT.png NAME[,NAME] ARM=RUNPREFIX[+grain] ...
Both are compared lined up in the same way (runs/PREFIXNAME/raw.npz), so head movement cancels.  Per pixel: |before - 2*now + after| of a slightly blurred
picture, drawn minus filmed, averaged over the clip.  The number printed is the 95th percentile of the excess in the lower face (0 = as steady as the footage).
Smoothing lowers it by construction, so the fine detail left and how closely the mouth opening follows the unsmoothed one are printed too.
PREFIX+steady and +grain apply product/steady.py and product/stubble.py first."""
import os, sys, cv2, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "product"))
W = "C:/Users/anaim/ai-video-work/"


def shake(A):
    g = np.stack([cv2.GaussianBlur(cv2.cvtColor(np.ascontiguousarray(a), cv2.COLOR_BGR2GRAY).astype(np.float32), (0, 0), 2) for a in A]); return np.abs(g[2:] - 2 * g[1:-1] + g[:-2]).mean(0)


out, names, arms = sys.argv[1], sys.argv[2].split(","), sys.argv[3:]; rows = []
for name in names:
    frames = None; row = []
    for arm in arms:
        tag, prefix = arm.split("="); prefix, *steps = prefix.split("+"); z = np.load(W + f"runs/{prefix}{name}/raw.npz"); F, M = z["faces"][..., ::-1], z["mats"]; H, w = F.shape[1:3]
        c = cv2.VideoCapture(W + f"pairs/faces/{name}.mp4"); frames = []
        for _ in range(len(F)):
            ok, im = c.read()
            if not ok: break
            frames.append(im)
        n = len(frames); F = np.ascontiguousarray(F[:n])
        D0 = F
        if "steady" in steps: import steady; F = steady.steady(F)
        if "grain" in steps: import stubble; F = stubble.restore(F, frames, M[:n])[0]
        detail = lambda A: float(np.mean([cv2.Laplacian(cv2.cvtColor(np.ascontiguousarray(a), cv2.COLOR_BGR2GRAY)[int(H * .5):int(H * .9), int(w * .25):int(w * .75)], cv2.CV_32F).std() for a in A[::10]]))
        moved = lambda A: np.array([np.abs(cv2.cvtColor(np.ascontiguousarray(a), cv2.COLOR_BGR2GRAY)[int(H * .55):int(H * .8), int(w * .35):int(w * .65)].astype(np.float32) - cv2.cvtColor(np.ascontiguousarray(b), cv2.COLOR_BGR2GRAY)[int(H * .55):int(H * .8), int(w * .35):int(w * .65)]).mean() for a, b in zip(A[1:], A[:-1])])
        print(f"RESULT {name:9s} {tag:10s} detail {detail(F):.2f} (before the steps {detail(D0):.2f}); lip area change from picture to picture {moved(F).mean():.2f} (before {moved(D0).mean():.2f}), biggest tenth {np.sort(moved(F))[-len(moved(F)) // 10:].mean():.2f} (before {np.sort(moved(D0))[-len(moved(D0)) // 10:].mean():.2f})", flush=True)
        al = [cv2.warpAffine(f, m, (w, H), flags=cv2.INTER_CUBIC) for f, m in zip(frames, M)]
        d = cv2.GaussianBlur(np.clip(shake(F) - shake(al), 0, None), (0, 0), 6); low = d[int(H * .4):int(H * .92), int(w * .18):int(w * .82)]
        print(f"RESULT {name:9s} {tag:10s} excess {np.percentile(low, 95):.2f}  (filmed itself {np.percentile(shake(al)[int(H * .4):int(H * .92), int(w * .18):int(w * .82)], 95):.2f})", flush=True)
        heat = cv2.applyColorMap(np.clip(d / 3.0 * 255, 0, 255).astype(np.uint8), cv2.COLORMAP_JET); pic = (F[n // 2] * .55 + heat * .45).astype(np.uint8); cv2.putText(pic, f"{name} {tag}", (8, 26), 0, .8, (255, 255, 255), 2); row.append(cv2.resize(pic, (400, 300)))
    rows.append(np.hstack(row))
cv2.imwrite(out, np.vstack(rows))

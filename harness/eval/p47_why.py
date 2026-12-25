"""Why are some clips softer?  p47_why.py RUNPREFIX LIST.json[,LIST.json]   (CPU, one thread) per clip: face scale (footage px per model px), detail of the real footage, of the example frames (ref_map) and of the made mouth; rank links over the clips"""
import json, sys; sys.path.insert(0, "C:/Users/anaim/ai-research-for-video-/harness/product/seam")
import cv2, numpy as np
import p32_render as p
from lab import load
cv2.setNumThreads(1); r, L = sys.argv[1:]; J = {x["name"][len(r):]: x for f in L.split(",") for x in json.load(open(p.W + "p31/" + f)) if x["name"].startswith(r + "n38_")}; T = []
for i, x in sorted(J.items()):
    D = load(p.DUMP, i); z = np.load(p.W + f"runs/{r}{i}/raw.npz"); F, M = z["faces"], z["mats"]; n = min(len(D["res"]), len(F)); h, w = F.shape[1:3]; m = cv2.resize(p.REGION, (w, h)); m[:int(h * .53)] = 0; m = m > .5; u = w / 512
    hp = lambda g: float(np.abs(cv2.GaussianBlur(g, (0, 0), .8 * u) - cv2.GaussianBlur(g, (0, 0), 3 * u))[m].mean() / g[m].mean() * 100); K = range(0, n, 3); real = lambda k: hp(cv2.cvtColor(cv2.warpAffine(D["frames"][k], M[k], (w, h)), cv2.COLOR_BGR2GRAY).astype(np.float32))
    B = {k: real(k) for k in K}; q = [min(v, n - 1) for v in x["ref_map"][:n]][::3]; E = {k: real(k) for k in set(q)}; A = [hp(cv2.cvtColor(F[k], cv2.COLOR_RGB2GRAY).astype(np.float32)) for k in K]
    T.append((i[4:], np.median([np.linalg.norm(a[0, :2]) for a in M[:n]]) * 512 / w, np.mean(list(B.values())), np.mean([E[k] for k in q]), np.mean(A), len(set(x["ref_map"][:n])))); t = T[-1]; print(f"{t[0]:14} zoom {t[1]:5.2f} real {t[2]:5.2f} example {t[3]:5.2f} made {t[4]:5.2f} made/real {t[4] / t[2]:.2f} example/real {t[3] / t[2]:.2f} examples {t[5]}", flush=True)
V = np.array([t[1:] for t in T], float); rk = lambda x: np.argsort(np.argsort(x)); c = lambda a, b: np.corrcoef(rk(a), rk(b))[0, 1]; q = V[:, 3] / V[:, 1]
print("rank links with made/real: zoom %.2f, real detail %.2f, example/real %.2f; made with example %.2f, made with real %.2f" % (c(q, V[:, 0]), c(q, V[:, 1]), c(q, V[:, 2] / V[:, 1]), c(V[:, 3], V[:, 2]), c(V[:, 3], V[:, 1])))

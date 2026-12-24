"""P40 rule 3: does a made mouth copy its EXAMPLE frame?  p40_example_copy.py ID...  (CPU)
For both arms, per frame: similarity (correlation of grey, lightly blurred, inner-mouth crops) of the made face to (a) the real face of the same moment, (b) the arm's own example frame,
and as a baseline (c) the example of the OTHER arm.  Real faces are cut from the source with the same per-frame matrix the model used."""
import json, os, sys; sys.path.insert(0, "C:/Users/anaim/ai-research-for-video-/harness/product/seam")
import cv2, numpy as np
from lab import load
import p32_render as p
C = {c["name"]: c for c in json.load(open(p.W + "p31/p40.json"))}
def patch(face): h, w = face.shape[:2]; g = cv2.GaussianBlur(cv2.cvtColor(face, cv2.COLOR_BGR2GRAY).astype(np.float32), (0, 0), w / 150); return g[int(h * .58):int(h * .80), int(w * .30):int(w * .70)]
def cc(a, b): a, b = a - a.mean(), b - b.mean(); return float((a * b).sum() / np.sqrt((a * a).sum() * (b * b).sum() + 1e-9))
if __name__ == "__main__":
    for i in sys.argv[1:]:
        D = load(p.DUMP, i); Z = {a: np.load(p.W + f"runs/{r}_{i}/raw.npz") for a, r in (("ls", "p38_ls"), ("far", "p40_far"))}; n = min(len(D["frames"]), len(D["res"])); h, w = Z["ls"]["faces"].shape[1:3]
        real = [patch(cv2.warpAffine(D["frames"][k], Z["ls"]["mats"][k], (w, h))) for k in range(n)]; O = {}
        for a, b in (("ls", "far"), ("far", "ls")):
            m, o = C[("p38_ls_" if a == "ls" else "p40_far_") + i]["ref_map"], C[("p38_ls_" if b == "ls" else "p40_far_") + i]["ref_map"]; F = Z[a]["faces"]
            O[a] = np.array([[cc(patch(F[k]), real[k]), cc(patch(F[k]), real[min(m[k], n - 1)]), cc(patch(F[k]), real[min(o[k], n - 1)])] for k in range(n)])
        f = O["far"][:, 1]; t = np.argsort(-f)[:3]
        print("COPY", i, *[f"{a}: same={O[a][:,0].mean():.3f} own_ex={O[a][:,1].mean():.3f} other_ex={O[a][:,2].mean():.3f} own_ex>.95={np.mean(O[a][:,1] > .95):.2f}" for a in O], "| far top", [(int(k), C["p40_far_" + i]["ref_map"][k], round(float(f[k]), 3)) for k in t], flush=True)

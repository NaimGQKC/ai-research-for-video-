"""The 30 held-out windows of P40 (6 people, liked at 20 passes) drawn again with today's settings, and compared.
p40_now.py jobs OUT.json PASSES      p40_now.py judge PREFIX[+hold][+steady][+soft][,...]      (against the stored p40_far_ runs; +name = that clean-up, no AI, on the drawn faces)
Flicker: back-and-forth change, drawn minus filmed, both lined up alike, 95th percentile in the lower face, per clip.  Paired per clip."""
import json, os, sys, cv2, numpy as np
W = "C:/Users/anaim/ai-video-work/"; C = {c["name"]: c for f in ("p38", "p38b") for c in json.load(open(W + f"p31/{f}.json"))}
IDS = [n[len("p38_ls_"):] for n in C if n.startswith("p38_ls_n38_") and os.path.exists(W + "runs/p40_far_" + n[7:] + "/raw.npz")]


def far_map(i, gap=15, top=.8):   # as in product/seam/p40_cfg.py
    L = np.load(W + f"seam/dump/{i}.npz")["real_lm"].astype(float)[:, 48:68]; g = np.linalg.norm(L[:, 13:16] - L[:, [19, 18, 17]], axis=2).mean(1) / np.linalg.norm(L[:, 0] - L[:, 6], axis=1); ok = np.where(g >= np.quantile(g, top))[0]
    return [int((ok[abs(ok - k) >= gap])[np.argmin(abs(ok[abs(ok - k) >= gap] - k))]) if (abs(ok - k) >= gap).any() else int(ok[np.argmax(abs(ok - k))]) for k in range(len(g))]


def frames(i):
    c = cv2.VideoCapture(C["p38_ls_" + i]["video"]); out = []
    while True:
        ok, im = c.read()
        if not ok: return out
        out.append(im)


def clean(F, steps):   # in the order faces_clean.py uses
    if not steps: return F
    R = os.path.dirname(os.path.abspath(__file__)) + "/../product/"; sys.path[:0] = [R, R + "seam"]
    import importlib.util, lip_clean
    q = importlib.util.spec_from_file_location("steady_pictures", R + "steady.py"); S = importlib.util.module_from_spec(q); q.loader.exec_module(S)
    F = np.ascontiguousarray(F)
    if "hold" in steps: F = lip_clean.hold_colour(F)
    if "steady" in steps: F = S.steady(F)
    if "soft" in steps: F = lip_clean.soften(F)
    return F


def measure(arm, i, F_):
    prefix, *steps = arm.split("+"); z = np.load(W + f"runs/{prefix}{i}/raw.npz"); n = min(len(F_), len(z["faces"])); F, M = clean(z["faces"][:n][..., ::-1], steps), z["mats"][:n]; H, w = F.shape[1:3]
    al = [cv2.warpAffine(f, m, (w, H), flags=cv2.INTER_CUBIC) for f, m in zip(F_[:n], M)]; low = (slice(int(H * .4), int(H * .92)), slice(int(w * .18), int(w * .82)))
    g = lambda A: np.stack([cv2.GaussianBlur(cv2.cvtColor(np.ascontiguousarray(a), cv2.COLOR_BGR2GRAY).astype(np.float32), (0, 0), 2) for a in A]); a, b = g(F), g(al); sh = lambda x: np.abs(x[2:] - 2 * x[1:-1] + x[:-2]).mean(0)
    detail = np.mean([cv2.Laplacian(cv2.cvtColor(np.ascontiguousarray(x), cv2.COLOR_BGR2GRAY)[int(H * .5):int(H * .9), int(w * .25):int(w * .75)], cv2.CV_32F).std() for x in F[::10]])
    return float(np.percentile(cv2.GaussianBlur(np.clip(sh(a) - sh(b), 0, None), (0, 0), 6)[low], 95)), float(detail)


if __name__ == "__main__":
    if sys.argv[1] == "jobs":
        passes = sys.argv[3]; ts = {"1": [999], "2": [999, 500], "3": [999, 500, 24], "2low": [999, 300], "2high": [999, 700], "4": [999, 645, 343, 24], "20": [999]}[passes]; o = []
        for i in IDS:
            c = C["p38_ls_" + i]; o.append(dict(steps=len(ts), plan={"ts": ts, "solver": "dpm"}, guidance=1.5, seq_cfg=True, vae_slicing=True, frames=16, cache_face=True, mask_paste=True, faces_only=True, ref_once=True, fast_save=True, cut_decode=True, windows="shift", video=c["video"], audio=c["audio"], ref_map=far_map(i), name=f"now{passes}_{i}", skip_done=True))
            if passes == "20": o[-1]["steps"] = 20; del o[-1]["plan"]   # as P40 was drawn
        json.dump(o, open(sys.argv[2], "w")); print(len(o), "jobs")
    else:
        arms = ["p40_far_"] + sys.argv[2].split(","); R = {a: {} for a in arms}
        for i in IDS:
            F_ = frames(i)
            for a in arms:
                if os.path.exists(W + f"runs/{a.split('+')[0]}{i}/raw.npz"): R[a][i] = measure(a, i, F_)
        for a in arms[1:]:
            both = [i for i in IDS if i in R[a]]; x = np.array([R["p40_far_"][i] for i in both]); y = np.array([R[a][i] for i in both]); d = y[:, 0] - x[:, 0]; g = np.random.default_rng(0); who = [i.rsplit("_", 1)[0] for i in both]; P = sorted(set(who))
            boot = [np.mean([d[k] for p in g.choice(P, len(P)) for k in np.flatnonzero(np.array(who) == p)]) for _ in range(4000)]
            print(f"RESULT {a:6s} against 20 passes, {len(both)} clips, {len(P)} people: flicker {x[:, 0].mean():.2f} -> {y[:, 0].mean():.2f} (change {d.mean():+.2f}, 95 % {np.quantile(boot, .025):+.2f} to {np.quantile(boot, .975):+.2f}; worse in {int((d > 0).sum())} clips), detail {x[:, 1].mean():.2f} -> {y[:, 1].mean():.2f}")
            for p in P: k = [j for j, q in enumerate(who) if q == p]; print(f"RESULT    {p:20s} {x[k, 0].mean():.2f} -> {y[k, 0].mean():.2f}")

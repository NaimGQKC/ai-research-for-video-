"""P72: are lips drawn from the per-person store the same picture as lips drawn without it?  p72_same.py CLIP ...
Mean difference (of 255) inside the mouth area of the drawn faces, per frame: from the store against normal (pass: mean < 1, no frame > 2); control: other words against normal."""
import csv, sys, numpy as np
W = "C:/Users/anaim/ai-video-work/runs/"; ok = True; T = {r["name"]: r for r in csv.DictReader(open(W + "profile_v2.csv"))}
for i in sys.argv[1:]:
    F = {k: np.load(f"{W}p72_{k}_{i}/raw.npz") for k in ("norm", "fill", "from")}; f = {k: v["faces"].astype(np.int16) for k, v in F.items()}; h, w = f["norm"].shape[1:3]; a = np.s_[:, int(h * .55):int(h * .85), int(w * .25):int(w * .75)]
    d = {k: np.abs(f[k][a] - f["norm"][a]).mean((1, 2, 3)) for k in ("from", "fill")}; good = d["from"].mean() < 1 and d["from"].max() < 2 and d["fill"].mean() > 3 * d["from"].mean(); ok &= bool(good)
    print(f"{i}: from store {d['from'].mean():.2f} (worst frame {d['from'].max():.2f}), other words {d['fill'].mean():.2f}, matrices differ by {np.abs(F['from']['mats'] - F['norm']['mats']).max():.4f} {'ok' if good else 'OUT'}")
    for k in ("norm", "fill", "from"): r = T[f"p72_{k}_{i}"]; print(f"   {k:5} whole {r['wall_s']} s, network {r['unet_s']}, faces {r['face_align_s']}, encoding {r['vae_enc_s']}, decoding {r['vae_decode_s']}")
print("PASSED" if ok else "NOT PASSED")

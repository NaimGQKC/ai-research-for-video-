"""P72 step 2: p72_pair.py RUN_A RUN_B [OUT.jpg]: difference of the drawn mouths per frame, times of both runs, and the 8 most different frames (A above B)."""
import csv, sys, cv2, numpy as np
W = "C:/Users/anaim/ai-video-work/runs/"; A, B = sys.argv[1:3]; T = {r["name"]: r for r in csv.DictReader(open(W + "profile_v2.csv"))}
f, g = (np.load(f"{W}{x}/raw.npz")["faces"] for x in (A, B)); h, w = f.shape[1:3]; a = np.s_[:, int(h * .55):int(h * .85), int(w * .25):int(w * .75)]
d = np.array([np.abs(x.astype(np.int16) - y).mean() for x, y in zip(f[a], g[a])]); print(f"{A} against {B}: mean {d.mean():.2f}, worst frame {d.max():.2f} (number {d.argmax()})")
for x in (A, B): r = T[x]; print(f"   {x:14} whole {r['wall_s']} s, faces {r['face_align_s']}, encoding {r['vae_enc_s']}, network {r['unet_s']} ({r['unet_calls']} calls), decoding {r['vae_decode_s']}")
if len(sys.argv) > 3:
    k = []
    for i in np.argsort(-d):
        if all(abs(i - j) > 5 for j in k): k.append(int(i))
        if len(k) == 8: break
    cv2.imwrite(sys.argv[3], np.vstack([np.hstack([cv2.resize(x[i][int(h * .45):int(h * .95)][:, :, ::-1], (230, 153)) for i in sorted(k)]) for x in (f, g)]))

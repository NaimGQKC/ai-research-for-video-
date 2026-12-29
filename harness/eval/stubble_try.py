"""Stubble back: below the lower lip, the drawn face takes the FINE grain of the filmed face (warped onto the drawn shape), and keeps its own colours and shapes."""
import cv2, numpy as np, os, shutil, json, mediapipe as mp
W = "C:/Users/anaim/ai-video-work/"; OUT = "C:/Users/anaim/ai-video-work/speed_env/"; B = W + "pairs/bread/"
c = cv2.VideoCapture(B + "low3_big2/all_in.mp4"); real = []
while True:
    ok, im = c.read()
    if not ok: break
    real.append(im)
z = dict(np.load(W + "runs/soc_low3_big2_all/raw.npz")); F = z["faces"][..., ::-1].copy(); M = z["mats"]; H, Wd = F.shape[1:3]
fm = mp.solutions.face_mesh.FaceMesh(static_image_mode=False, max_num_faces=1, refine_landmarks=False, min_detection_confidence=.3)
LIP_LOW = [61, 146, 91, 181, 84, 17, 314, 405, 321, 375, 291]; JAW = [288, 397, 365, 379, 378, 400, 377, 152, 148, 176, 149, 150, 136, 172, 58]
dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); gy, gx = np.mgrid[0:H, 0:Wd].astype(np.float32)
out = F.copy(); found = 0; last = None; masks = []
for i, d in enumerate(F):
    r = fm.process(cv2.copyMakeBorder(d, 120, 120, 120, 120, cv2.BORDER_REPLICATE)[..., ::-1].copy())
    if r.multi_face_landmarks:
        p = np.array([(q.x * (Wd + 240) - 120, q.y * (H + 240) - 120) for q in r.multi_face_landmarks[0].landmark]); last = p; found += 1
    if last is None: masks.append(np.zeros((H, Wd), np.float32)); continue
    m = np.zeros((H, Wd), np.uint8); lip = last[LIP_LOW] + (0, H * .018); cv2.fillPoly(m, [np.round(np.vstack([lip, last[JAW] + (0, H * .014)])).astype(np.int32)], 255)
    m = cv2.GaussianBlur(cv2.erode(m, np.ones((5, 5), np.uint8)), (0, 0), 5).astype(np.float32) / 255; masks.append(m)
    o = cv2.warpAffine(real[min(i, len(real) - 1)], M[i], (Wd, H), flags=cv2.INTER_CUBIC)
    gd, go = cv2.cvtColor(d, cv2.COLOR_BGR2GRAY), cv2.cvtColor(o, cv2.COLOR_BGR2GRAY)
    fl = dis.calc(cv2.GaussianBlur(gd, (0, 0), 2), cv2.GaussianBlur(go, (0, 0), 2), None)
    fl = cv2.GaussianBlur(fl, (0, 0), 9)
    w = cv2.remap(go, gx + fl[..., 0], gy + fl[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    fine = lambda g: g - cv2.GaussianBlur(g, (0, 0), 1.6)
    add = np.clip(1.1 * fine(w), -24, 16) - fine(gd.astype(np.float32))   # clipped: a mis-matched edge must not print a second outline
    out[i] = np.clip(d + (m * add)[..., None], 0, 255).astype(np.uint8)
print("face found on", found, "of", len(F))
y0, y1, x0, x1 = int(H * .84), int(H * .99), int(Wd * .30), int(Wd * .70)
def stats(f):
    g = np.stack([cv2.cvtColor(np.ascontiguousarray(x[y0:y1, x0:x1]), cv2.COLOR_BGR2GRAY) for x in f]).astype(np.float32); hp = g - np.stack([cv2.GaussianBlur(x, (0, 0), 2) for x in g])
    return hp.std((1, 2)).mean(), np.abs(np.diff(hp, axis=0)).mean()
al0 = [cv2.warpAffine(real[min(i, len(real) - 1)], M[i], (Wd, H)) for i in range(len(M))]
for n, f in (("real", al0), ("2 passes", F), ("with stubble", out)):
    g = [cv2.cvtColor(np.ascontiguousarray(x), cv2.COLOR_BGR2GRAY).astype(np.float32) for x in f]; print(f"RESULT {n}: grain inside the chin area {np.mean([np.abs(x - cv2.GaussianBlur(x, (0, 0), 2))[masks[i] > .9].mean() for i, x in enumerate(g)]):.2f}")
al = np.stack([cv2.warpAffine(real[min(i, len(real) - 1)], M[i], (Wd, H)) for i in range(len(M))])
rows = []
for n, f in (("real", al), ("2 passes", F), ("with stubble", out)):
    row = np.hstack([cv2.resize(np.ascontiguousarray(f[i][int(H * .76):H, int(Wd * .27):int(Wd * .73)]), None, fx=2.0, fy=2.0, interpolation=cv2.INTER_CUBIC) for i in (40, 42, 200, 202, 360)]); cv2.putText(row, n, (8, 26), 0, .8, (0, 255, 255), 2); rows.append(row)
cv2.imwrite(OUT + "stub_rows.png", np.vstack(rows))
os.makedirs(B + "LINE_stub", exist_ok=True); [shutil.copy(B + "low3_big2/" + x, B + "LINE_stub/" + x) for x in ("all_in.mp4", "all_in.wav", "plan.json", "story.json", "lips.json")]
os.makedirs(W + "runs/soc_LINE_stub_all", exist_ok=True); z["faces"] = out[..., ::-1]; np.savez(W + "runs/soc_LINE_stub_all/raw.npz", **z)

import subprocess
for n, f in (("real", al0), ("2 passes", F), ("with stubble", out)):
    g = [cv2.cvtColor(np.ascontiguousarray(x), cv2.COLOR_BGR2GRAY).astype(np.float32) for x in f]; h = [x - cv2.GaussianBlur(x, (0, 0), 2) for x in g]
    print(f"RESULT {n}: grain changing frame to frame {np.mean([np.abs(h[i] - h[i-1])[masks[i] > .9].mean() for i in range(1, len(h))]):.2f}")

"""P27 lab, step 2 (CPU only): paste the saved mouth crops in different ways and look at them.
    python lab.py sheet DUMPDIR ID ARM OUT.png [--step 3]     zoomed mouth grid; ARM = m7 | s7 | mask (mask outline) | real"""
import os, sys, argparse
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paste_core import tight, corner_polys, hull

def load(d, i):
    z = np.load(os.path.join(d, f"{i}.npz"), allow_pickle=False); D = {k: z[k] for k in z.files}
    cap = cv2.VideoCapture(str(D["video"])); D["frames"] = []
    for _ in range(int(D["start"])): assert cap.grab()   # read in order, as dump.py did: seeking can land on the wrong frame
    for _ in range(len(D["res"])):
        ok, fr = cap.read(); assert ok; D["frames"].append(fr)
    cap.release(); D["s_disp"] = D["base"] - D["base"].mean(0, keepdims=True); return D

def paste(D, k, arm):
    ori, res, box, rlm, g68 = D["frames"][k], D["res"][k], [int(v) for v in D["boxes"][k]], D["real_lm"][k], D["glm"][k]
    if arm == "real": return ori
    if arm == "m7": return tight(ori, res, box, rlm, 7, g68=g68)
    if arm == "s7": return tight(ori, res, box, rlm, 7, "s", g68=g68, disp=D["s_disp"][k])
    if arm in ("k6", "k10"): return tight(ori, res, box, rlm, 7, "s", g68=g68, disp=D["s_disp"][k], corner=int(arm[1:]))
    if arm == "blur":   # control: the s7 picture with only the corner areas blurred (no new content)
        o = paste(D, k, "s7"); s = (box[2] - box[0]) / 256.0; m = np.zeros(o.shape[:2], np.float32)
        for e in corner_polys(rlm, s, 10): m = np.maximum(m, hull(e, o.shape, 1))
        m = cv2.GaussianBlur(m, (0, 0), 2.5 * s)[..., None]; return np.clip(m * cv2.GaussianBlur(o, (0, 0), 1.5 * s) + (1 - m) * o, 0, 255).astype(np.uint8)
    if arm == "mask":   # red = generated mouth points, green = real mouth points (hulls)
        o = ori.copy()
        for pts, col in ((g68[48:68], (0, 0, 255)), (rlm[48:68], (0, 255, 0))): cv2.polylines(o, [cv2.convexHull(pts.astype(np.int32))], True, col, 1)
        return o
    raise SystemExit("unknown arm " + arm)

def mouth_box(D):
    p = np.concatenate([D["real_lm"][:, 48:68].reshape(-1, 2), D["glm"][:, 48:68].reshape(-1, 2)])
    cx, cy = np.median(D["real_lm"][:, 48:68].mean(1), axis=0); w = np.median(np.ptp(D["real_lm"][:, 48:68, 0], axis=1)) * 1.9
    return int(cx - w / 2), int(cy - w * 0.38), int(cx + w / 2), int(cy + w * 0.5)

def sheet(D, frames_out, step, cols=5, cell=340):
    x1, y1, x2, y2 = mouth_box(D); tiles = []
    for k in range(0, len(D["res"]), step):
        t = cv2.resize(frames_out(k)[y1:y2, x1:x2], (cell, int(cell * (y2 - y1) / (x2 - x1))), interpolation=cv2.INTER_CUBIC)
        cv2.putText(t, str(k), (6, 20), 0, 0.6, (255, 255, 255), 2); tiles.append(t)
    while len(tiles) % cols: tiles.append(np.zeros_like(tiles[0]))
    return np.vstack([np.hstack(tiles[i:i + cols]) for i in range(0, len(tiles), cols)])

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["sheet"]); ap.add_argument("dump"); ap.add_argument("id"); ap.add_argument("arm"); ap.add_argument("out"); ap.add_argument("--step", type=int, default=3); a = ap.parse_args()
    D = load(a.dump, a.id); cv2.imwrite(a.out, sheet(D, lambda k: paste(D, k, a.arm), a.step)); print(a.out)

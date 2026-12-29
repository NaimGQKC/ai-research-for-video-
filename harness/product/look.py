"""Another outfit without filming again: recolours the jacket and the top in a finished face clip (doc 80).   latentsync16 python, processor.
look.py IN.mp4 OUT.mp4 --jacket navy --top white      colours: names below or #rrggbb; "keep" leaves a piece as it was filmed
Google's free selfie segmenter (MediaPipe, Apache 2.0) finds the clothes; jacket and top are told apart by brightness, with one limit for the whole clip; folds, light and texture stay, colour and base brightness change.  Lips, face and hair are not touched."""
import os, sys; sys.path.append(os.path.dirname(os.path.abspath(__file__))); import tv_paths
import argparse, os, subprocess, time
from concurrent.futures import ThreadPoolExecutor
import cv2, numpy as np
NAMES = dict(navy="#1c2a54", burgundy="#5c1824", green="#224230", camel="#b08c62", black="#1d1d20", white="#ebe9e4", grey="#8a8a90", sky="#8fb3d9", rust="#9c4a2a"); MODEL = tv_paths.WORK + "look/model/selfie_multiclass.tflite"
rgb = lambda c: [int(NAMES.get(c, c)[i:i + 2], 16) for i in (1, 3, 5)]
def guided(g, p, r, e):   # pulls a soft mask onto the edges of the picture
    B = lambda x: cv2.blur(x, (2 * r + 1, 2 * r + 1)); mg, mp = B(g), B(p); a = (B(g * p) - mg * mp) / (B(g * g) - mg ** 2 + e); return B(a) * g + B(mp - a * mg)
class Clothes:
    def __init__(s):
        import mediapipe as mp; from mediapipe.tasks import python as T; from mediapipe.tasks.python import vision as V
        s.mp = mp; s.s = V.ImageSegmenter.create_from_options(V.ImageSegmenterOptions(base_options=T.BaseOptions(model_asset_buffer=open(MODEL, "rb").read()), output_confidence_masks=True))
    def __call__(s, f): r = s.s.segment(s.mp.Image(image_format=s.mp.ImageFormat.SRGB, data=cv2.cvtColor(cv2.resize(f, (256, 256), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB))); return np.squeeze(r.confidence_masks[4].numpy_view()).copy()
def smooth_light(f): h = cv2.resize(f, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA); return cv2.cvtColor(cv2.bilateralFilter(cv2.medianBlur(h, 5), 7, 40, 8), cv2.COLOR_BGR2LAB)[..., 0].astype(np.float32)
def paint(lab, w, c, base):   # base: usual brightness of this piece in the whole clip, so the colour does not pump
    t = cv2.cvtColor(np.float32([[c]]) / 255, cv2.COLOR_RGB2LAB)[0, 0]; l = np.clip((lab[..., 0] - base) * (1.3 if t[0] > 45 and base < 45 else .8 if t[0] > 80 else 1.) + t[0], 2, 97); k = np.clip(l / max(t[0], 1), .35, 1.5); return lab * (1 - w[..., None]) + np.dstack([l, t[1] * k, t[2] * k]) * w[..., None]
def recolor(frames, jacket, top, seg=None):
    S = seg or [Clothes() for _ in range(4)]; C = [None] * len(frames)   # four finders side by side, each takes every fourth frame
    def find(t):
        for i in range(t, len(frames), len(S)): C[i] = S[t](frames[i])
    with ThreadPoolExecutor(len(S)) as ex: list(ex.map(find, range(len(S))))
    C = [np.average([C[max(0, i - 1)], C[i], C[min(len(C) - 1, i + 1)]], axis=0, weights=[1, 2, 1]).astype(np.float32) for i in range(len(C))]   # a little calmer in time
    H, W = frames[0].shape[:2]; big = lambda x: cv2.resize(x, (W, H), interpolation=cv2.INTER_LINEAR); pick = range(0, len(frames), max(1, len(frames) // 12)); q = np.concatenate([smooth_light(frames[i])[cv2.resize(C[i], (W // 2, H // 2)) > .9] for i in pick]); thr = cv2.threshold(q.astype(np.uint8).reshape(-1, 1), 0, 255, cv2.THRESH_OTSU)[0]; two = min((q < thr).mean(), (q >= thr).mean()) > .08
    bj, bt = (float(np.median(x)) / 2.55 for x in ((q[q < thr], q[q >= thr]) if two else (q, q)))
    def one(i):
        ys, xs = np.where(C[i] > .05)
        if not len(ys): return frames[i]
        y0, y1, x0, x1 = max(0, ys.min() * H // 256 - 24), min(H, (ys.max() + 1) * H // 256 + 24), max(0, xs.min() * W // 256 - 24), min(W, (xs.max() + 1) * W // 256 + 24); box = np.s_[y0 // 2 * 2:y1, x0 // 2 * 2:x1]   # only where clothes are
        f = frames[i][box]; g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255; w = np.clip((guided(g, big(C[i])[box], 6, 1e-4) - .3) / .4, 0, 1); j = 1 / (1 + np.exp((cv2.resize(smooth_light(f), (f.shape[1], f.shape[0])) - thr) / 4)) if two else np.ones_like(w); lab = cv2.cvtColor(f.astype(np.float32) / 255, cv2.COLOR_BGR2LAB)
        if jacket: lab = paint(lab, w * j, jacket, bj)
        if top and two: lab = paint(lab, w * (1 - j), top, bt)
        o = np.clip(cv2.cvtColor(lab.astype(np.float32), cv2.COLOR_LAB2BGR) * 255, 0, 255); r = frames[i].copy(); r[box] = np.where(w[..., None] > 0, o, f).round().astype(np.uint8); return r
    with ThreadPoolExecutor(4) as ex: return list(ex.map(one, range(len(frames))))
if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("inp"); a.add_argument("out"); a.add_argument("--jacket", default="keep"); a.add_argument("--top", default="keep"); a = a.parse_args(); t = time.time(); c = cv2.VideoCapture(a.inp); fps = c.get(5); F = []
    while True:
        ok, f = c.read()
        if not ok: break
        F.append(f)
    cv2.setNumThreads(1); O = recolor(F, *[None if x == "keep" else rgb(x) for x in (a.jacket, a.top)]); h, w = O[0].shape[:2]
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-", "-i", a.inp, "-map", "0:v", "-map", "1:a?", "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p", "-c:a", "copy", a.out], stdin=subprocess.PIPE)
    [p.stdin.write(x.tobytes()) for x in O]; p.stdin.close(); assert p.wait() == 0; print(f"{len(O)} frames in {time.time() - t:.0f} s")

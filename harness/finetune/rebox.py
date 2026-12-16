"""Rebuild a prep.py dataset with the chin-free crop (same frames, same audio features, new pictures and latents).

Run from the MuseTalk folder:  python <this> VIDEO OLD_DATA.npz OUT_DIR
Also writes OUT_DIR/multipliers.json, which the dubbing wrapper uses.
"""
import json
import os
import subprocess
import sys

import cv2
import numpy as np
import torch
from mmpose.apis import inference_topdown, init_model

sys.path.insert(0, os.getcwd())
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chinfree  # noqa: E402
from musetalk.models.vae import VAE  # noqa: E402
from split import FPS  # noqa: E402

video, old, out = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(out, exist_ok=True)
d = np.load(old)
idx, old_boxes = d["idx"], d["boxes"]
wanted = {int(i): k for k, i in enumerate(idx)}
dw = init_model("./musetalk/utils/dwpose/rtmpose-l_8xb32-270e_coco-ubody-wholebody-384x288.py",
                "./models/dwpose/dw-ll_ucoco_384.pth", device="cuda")
W, H = 1920, 1080


def frames():
    pipe = subprocess.Popen(["ffmpeg", "-v", "error", "-i", video, "-vf", f"fps={FPS}", "-f", "rawvideo",
                             "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE, bufsize=10 ** 8)
    i = 0
    while i <= idx.max():
        raw = pipe.stdout.read(W * H * 3)
        if len(raw) < W * H * 3:
            break
        if i in wanted:
            yield wanted[i], np.frombuffer(raw, np.uint8).reshape(H, W, 3)
        i += 1
    pipe.kill()


marks, kept = [None] * len(idx), []
for k, frame in frames():
    x1, y1, x2, y2 = old_boxes[k]
    # landmarks from the old face area (with room to spare) are much faster than searching the whole frame
    res = inference_topdown(dw, frame, np.array([[x1 - 40, y1 - 40, x2 + 40, y2 + 40]]))
    marks[k] = res[0].pred_instances.keypoints[0][23:91].astype(np.float32)
    if len(kept) % 500 == 0:
        print("landmarks", len(kept), flush=True)
    kept.append(k)
mult = chinfree.fit_multipliers([marks[k] for k in kept], [old_boxes[k] for k in kept])
json.dump(mult, open(os.path.join(out, "multipliers.json"), "w"))
print("multipliers", mult, flush=True)

vae = VAE(model_path="./models/sd-vae", use_float16=False)
crops, boxes = d["crops"].copy(), old_boxes.copy()
lat, mlat = d["lat"].copy(), d["mlat"].copy()
for n, (k, frame) in enumerate(frames()):
    x1, y1, x2, y2 = chinfree.box(marks[k], mult, W, H)
    crops[k] = cv2.resize(frame[y1:y2, x1:x2], (256, 256), interpolation=cv2.INTER_LANCZOS4)
    boxes[k] = (x1, y1, x2, y2)
    with torch.no_grad():
        z = vae.get_latents_for_unet(crops[k])[0]
    mlat[k], lat[k] = z[:4].half().cpu().numpy(), z[4:].half().cpu().numpy()
    if n % 1000 == 0:
        print("encoded", n, flush=True)
np.savez(os.path.join(out, "data.npz"), idx=idx, lat=lat, mlat=mlat, audio=d["audio"], crops=crops,
         boxes=boxes, is_test=d["is_test"])
print("saved", len(idx), flush=True)

"""Paired test on held-out speech: the model sees the real frame with the mouth hidden, a reference picture from
another moment, and the audio. We compare what it draws with what the mouth really did.

Run from the MuseTalk folder:  python <this> DATA.npz OUT.csv NAME=weights.pth [NAME=weights.pth ...]
Extra rows: "ceiling" (real frame through the image codec only) and NAME+wrongaudio (audio from 4 s away).
"""
import csv
import os
import sys

import cv2
import numpy as np
import torch
from mmpose.apis import inference_topdown, init_model

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import DEV, Vgg, load_unet, load_vae, positional, to_img  # noqa: E402
from split import FPS, HELD_OUT  # noqa: E402

data, out_csv = sys.argv[1], sys.argv[2]
models = [a.split("=", 1) for a in sys.argv[3:]]
d = np.load(data)
idx, lat, mlat, audio, crops, is_test = (d[k] for k in ("idx", "lat", "mlat", "audio", "crops", "is_test"))
test = np.where(is_test)[0]
train = np.where(~is_test & (crops.mean((1, 2, 3)) > 40))[0]
rng = np.random.default_rng(7)
refs = rng.choice(train, size=len(test))  # same reference pictures for every model
lang = np.array(["en" if HELD_OUT["en_speech"][0] <= idx[i] / FPS < HELD_OUT["en_speech"][1] else "es" for i in test])
wrong = np.empty_like(test)
for code in ("en", "es"):
    where = np.where(lang == code)[0]
    wrong[where] = test[np.roll(where, 4 * FPS)]

dw = init_model("./musetalk/utils/dwpose/rtmpose-l_8xb32-270e_coco-ubody-wholebody-384x288.py",
                "./models/dwpose/dw-ll_ucoco_384.pth", device=DEV)


def openness(crop):
    """Inner-lip gap divided by the distance between the eyes' outer corners."""
    pts = inference_topdown(dw, crop)[0].pred_instances.keypoints[0][23:91]
    gap = np.mean([np.linalg.norm(pts[a] - pts[b]) for a, b in ((61, 67), (62, 66), (63, 65))])
    return gap / np.linalg.norm(pts[36] - pts[45])


def sharp(crop):
    return cv2.Laplacian(cv2.cvtColor(crop[140:236, 56:200], cv2.COLOR_BGR2GRAY), cv2.CV_64F).var()


vae = load_vae(torch.float16)
vgg = Vgg()
sf = vae.config.scaling_factor


def decode(z):
    img = vae.decode(z.half() / sf).sample.float()
    out = ((img / 2 + 0.5).clamp(0, 1) * 255).round().permute(0, 2, 3, 1).cpu().numpy().astype(np.uint8)
    return np.ascontiguousarray(out[..., ::-1])


real_open = np.array([openness(crops[i]) for i in test])
real_sharp = np.array([sharp(crops[i]) for i in test])
rows, per_frame = [], {"idx": idx[test], "lang": lang, "real_open": real_open}


def score(name, imgs):
    op = np.array([openness(c) for c in imgs])
    l1, perc = [], []
    for s in range(0, len(test), 8):
        a, b = to_img(imgs[s:s + 8])[:, :, 128:], to_img(crops[test[s:s + 8]])[:, :, 128:]
        for k in range(len(a)):
            l1.append((a[k] - b[k]).abs().mean().item() * 127.5)
            perc.append(vgg(a[k:k + 1], b[k:k + 1]).item())
    ratio = np.array([sharp(c) for c in imgs]) / real_sharp
    per_frame[name + "_open"] = op
    for code in ("en", "es", "all"):
        m = np.ones(len(test), bool) if code == "all" else lang == code
        closed = real_open[m] <= np.quantile(real_open[m], 0.2)
        thresh = np.quantile(real_open[m], 0.35)
        rows.append(dict(model=name, lang=code, frames=int(m.sum()),
                         mouth_corr=round(float(np.corrcoef(op[m], real_open[m])[0, 1]), 3),
                         open_error=round(float(np.abs(op[m] - real_open[m]).mean()), 4),
                         closes_when_real_closes=round(float((op[m][closed] <= thresh).mean()), 3),
                         open_range_vs_real=round(float(op[m].std() / real_open[m].std()), 3),
                         lower_face_l1=round(float(np.array(l1)[m].mean()), 2),
                         perceptual=round(float(np.array(perc)[m].mean()), 4),
                         mouth_sharpness_vs_real=round(float(np.median(ratio[m])), 3)))
        print(rows[-1], flush=True)


with torch.no_grad():
    score("ceiling", np.concatenate([decode(torch.from_numpy(lat[test[s:s + 8]]).to(DEV).float())
                                     for s in range(0, len(test), 8)]))
    for name, weights in models:
        unet = load_unet(weights, torch.float16).eval()
        for tag, source in (("", test), ("+wrongaudio", wrong)):
            imgs = []
            for s in range(0, len(test), 8):
                ids, rf, au = test[s:s + 8], refs[s:s + 8], source[s:s + 8]
                inp = torch.from_numpy(np.concatenate([mlat[ids], lat[rf]], axis=1)).to(DEV).half()
                cond = positional(torch.from_numpy(audio[au]).to(DEV).float()).half()
                imgs.append(decode(unet(inp, torch.tensor([0], device=DEV), encoder_hidden_states=cond).sample))
            score(name + tag, np.concatenate(imgs))
        del unet
        torch.cuda.empty_cache()

with open(out_csv, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
np.savez(out_csv.replace(".csv", "_frames.npz"), **per_frame)

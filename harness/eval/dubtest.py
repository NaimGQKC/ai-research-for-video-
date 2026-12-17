"""The test that counts: redraw held-out footage with new speech, then measure what the mouth does.

Run from the MuseTalk folder:  python <this> CLIPS_DIR OUT_DIR NAME=unet.pth[,multipliers.json] [NAME=...]
With multipliers.json the model gets the chin-free crop, otherwise MuseTalk's own crop.
Each model is run on 4 pairings (English/Spanish speech x English/Spanish footage).
Videos go to OUT_DIR/{name}_{speech}_on_{footage}.mp4, numbers to OUT_DIR/{name}.json.
"""
import contextlib
import io
import json
import os
import subprocess
import sys

import cv2
import numpy as np
import torch
from mmpose.apis import inference_topdown
from transformers import WhisperModel

sys.path.insert(0, os.getcwd())
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "finetune"))
import chinfree  # noqa: E402
import musetalk.utils.preprocessing as pp  # noqa: E402
from musetalk.utils.audio_processor import AudioProcessor  # noqa: E402
from musetalk.utils.blending import get_image  # noqa: E402
from musetalk.utils.face_parsing import FaceParsing  # noqa: E402
from musetalk.utils.utils import load_all_model  # noqa: E402

clips, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
FFMPEG = os.path.join(os.path.dirname(sys.executable), "Library", "bin", "ffmpeg.exe")
LANGS = ("en", "es")
dev = "cuda"


def frames(path):
    cap, result = cv2.VideoCapture(path), []
    while True:
        ok, f = cap.read()
        if not ok:
            return result
        result.append(f)


def landmarks(f):
    """Two passes: find the face on the whole picture, then measure again on just the face."""
    rough = inference_topdown(pp.model, f)[0].pred_instances.keypoints[0][23:91]
    (x1, y1), (x2, y2) = rough.min(0), rough.max(0)
    pad = 0.15 * (x2 - x1)
    box = np.array([[x1 - pad, y1 - pad, x2 + pad, y2 + pad]])
    return inference_topdown(pp.model, f, box)[0].pred_instances.keypoints[0][23:91].astype(np.float32)


def openness(pts):
    gap = np.mean([np.linalg.norm(pts[a] - pts[b]) for a, b in ((61, 67), (62, 66), (63, 65))])
    return gap / np.linalg.norm(pts[36] - pts[45])


def detail(before, after, pts):
    """Fine detail (edge energy) after vs before, around the mouth and on the chin."""
    mouth = pts[48:68]
    (mx1, my1), (mx2, my2) = mouth.min(0).astype(int), mouth.max(0).astype(int)
    result = []
    for x1, y1, x2, y2 in ((mx1 - 10, my1 - 10, mx2 + 10, my2 + 10), (mx1, my2 + 5, mx2, int(pts[8][1]))):
        a, b = (cv2.Laplacian(cv2.cvtColor(f[y1:y2, x1:x2], cv2.COLOR_BGR2GRAY), cv2.CV_64F).var()
                for f in (before, after))
        result.append(b / a)
    return result


def encode(video, wav, path):
    h, w = video[0].shape[:2]
    pipe = subprocess.Popen([FFMPEG, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}",
                             "-r", "25", "-i", "-", "-i", wav, "-c:v", "libx264", "-crf", "16", "-pix_fmt",
                             "yuv420p", "-c:a", "aac", "-shortest", path], stdin=subprocess.PIPE)
    for f in video:
        pipe.stdin.write(f.tobytes())
    pipe.stdin.close()
    pipe.wait()


# footage and speech, measured once
cache = {}
for lang in LANGS:
    driver = frames(f"{clips}/{lang}_driver.mp4")
    pts = [landmarks(f) for f in driver]
    pp.read_imgs = lambda items: items
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        boxes, _ = pp.get_landmark_and_bbox(driver, 0)
    real_open = np.array([openness(landmarks(f)) for f in frames(f"{clips}/{lang}_real.mp4")])
    cache[lang] = dict(driver=driver, pts=pts, boxes=boxes, open=np.array([openness(p) for p in pts]),
                       real=real_open)

fp = FaceParsing(left_cheek_width=90, right_cheek_width=90)
ap = AudioProcessor(feature_extractor_path="./models/whisper")
whisper = WhisperModel.from_pretrained("./models/whisper").to(dev, torch.float16).eval()
with torch.no_grad():
    for lang in LANGS:
        feats, n = ap.get_audio_feature(f"{clips}/{lang}.wav")
        cache[lang]["audio"] = ap.get_whisper_chunk(feats, dev, torch.float16, whisper, n, fps=25).cpu()

for spec in sys.argv[3:]:
    name, rest = spec.split("=", 1)
    weights, _, multipliers = rest.partition(",")
    mult = json.load(open(multipliers)) if multipliers else None
    vae, unet, pe = load_all_model(unet_model_path=weights, unet_config="models/musetalkV15/musetalk.json",
                                   device=dev)
    pe = pe.half().to(dev)
    vae.vae = vae.vae.half().to(dev)
    vae._use_float16 = True
    unet.model = unet.model.half().to(dev)
    report = {}
    for speech in LANGS:
        for footage in LANGS:
            c = cache[footage]
            chunks = cache[speech]["audio"]
            count = min(len(c["driver"]), len(chunks))
            cut = []
            for f, p, (x1, y1, x2, y2) in zip(c["driver"][:count], c["pts"], c["boxes"]):
                if mult:
                    cut.append(chinfree.box(p, mult, f.shape[1], f.shape[0]))
                else:
                    cut.append((int(x1), int(y1), int(x2), min(int(y2) + 10, f.shape[0])))
            video = []
            for s in range(0, count, 8):
                ids = range(s, min(s + 8, count))
                with torch.no_grad():
                    z = torch.cat([vae.get_latents_for_unet(cv2.resize(
                        c["driver"][i][cut[i][1]:cut[i][3], cut[i][0]:cut[i][2]], (256, 256),
                        interpolation=cv2.INTER_LANCZOS4)) for i in ids])
                    pred = unet.model(z.half(), torch.tensor([0], device=dev),
                                      encoder_hidden_states=pe(chunks[s:s + 8].to(dev))).sample
                    drawn = vae.decode_latents(pred)
                for i, face in zip(ids, drawn):
                    x1, y1, x2, y2 = cut[i]
                    face = cv2.resize(face.astype(np.uint8), (x2 - x1, y2 - y1))
                    video.append(np.ascontiguousarray(
                        get_image(c["driver"][i].copy(), face, [x1, y1, x2, y2], mode="jaw", fp=fp)))
            tag = f"{speech}_on_{footage}"
            encode(video, f"{clips}/{speech}.wav", f"{out}/{name}_{tag}.mp4")
            out_open = np.array([openness(landmarks(f)) for f in video])
            real = cache[speech]["real"][:count]
            details = np.array([detail(a, b, p) for a, b, p in zip(c["driver"], video, c["pts"])])
            report[tag] = dict(
                follows_new_speech=round(float(np.corrcoef(out_open, real)[0, 1]), 3),
                copies_old_footage=round(float(np.corrcoef(out_open, c["open"][:count])[0, 1]), 3),
                movement_vs_real=round(float(out_open.std() / real.std()), 3),
                mouth_detail=round(float(np.median(details[:, 0])), 3),
                chin_detail=round(float(np.median(details[:, 1])), 3))
            print(name, tag, report[tag], flush=True)
    report["mean"] = {k: round(float(np.mean([v[k] for v in report.values()])), 3) for k in next(iter(report.values()))}
    for speech in LANGS:
        report[f"mean_{speech}_speech"] = {
            k: round(float(np.mean([report[f"{speech}_on_{f}"][k] for f in LANGS])), 3) for k in report["mean"]}
    print(name, "MEAN", report["mean"], flush=True)
    json.dump(report, open(f"{out}/{name}.json", "w"), indent=1)
    del vae, unet
    torch.cuda.empty_cache()

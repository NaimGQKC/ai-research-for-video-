"""Untrained MuseTalk, four ways of cropping and pasting, on the same footage and speech. No training.

Run from the MuseTalk folder:  python <this> CLIPS_DIR OUT_DIR
CLIPS_DIR holds {en,es}_driver.mp4 (footage to redraw), {en,es}_real.mp4 and {en,es}.wav (new speech).
Variants: standard | mouth_only (paste just mouth and chin) | tight85 / tight70 (smaller crop, mouth-only paste).
Writes OUT_DIR/crops_{lang}.mp4 (side by side, zoomed on the face) and OUT_DIR/crops.json.
"""
import json
import os
import subprocess
import sys
import time

import cv2
import numpy as np
import torch
from mmpose.apis import inference_topdown
from transformers import WhisperModel

sys.path.insert(0, os.getcwd())
import musetalk.utils.preprocessing as pp  # noqa: E402
from musetalk.utils.audio_processor import AudioProcessor  # noqa: E402
from musetalk.utils.blending import get_image  # noqa: E402
from musetalk.utils.face_parsing import FaceParsing  # noqa: E402
from musetalk.utils.utils import load_all_model  # noqa: E402

clips, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
FFMPEG = os.path.join(os.path.dirname(sys.executable), "Library", "bin", "ffmpeg.exe")
VARIANTS = [("standard", 1.0, False), ("mouth_only", 1.0, True), ("tight85", 0.85, True), ("tight70", 0.70, True)]
dev = "cuda"
timing = {}


def timed(name, fn):
    torch.cuda.synchronize()
    t = time.time()
    result = fn()
    torch.cuda.synchronize()
    timing[name] = timing.get(name, 0.0) + time.time() - t
    return result


def frames(path):
    cap, result = cv2.VideoCapture(path), []
    while True:
        ok, f = cap.read()
        if not ok:
            return result
        result.append(f)


def landmarks(f):
    return inference_topdown(pp.model, f)[0].pred_instances.keypoints[0][23:91]


def openness(pts):
    gap = np.mean([np.linalg.norm(pts[a] - pts[b]) for a, b in ((61, 67), (62, 66), (63, 65))])
    return gap / np.linalg.norm(pts[36] - pts[45])


def regions(pts):
    """Mouth box and chin box (x1, y1, x2, y2), from the landmarks of the untouched footage."""
    mouth = pts[48:68]
    mx1, my1 = mouth.min(0)
    mx2, my2 = mouth.max(0)
    chin_bottom = pts[8][1]
    return (int(mx1) - 10, int(my1) - 10, int(mx2) + 10, int(my2) + 10), (int(mx1), int(my2) + 5, int(mx2), int(chin_bottom))


def sharpness(f, box):
    x1, y1, x2, y2 = box
    patch = cv2.cvtColor(f[y1:y2, x1:x2], cv2.COLOR_BGR2GRAY)
    return cv2.Laplacian(patch, cv2.CV_64F).var()


def mouth_mask(shape, pts):
    """Soft ellipse from just under the nose to a little below the chin, about 1.8 mouth widths wide."""
    mouth = pts[48:68]
    centre_x = mouth[:, 0].mean()
    width = mouth[:, 0].max() - mouth[:, 0].min()
    top = (pts[33][1] + mouth[:, 1].min()) / 2
    bottom = pts[8][1] + 0.25 * (pts[8][1] - pts[33][1])
    mask = np.zeros(shape[:2], np.float32)
    cv2.ellipse(mask, (int(centre_x), int((top + bottom) / 2)), (int(width * 0.95), int((bottom - top) / 2)),
                0, 0, 360, 1.0, -1)
    k = int(width * 0.35) | 1
    return cv2.GaussianBlur(mask, (k, k), 0)[..., None]


def encode(video, wav, path):
    h, w = video[0].shape[:2]
    pipe = subprocess.Popen([FFMPEG, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}",
                             "-r", "25", "-i", "-", "-i", wav, "-c:v", "libx264", "-crf", "16", "-pix_fmt",
                             "yuv420p", "-c:a", "aac", "-shortest", path], stdin=subprocess.PIPE)
    for f in video:
        pipe.stdin.write(f.tobytes())
    pipe.stdin.close()
    pipe.wait()


vae, unet, pe = load_all_model(unet_model_path="models/musetalkV15/unet.pth",
                               unet_config="models/musetalkV15/musetalk.json", device=dev)
pe = pe.half().to(dev)
vae.vae = vae.vae.half().to(dev)
vae._use_float16 = True
unet.model = unet.model.half().to(dev)
ap = AudioProcessor(feature_extractor_path="./models/whisper")
whisper = WhisperModel.from_pretrained("./models/whisper").to(dev, torch.float16).eval()
fp = FaceParsing(left_cheek_width=90, right_cheek_width=90)
report = {}

for lang in ("en", "es"):
    driver = frames(f"{clips}/{lang}_driver.mp4")
    real = frames(f"{clips}/{lang}_real.mp4")
    wav = f"{clips}/{lang}.wav"
    with torch.no_grad():
        feats, n = ap.get_audio_feature(wav)
        chunks = timed("audio", lambda: ap.get_whisper_chunk(feats, dev, torch.float16, whisper, n, fps=25))
    count = min(len(driver), len(chunks))
    driver = driver[:count]
    pts = timed("find face", lambda: [landmarks(f) for f in driver])
    import contextlib
    import io
    pp.read_imgs = lambda items: items
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        boxes, _ = timed("find face", lambda: pp.get_landmark_and_bbox(driver, 0))
    real_open = np.array([openness(landmarks(f)) for f in real[:count]])
    drv_open = np.array([openness(p) for p in pts])
    videos = {}
    for name, scale, mouth_only in VARIANTS:
        cut = []
        for f, p, (x1, y1, x2, y2) in zip(driver, pts, boxes):
            y2 = min(y2 + 10, f.shape[0])
            ax, ay = p[48:68].mean(0)  # shrink towards the mouth so it stays in the same place in the crop
            cut.append((int(ax + scale * (x1 - ax)), int(ay + scale * (y1 - ay)),
                        int(ax + scale * (x2 - ax)), int(ay + scale * (y2 - ay))))
        drawn = []
        for s in range(0, count, 8):
            with torch.no_grad():
                z = timed("picture encode", lambda: torch.cat([vae.get_latents_for_unet(cv2.resize(
                    driver[i][cut[i][1]:cut[i][3], cut[i][0]:cut[i][2]], (256, 256),
                    interpolation=cv2.INTER_LANCZOS4)) for i in range(s, min(s + 8, count))]))
                cond = pe(chunks[s:s + 8].to(dev))
                pred = timed("lip model", lambda: unet.model(z.half(), torch.tensor([0], device=dev),
                                                             encoder_hidden_states=cond).sample)
                drawn.extend(timed("picture decode", lambda: vae.decode_latents(pred)))

        def paste():
            result = []
            for f, p, (x1, y1, x2, y2), face in zip(driver, pts, cut, drawn):
                face = cv2.resize(face.astype(np.uint8), (x2 - x1, y2 - y1), interpolation=cv2.INTER_LANCZOS4)
                full = get_image(f.copy(), face, [x1, y1, x2, y2], mode="jaw", fp=fp)
                if mouth_only:
                    a = mouth_mask(f.shape, p)
                    full = (full * a + f * (1 - a)).round().astype(np.uint8)
                result.append(np.ascontiguousarray(full))
            return result

        video = timed("paste back", paste)
        videos[name] = video
        timed("save video", lambda: encode(video, wav, f"{out}/{lang}_{name}.mp4"))
        out_open = np.array([openness(landmarks(f)) for f in video])
        ratios = {"mouth": [], "chin": []}
        for f, o, p in zip(driver, video, pts):
            for key, box in zip(("mouth", "chin"), regions(p)):
                ratios[key].append(sharpness(o, box) / sharpness(f, box))
        report[f"{lang}_{name}"] = dict(
            follows_new_speech=round(float(np.corrcoef(out_open, real_open)[0, 1]), 3),
            copies_old_footage=round(float(np.corrcoef(out_open, drv_open)[0, 1]), 3),
            movement_vs_real=round(float(out_open.std() / real_open.std()), 3),
            mouth_detail=round(float(np.median(ratios["mouth"])), 3),
            chin_detail=round(float(np.median(ratios["chin"])), 3))
        print(lang, name, report[f"{lang}_{name}"], flush=True)

    # side by side, same window for every column
    x, y = np.median([p[30] for p in pts], axis=0)
    eye = np.median([np.linalg.norm(p[36] - p[45]) for p in pts])
    w, h = int(eye * 2.2), int(eye * 2.7)
    x1 = int(np.clip(x - w / 2, 0, driver[0].shape[1] - w))
    y1 = int(np.clip(y - h * 0.45, 0, driver[0].shape[0] - h))
    grid = []
    for i in range(count):
        tiles = []
        for name, _, _ in VARIANTS:
            t = cv2.resize(videos[name][i][y1:y1 + h, x1:x1 + w], (480, 588), interpolation=cv2.INTER_AREA)
            cv2.rectangle(t, (0, 0), (480, 36), (0, 0, 0), -1)
            cv2.putText(t, name.upper(), (10, 27), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
            tiles.append(t)
        grid.append(np.concatenate(tiles, 1))
    encode(grid, wav, f"{out}/crops_{lang}.mp4")

report["seconds_by_stage_all_runs"] = {k: round(v, 1) for k, v in timing.items()}
print(report["seconds_by_stage_all_runs"])
json.dump(report, open(f"{out}/crops.json", "w"), indent=1)

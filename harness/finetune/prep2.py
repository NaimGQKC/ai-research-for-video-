"""Full-rate dataset with the chin-free crop, from the same video and the same held-out split.

Run from the MuseTalk folder:  python <this> VIDEO OLD_DATA.npz OUT_DIR
OLD_DATA.npz (from prep.py) only supplies MuseTalk's crop size and a rough face position.
Writes OUT_DIR/data.npz (every non-held-out frame plus the test speech) and OUT_DIR/multipliers.json.
Each frame also gets `open`: how far the real mouth is open, measured in the original picture.
"""
import json
import os
import subprocess
import sys

import cv2
import librosa
import numpy as np
import torch
from mmpose.apis import inference_topdown, init_model
from transformers import WhisperModel

sys.path.insert(0, os.getcwd())
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chinfree  # noqa: E402
from musetalk.models.vae import VAE  # noqa: E402
from musetalk.utils.audio_processor import AudioProcessor  # noqa: E402
from split import FPS, HELD_OUT, in_held_out  # noqa: E402

video, old, out = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(out, exist_ok=True)
dev = "cuda"
d = np.load(old)
old_idx, old_boxes = d["idx"], d["boxes"]
del d
W, H = 1920, 1080
speech = [HELD_OUT["en_speech"], HELD_OUT["es_speech"]]

wav = os.path.join(out, "full16k.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-ac", "1", "-ar", "16000", wav], check=True)
ap = AudioProcessor(feature_extractor_path="./models/whisper")
whisper = WhisperModel.from_pretrained("./models/whisper").to(dev).eval()
with torch.no_grad():
    feats, n = ap.get_audio_feature(wav)
    chunks = ap.get_whisper_chunk(feats, dev, torch.float32, whisper, n, fps=FPS).cpu().half().numpy()
del whisper


def is_test(i):
    return any(a <= i / FPS < b for a, b in speech)


dw = init_model("./musetalk/utils/dwpose/rtmpose-l_8xb32-270e_coco-ubody-wholebody-384x288.py",
                "./models/dwpose/dw-ll_ucoco_384.pth", device=dev)


def frames(wanted):
    pipe = subprocess.Popen(["ffmpeg", "-v", "error", "-i", video, "-vf", f"fps={FPS}", "-f", "rawvideo",
                             "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE, bufsize=10 ** 8)
    last = max(wanted)
    for i in range(last + 1):
        raw = pipe.stdout.read(W * H * 3)
        if len(raw) < W * H * 3:
            break
        if i in wanted:
            yield i, np.frombuffer(raw, np.uint8).reshape(H, W, 3)
    pipe.kill()


wanted = {i for i in range(min(len(chunks), int(old_idx.max()) + 1)) if is_test(i) or not in_held_out(i / FPS)}
marks, means = {}, {}
for i, frame in frames(wanted):
    x1, y1, x2, y2 = old_boxes[np.abs(old_idx - i).argmin()]
    res = inference_topdown(dw, frame, np.array([[x1 - 60, y1 - 60, x2 + 60, y2 + 60]]))
    marks[i] = res[0].pred_instances.keypoints[0][23:91].astype(np.float32)
    means[i] = float(frame[y1:y2, x1:x2].mean())
    if len(marks) % 1000 == 0:
        print("landmarks", len(marks), "of", len(wanted), flush=True)

# crop size: MuseTalk's typical box on this video, expressed in eye distances
where = {int(i): k for k, i in enumerate(old_idx)}
both = [i for i in marks if i in where and means[i] > 40]
mult = chinfree.fit_multipliers([marks[i] for i in both], [old_boxes[where[i]] for i in both])
json.dump(mult, open(os.path.join(out, "multipliers.json"), "w"))
print("multipliers", mult, flush=True)

keep = sorted(i for i in marks if means[i] > 40)  # drop the black fade-in
pos = {i: k for k, i in enumerate(keep)}
n = len(keep)
crops = np.zeros((n, 256, 256, 3), np.uint8)
lat, mlat = np.zeros((n, 4, 32, 32), np.float16), np.zeros((n, 4, 32, 32), np.float16)
boxes, opened = np.zeros((n, 4), np.int32), np.zeros(n, np.float32)
vae = VAE(model_path="./models/sd-vae", use_float16=False)
for i, frame in frames(set(keep)):
    k, p = pos[i], marks[i]
    x1, y1, x2, y2 = chinfree.box(p, mult, W, H)
    boxes[k] = (x1, y1, x2, y2)
    crops[k] = cv2.resize(frame[y1:y2, x1:x2], (256, 256), interpolation=cv2.INTER_LANCZOS4)
    gap = np.mean([np.linalg.norm(p[a] - p[b]) for a, b in ((61, 67), (62, 66), (63, 65))])
    opened[k] = gap / np.linalg.norm(p[36] - p[45])
    with torch.no_grad():
        z = vae.get_latents_for_unet(crops[k])[0]
    mlat[k], lat[k] = z[:4].half().cpu().numpy(), z[4:].half().cpu().numpy()
    if k % 2000 == 0:
        print("encoded", k, "of", n, flush=True)
idx = np.array(keep)
np.savez(os.path.join(out, "data.npz"), idx=idx, lat=lat, mlat=mlat, audio=chunks[idx], crops=crops,
         boxes=boxes, open=opened, is_test=np.array([is_test(i) for i in keep]))
print("saved", n, "frames;", sum(is_test(i) for i in keep), "test", flush=True)

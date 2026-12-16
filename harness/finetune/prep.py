"""Cut face crops, VAE latents and per-frame audio features from one video, the way MuseTalk inference does it.

Run from the MuseTalk folder:  python <this> VIDEO OUT_DIR
Training frames: every 3rd frame at 25 fps outside the held-out spans. Held-out speech spans: every frame.
"""
import contextlib
import io
import os
import subprocess
import sys

import cv2
import librosa
import numpy as np
import torch
from transformers import WhisperModel

sys.path.insert(0, os.getcwd())
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import musetalk.utils.preprocessing as pp  # noqa: E402  (loads the face models)
from musetalk.models.vae import VAE  # noqa: E402
from musetalk.utils.audio_processor import AudioProcessor  # noqa: E402
from split import FPS, HELD_OUT, in_held_out  # noqa: E402

video, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
EXTRA_MARGIN = 10
dev = "cuda"

# audio features, one (50, 384) block per 25 fps frame
wav = os.path.join(out, "full16k.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-ac", "1", "-ar", "16000", wav], check=True)
ap = AudioProcessor(feature_extractor_path="./models/whisper")
whisper = WhisperModel.from_pretrained("./models/whisper").to(dev).eval()
with torch.no_grad():
    feats, n = ap.get_audio_feature(wav)
    chunks = ap.get_whisper_chunk(feats, dev, torch.float32, whisper, n, fps=FPS)
chunks = chunks.cpu().half().numpy()
del whisper
torch.cuda.empty_cache()
print("audio frames", chunks.shape, flush=True)

# which frames to keep
speech = [HELD_OUT["en_speech"], HELD_OUT["es_speech"]]


def kind(i):
    t = i / FPS
    if any(a <= t < b for a, b in speech):
        return "test"
    if not in_held_out(t) and i % 3 == 0:
        return "train"
    return None


vae = VAE(model_path="./models/sd-vae", use_float16=False)
pp.read_imgs = lambda frames: frames  # let the MuseTalk function take arrays instead of file paths

probe = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                 "stream=width,height", "-of", "csv=p=0", video]).decode().strip().split(",")
W, H = int(probe[0]), int(probe[1])
pipe = subprocess.Popen(["ffmpeg", "-v", "error", "-i", video, "-vf", f"fps={FPS}", "-f", "rawvideo",
                         "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE, bufsize=10 ** 8)

idx, lat, mlat, crops, boxes, is_test = [], [], [], [], [], []
batch, batch_i = [], []


def flush():
    if not batch:
        return
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        coords, _ = pp.get_landmark_and_bbox(batch, 0)
    for i, frame, box in zip(batch_i, batch, coords):
        if box == pp.coord_placeholder:
            continue
        x1, y1, x2, y2 = [int(v) for v in box]
        y2 = min(y2 + EXTRA_MARGIN, frame.shape[0])
        crop = cv2.resize(frame[y1:y2, x1:x2], (256, 256), interpolation=cv2.INTER_LANCZOS4)
        with torch.no_grad():
            z = vae.get_latents_for_unet(crop)[0]
        mlat.append(z[:4].half().cpu().numpy())
        lat.append(z[4:].half().cpu().numpy())
        crops.append(crop)
        boxes.append((x1, y1, x2, y2))
        idx.append(i)
        is_test.append(kind(i) == "test")
    batch.clear()
    batch_i.clear()


i = 0
while i < len(chunks):
    raw = pipe.stdout.read(W * H * 3)
    if len(raw) < W * H * 3:
        break
    if kind(i):
        batch.append(np.frombuffer(raw, np.uint8).reshape(H, W, 3).copy())
        batch_i.append(i)
        if len(batch) == 32:
            flush()
            if len(idx) % 320 == 0:
                print("kept", len(idx), "at second", i // FPS, flush=True)
    i += 1
flush()
pipe.kill()

idx = np.array(idx)
np.savez(os.path.join(out, "data.npz"), idx=idx, lat=np.stack(lat), mlat=np.stack(mlat),
         audio=chunks[idx], crops=np.stack(crops), boxes=np.array(boxes), is_test=np.array(is_test))
print("saved", len(idx), "frames;", int(np.sum(is_test)), "test", flush=True)

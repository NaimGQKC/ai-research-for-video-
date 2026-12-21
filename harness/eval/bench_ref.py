"""(bench_ref.py = bench.py + --ref self|closed|open: which frame supplies the REFERENCE half of the model input; P12.)
Batch MuseTalk 1.5 generator: one model load, one face video, many audio files, optional mouth damping.

Run from the MuseTalk folder (Windows python, C:/ paths):
  python bench.py FACE.mp4 OUT_DIR ITEMS.tsv [--alpha 1.0] [--max_seconds 5.6] [--tag NAME] [--weights models/musetalkV15/unet.pth]
ITEMS.tsv: header 'id<TAB>wav' (wav = 16 kHz mono wav path). Footage is used once from the start, never looped:
an item whose audio is longer than the footage is skipped and listed in OUT_DIR/skipped.txt.
Mouth damping: out = silent_out + alpha * (out - silent_out), done on the UNet output latent
(silent_out = same frame with silent audio). alpha = 1.0 is plain MuseTalk.
Writes OUT_DIR/{tag}_{id}.mp4 (audio muxed in) and OUT_DIR/{tag}_details.csv (mouth_detail, chin_detail per item:
sharpness of the drawn mouth / chin against the source frames, median over frames; 1.0 = as sharp as the source).
"""
import argparse
import contextlib
import csv
import io
import os
import subprocess
import sys
import wave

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

ap_ = argparse.ArgumentParser()
ap_.add_argument("face")
ap_.add_argument("out")
ap_.add_argument("items")
ap_.add_argument("--alpha", type=float, default=1.0)
ap_.add_argument("--max_seconds", type=float, default=0.0, help="0 = no limit besides the footage length")
ap_.add_argument("--tag", default="mt")
ap_.add_argument("--ref", default="self", choices=["self", "closed", "open"])
ap_.add_argument("--weights", default="models/musetalkV15/unet.pth")
args = ap_.parse_args()
os.makedirs(args.out, exist_ok=True)
FFMPEG = os.path.join(os.path.dirname(sys.executable), "Library", "bin", "ffmpeg.exe")
dev = "cuda"


def read_frames(path):
    cap, result = cv2.VideoCapture(path), []
    while True:
        ok, f = cap.read()
        if not ok:
            return result
        result.append(f)


def landmarks(f):
    rough = inference_topdown(pp.model, f)[0].pred_instances.keypoints[0][23:91]
    (x1, y1), (x2, y2) = rough.min(0), rough.max(0)
    pad = 0.15 * (x2 - x1)
    box = np.array([[x1 - pad, y1 - pad, x2 + pad, y2 + pad]])
    return inference_topdown(pp.model, f, box)[0].pred_instances.keypoints[0][23:91].astype(np.float32)


def detail(before, after, pts):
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


def wav_seconds(path):
    with wave.open(path) as w:
        return w.getnframes() / w.getframerate()


driver = read_frames(args.face)
pts = [landmarks(f) for f in driver]
pp.read_imgs = lambda items: items
with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    boxes, _ = pp.get_landmark_and_bbox(driver, 0)
cut = [(int(x1), int(y1), int(x2), min(int(y2) + 10, f.shape[0])) for f, (x1, y1, x2, y2) in zip(driver, boxes)]
foot_seconds = len(driver) / 25

fp = FaceParsing(left_cheek_width=90, right_cheek_width=90)
audio_proc = AudioProcessor(feature_extractor_path="./models/whisper")
whisper = WhisperModel.from_pretrained("./models/whisper").to(dev, torch.float16).eval()
vae, unet, pe = load_all_model(unet_model_path=args.weights, unet_config="models/musetalkV15/musetalk.json", device=dev)
pe = pe.half().to(dev)
vae.vae = vae.vae.half().to(dev)
vae._use_float16 = True
unet.model = unet.model.half().to(dev)

# latents of the footage frames (the model input), computed once
with torch.no_grad():
    latents = [vae.get_latents_for_unet(cv2.resize(driver[i][cut[i][1]:cut[i][3], cut[i][0]:cut[i][2]], (256, 256),
                                                  interpolation=cv2.INTER_LANCZOS4)) for i in range(len(driver))]


if args.ref != "self":
    inner = np.array([np.linalg.norm(p[62] - p[66]) / max(np.linalg.norm(p[48] - p[54]), 1e-6) for p in pts])
    k = int(np.argmin(inner) if args.ref == "closed" else np.argmax(inner))
    print("reference frame", k, "gap", round(float(inner[k]), 3), "median gap", round(float(np.median(inner)), 3), flush=True)
    latents = [torch.cat([latents[i][:, :4], latents[k][:, 4:]], dim=1) for i in range(len(latents))]


def chunks_for(wav):
    with torch.no_grad():
        feats, n = audio_proc.get_audio_feature(wav)
        return audio_proc.get_whisper_chunk(feats, dev, torch.float16, whisper, n, fps=25).cpu()


silent = None
if args.alpha != 1.0:
    silent_path = os.path.join(args.out, "_silence.wav")
    with wave.open(silent_path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(16000)
        w.writeframes(b"\x00\x00" * int(16000 * (foot_seconds + 0.5)))
    silent = chunks_for(silent_path)

rows = list(csv.DictReader(open(args.items, encoding="utf-8"), delimiter="\t"))
skipped, report = [], []
for r in rows:
    secs = wav_seconds(r["wav"])
    if secs * 25 > len(driver) - 1 or (args.max_seconds and secs > args.max_seconds):
        skipped.append(f"{r['id']}\t{secs:.2f}s vs footage {foot_seconds:.2f}s")
        continue
    if os.path.exists(os.path.join(args.out, f"{args.tag}_{r['id']}.mp4")):   # resume after an interruption
        print(args.tag, r["id"], "already done, skipped", flush=True)
        continue
    chunks = chunks_for(r["wav"])
    count = min(len(driver), len(chunks))
    video = []
    for s in range(0, count, 8):
        ids = list(range(s, min(s + 8, count)))
        with torch.no_grad():
            z = torch.cat([latents[i] for i in ids]).half()
            pred = unet.model(z, torch.tensor([0], device=dev), encoder_hidden_states=pe(chunks[s:s + 8].to(dev))).sample
            if silent is not None:
                quiet = unet.model(z, torch.tensor([0], device=dev),
                                   encoder_hidden_states=pe(silent[s:s + len(ids)].to(dev))).sample
                pred = quiet + args.alpha * (pred - quiet)
            drawn = vae.decode_latents(pred)
        for i, face in zip(ids, drawn):
            x1, y1, x2, y2 = cut[i]
            face = cv2.resize(face.astype(np.uint8), (x2 - x1, y2 - y1))
            video.append(np.ascontiguousarray(get_image(driver[i].copy(), face, [x1, y1, x2, y2], mode="jaw", fp=fp)))
    encode(video, r["wav"], os.path.join(args.out, f"{args.tag}_{r['id']}.mp4"))
    d = np.array([detail(a, b, p) for a, b, p in zip(driver, video, pts)])
    report.append((r["id"], len(video), round(float(np.median(d[:, 0])), 3), round(float(np.median(d[:, 1])), 3)))
    print(args.tag, r["id"], report[-1], flush=True)

with open(os.path.join(args.out, f"{args.tag}_details.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["id", "frames", "mouth_detail", "chin_detail"])
    w.writerows(report)
open(os.path.join(args.out, f"{args.tag}_skipped.txt"), "w").write("\n".join(skipped))
print("done", len(report), "skipped", len(skipped), flush=True)

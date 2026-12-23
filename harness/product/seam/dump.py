"""P27 lab, step 1: save the model's raw mouth crops and landmarks, so that paste variants can be tried later without the GPU.
Run from the MuseTalk folder, musetalk env, Windows paths.
    python dump.py JOBS.tsv(id,video,items) OUTDIR
items = the P14/P23 sentence list that holds this id (columns id, wav, optional start). Writes OUTDIR/<id>.npz and <id>.wav."""
import os, sys, csv, hashlib, subprocess
import cv2, numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from transformers import WhisperModel
from musetalk.utils.audio_processor import AudioProcessor
from musetalk.utils.utils import get_video_fps, datagen, load_all_model
from mmpose.apis import inference_topdown
from mmpose.structures import merge_data_samples
import musetalk.utils.preprocessing as pre
from paste_core import jaw_disp, smooth_seq

SEC = float(os.environ.get("DUMP_SECONDS", "3.0"))   # longer clips: set DUMP_SECONDS
jobs = list(csv.DictReader(open(sys.argv[1], encoding="utf-8"), delimiter="\t")); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
WORK = "C:/Users/anaim/ai-video-work/product_work/w_batch"; FF = os.path.join(os.path.dirname(sys.executable), "Library", "bin", "ffmpeg.exe")
dev = torch.device("cuda:0"); ts = torch.tensor([0], device=dev)
vae, unet, pe = load_all_model("./models/musetalkV15/unet.pth", "sd-vae", "./models/musetalkV15/musetalk.json", dev)
pe = pe.half().to(dev); vae.vae = vae.vae.half().to(dev); unet.model = unet.model.half().to(dev); wdt = unet.model.dtype
apr = AudioProcessor(feature_extractor_path="./models/whisper")
whisper = WhisperModel.from_pretrained("./models/whisper").to(device=dev, dtype=wdt).eval()

def gen_lm(res, box):
    x1, y1, x2, y2 = box; bw, bh = x2 - x1, y2 - y1
    return merge_data_samples(inference_topdown(pre.model, cv2.resize(res.astype(np.uint8), (256, 256)))).pred_instances.keypoints[0][23:91] * np.array([bw / 256.0, bh / 256.0]) + np.array([x1, y1])

loaded = {}
for j in jobs:
    npz = os.path.join(out, f"{j['id']}.npz")
    if os.path.exists(npz): continue
    video = j["video"]
    if video not in loaded:
        cap = cv2.VideoCapture(video); frames = []
        while True:
            ok, fr = cap.read()
            if not ok: break
            frames.append(fr)
        cap.release(); st = os.stat(video)
        key = hashlib.md5(f"{os.path.abspath(video)}|{st.st_size}|{int(st.st_mtime)}".encode()).hexdigest()[:12]
        C = torch.load(os.path.join(WORK, f"cache_{key}.pt"), weights_only=False)   # written by tight_batch; must exist
        loaded[video] = (frames, C["coords"], C["real_lm"], C["lat"], get_video_fps(video))
    frames, coords, real_lm, lat, fps = loaded[video]; H = frames[0].shape[0]
    r = {x["id"]: x for x in csv.DictReader(open(j["items"], encoding="utf-8"), delimiter="\t")}[j["id"]]
    wav = os.path.join(out, f"{j['id']}.wav")
    subprocess.run([FF, "-y", "-v", "error", "-i", r["wav"], "-t", str(SEC), "-ar", "16000", "-ac", "1", wav], check=True)
    feat, ln = apr.get_audio_feature(wav)
    chunks = apr.get_whisper_chunk(feat, dev, wdt, whisper, ln, fps=fps, audio_padding_length_left=2, audio_padding_length_right=2)
    S = int(r.get("start") or 0); n = min(len(chunks), len(frames) - S, int(SEC * fps)); res = []
    with torch.no_grad():
        for wb, lb in datagen(whisper_chunks=chunks[:n], vae_encode_latents=lat[S:S + n], batch_size=8, delay_frame=0, device=dev):
            res += list(vae.decode_latents(unet.model(lb.to(dtype=wdt), ts, encoder_hidden_states=pe(wb)).sample))
    N = len(res); boxes = [(coords[S + i][0], coords[S + i][1], coords[S + i][2], min(coords[S + i][3] + 10, H)) for i in range(N)]
    glm = [gen_lm(res[i], boxes[i]) for i in range(N)]
    r68 = [gen_lm(cv2.resize(frames[S + i][boxes[i][1]:boxes[i][3], boxes[i][0]:boxes[i][2]], (256, 256), interpolation=cv2.INTER_LANCZOS4), boxes[i]) for i in range(N)]
    cal = [real_lm[S + i].astype(np.float64) + (glm[i] - r68[i]) for i in range(N)]
    base = smooth_seq([jaw_disp(real_lm[S + i], cal[i], (boxes[i][2] - boxes[i][0]) / 256.0) for i in range(N)]); base[:, :, 0] = 0.0
    np.savez_compressed(npz, res=np.stack(res).astype(np.uint8), boxes=np.array(boxes), glm=np.stack(glm), real_lm=np.stack([real_lm[S + i] for i in range(N)]),
                        base=base, start=S, fps=fps, video=video)
    print(j["id"], N, "frames saved", flush=True)
print("DUMP DONE")

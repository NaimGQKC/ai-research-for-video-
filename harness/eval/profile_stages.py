"""Time each stage of the paste+warp pipeline for one 3 s clip (run from the MuseTalk folder, musetalk env). Writes results/round3/profile_stages.json."""
import os, sys, time, json, ast, hashlib, subprocess
import cv2, numpy as np, torch
from transformers import WhisperModel
from mmpose.apis import inference_topdown
from mmpose.structures import merge_data_samples
from musetalk.utils.audio_processor import AudioProcessor
from musetalk.utils.utils import datagen, load_all_model
import musetalk.utils.preprocessing as pre
REPO = "C:/Users/anaim/ai-research-for-video-/"; VID = "C:/Users/anaim/ai-video-work/ft/clips/en_driver.mp4"; WAV = "C:/Users/anaim/ai-video-work/p17/audio/en_driver_0.wav"
dev = torch.device("cuda"); T = {}
def lap(name, t0): torch.cuda.synchronize(); T[name] = T.get(name, 0.0) + time.perf_counter() - t0
src = open(REPO + "harness/product/tight_batch_v2.py", encoding="utf-8").read()
for n in ast.parse(src).body:
    if isinstance(n, ast.FunctionDef) and n.name in ("jaw_disp", "smooth_seq", "jaw_warp", "region_pts", "hull", "gen_lm", "tight"): exec(compile(ast.Module([n], []), "tb", "exec"))
t = time.perf_counter()
vae, unet, pe = load_all_model("./models/musetalkV15/unet.pth", "sd-vae", "./models/musetalkV15/musetalk.json", dev)
pe = pe.half().to(dev); vae.vae = vae.vae.half().to(dev); unet.model = unet.model.half().to(dev); ts = torch.tensor([0], device=dev)
apr = AudioProcessor(feature_extractor_path="./models/whisper"); wdt = unet.model.dtype
whisper = WhisperModel.from_pretrained("./models/whisper").to(device=dev, dtype=wdt).eval(); lap("load_models_once", t)
st = os.stat(VID); key = hashlib.md5(f"{os.path.abspath(VID)}|{st.st_size}|{int(st.st_mtime)}".encode()).hexdigest()[:12]
C = torch.load(f"C:/Users/anaim/ai-video-work/product_work/w_batch/cache_{key}.pt", weights_only=False); coords, real_lm, lat = C["coords"], C["real_lm"], C["lat"]
t = time.perf_counter(); cap = cv2.VideoCapture(VID); frames = [cap.read()[1] for _ in range(75)]; lap("read_75_frames", t)
H, W = frames[0].shape[:2]; N = 75
for warm in (0, 1):   # first pass warms up CUDA; only the second is reported
    if warm: T = {k: v for k, v in T.items() if k in ("load_models_once", "read_75_frames")}
    with torch.no_grad():
        t = time.perf_counter(); feat, ln = apr.get_audio_feature(WAV); chunks = apr.get_whisper_chunk(feat, dev, wdt, whisper, ln, fps=25, audio_padding_length_left=2, audio_padding_length_right=2); lap("audio_whisper", t)
        res_list = []
        for wb, lb in datagen(whisper_chunks=chunks[:N], vae_encode_latents=lat[:N], batch_size=8, delay_frame=0, device=dev):
            t = time.perf_counter(); pr = unet.model(lb.to(dtype=unet.model.dtype), ts, encoder_hidden_states=pe(wb)).sample; lap("unet", t)
            t = time.perf_counter(); res_list += list(vae.decode_latents(pr)); lap("vae_decode", t)
    N = len(res_list)   # Whisper can give one chunk fewer than 3 s * 25 fps
    boxes = [(coords[i][0], coords[i][1], coords[i][2], min(coords[i][3] + 10, H)) for i in range(N)]
    t = time.perf_counter(); g = [gen_lm(res_list[i], boxes[i]) for i in range(N)]; lap("landmarks_generated_face", t)
    t = time.perf_counter(); r68 = [gen_lm(cv2.resize(frames[i][boxes[i][1]:boxes[i][3], boxes[i][0]:boxes[i][2]], (256, 256), interpolation=cv2.INTER_LANCZOS4), boxes[i]) for i in range(N)]; lap("landmarks_real_face_cacheable", t)
    t = time.perf_counter(); D = smooth_seq([jaw_disp(real_lm[i], real_lm[i] + (g[i] - r68[i]), (boxes[i][2] - boxes[i][0]) / 256.0) for i in range(N)]); D[:, :, 0] = 0; lap("warp_offsets", t)
    t = time.perf_counter(); warped = [jaw_warp(frames[i], real_lm[i], D[i], (boxes[i][2] - boxes[i][0]) / 256.0, True) for i in range(N)]; lap("jaw_warp_pixels", t)
    t = time.perf_counter(); out = [tight(warped[i], res_list[i], boxes[i], real_lm[i], 7, None, g[i]) for i in range(N)]; lap("mouth_paste", t)
    t = time.perf_counter(); p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "25", "-i", "-", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "C:/Users/anaim/ai-video-work/product_work/profile_out.mp4"], stdin=subprocess.PIPE)
    for f in out: p.stdin.write(np.ascontiguousarray(f).tobytes())
    p.stdin.close(); p.wait(); lap("encode_1080p", t)
per = {k: {"seconds_for_3s_clip": round(v, 2), "ms_per_frame": round(1000 * v / N, 1)} for k, v in T.items()}
per["_gpu_peak_GB"] = round(torch.cuda.max_memory_allocated() / 2**30, 2); per["_clock_temp"] = subprocess.run(["nvidia-smi", "--query-gpu=clocks.sm,temperature.gpu", "--format=csv,noheader"], capture_output=True, text=True).stdout.strip()
json.dump(per, open(REPO + "results/round3/profile_stages.json", "w"), indent=1); print(json.dumps(per, indent=1))

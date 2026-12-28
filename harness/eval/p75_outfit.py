"""P75 (doc 80): other clothes, not only another colour, in the person's own clip.   fit/env python.
p75_outfit.py words NAME...            the outfit sentences become numbers once (processor)
p75_outfit.py draw NAME START FRAMES [STEPS]      Wan 2.1 VACE 1.3B (Apache 2.0) repaints only the clothes; face, hair, neck and background come from the real footage.  Out: fit/out/NAME_START.mp4 + .jpg
Meant to run once per person and outfit; every later video uses the finished footage.  Only for a person's own clip, everyday clothes."""
import os, subprocess, sys, time
sys.path.insert(0, "C:/Users/anaim/ai-research-for-video-/harness/product"); import cv2, numpy as np, torch
W = "C:/Users/anaim/ai-video-work/"; M = W + "fit/vace"; O = W + "fit/out/"; os.makedirs(O, exist_ok=True); w, h = 480, 848
END = " He films himself with a phone outdoors on a sunny day, blue sky, realistic cloth folds, natural light, sharp photo quality."
SAY = dict(blazer="A young man wearing a tailored navy blue suit blazer over a crisp white dress shirt with an open collar." + END, hoodie="A young man wearing a plain cream cotton hoodie with drawstrings." + END, coat="A young man wearing a camel wool overcoat over a black turtleneck sweater." + END, NEG="blurry, distorted, extra collar, text, logo, cartoon, painting, low quality, flicker, deformed")
cmd, name = sys.argv[1:3]
if cmd == "words":
    from transformers import AutoTokenizer, UMT5EncoderModel; t = time.time(); T = AutoTokenizer.from_pretrained(M + "/tokenizer"); E = UMT5EncoderModel.from_pretrained(M + "/text_encoder", torch_dtype=torch.bfloat16, low_cpu_mem_usage=True).eval(); torch.set_num_threads(8)
    def up(m, a): m.float()   # stored in 16 bits, calculated one layer at a time in 32: 16 bits are very slow on this processor
    def down(m, a, o): m.bfloat16()
    E.encoder.embed_tokens.register_forward_hook(lambda m, a, o: o.float())
    for b in [*E.encoder.block, E.encoder.final_layer_norm]: b.register_forward_pre_hook(up); b.register_forward_hook(down)
    for n in ["NEG", *sys.argv[2:]]:
        q = T([SAY[n]], return_tensors="pt"); k = q.input_ids.shape[1]   # without the empty words up to 512; they are masked out anyway
        with torch.no_grad(): e = E(q.input_ids, q.attention_mask).last_hidden_state.float(); assert torch.isfinite(e).all(); e = torch.cat([e, torch.zeros(1, 512 - k, e.shape[2])], 1)
        torch.save(e.half(), f"{O}{n}.pt"); print(n, k, "word parts", f"{time.time() - t:.0f} s", flush=True)
    sys.exit()
a, N = int(sys.argv[3]), int(sys.argv[4]); steps = int(sys.argv[5]) if len(sys.argv) > 5 else 20; assert N % 4 == 1
sdpa = torch.nn.functional.scaled_dot_product_attention
def plain(*x, enable_gqa=False, **k): assert not enable_gqa; return sdpa(*x, **k)   # torch 2.4 does not know this switch; it is always off here
torch.nn.functional.scaled_dot_product_attention = plain
from diffusers import AutoencoderKLWan, UniPCMultistepScheduler, WanVACEPipeline, WanVACETransformer3DModel; from PIL import Image; import look as K
c = cv2.VideoCapture(str(np.load(W + "seam/dump/me45f.npz")["video"])); c.set(1, a); F = [c.read()[1] for _ in range(N)]; seg = K.Clothes(); C = [seg(f) for f in F]; C = [np.average([C[max(0, i - 1)], C[i], C[min(N - 1, i + 1)]], axis=0, weights=[1, 2, 1]).astype(np.float32) for i in range(N)]
m = [cv2.dilate((cv2.resize(x, (w, h)) > .35).astype(np.uint8), np.ones((9, 9))) for x in C]; f = [cv2.resize(x, (w, h), interpolation=cv2.INTER_AREA)[:, :, ::-1] for x in F]
vid = [Image.fromarray(np.where(b[..., None] > 0, 128, x).astype(np.uint8)) for x, b in zip(f, m)]; msk = [Image.fromarray(b * 255) for b in m]; t = time.time()
V = AutoencoderKLWan.from_pretrained(M, subfolder="vae", torch_dtype=torch.float32); T = WanVACETransformer3DModel.from_pretrained(M, subfolder="transformer", torch_dtype=torch.float16)
P = WanVACEPipeline(tokenizer=None, text_encoder=None, transformer=T, vae=V, scheduler=UniPCMultistepScheduler.from_pretrained(M, subfolder="scheduler", flow_shift=3.0)); V.enable_tiling(); P.enable_model_cpu_offload(); torch.cuda.reset_peak_memory_stats(); print(f"loaded {time.time() - t:.0f} s", flush=True); t = time.time()
P.encode_prompt = lambda *_, device=None, **k: tuple(torch.load(f"{O}{n}.pt", weights_only=True).to(device) for n in (name, "NEG"))   # sentences made beforehand; this library version refuses them as an argument
r = P(video=vid, mask=msk, prompt="ready", height=h, width=w, num_frames=N, num_inference_steps=steps, guidance_scale=5.0, generator=torch.Generator("cpu").manual_seed(1), output_type="np").frames[0]
print(f"{N} frames, {steps} steps: {time.time() - t:.0f} s, most graphics memory {torch.cuda.max_memory_allocated() / 2 ** 30:.1f} GB", flush=True); H, B = F[0].shape[:2]; out = []
for x, q, b in zip(F, r, m): z = cv2.resize((np.clip(q, 0, 1) * 255).astype(np.uint8)[:, :, ::-1], (B, H), interpolation=cv2.INTER_LANCZOS4); k = cv2.GaussianBlur(cv2.resize(b.astype(np.float32), (B, H)), (0, 0), 3)[..., None]; out.append((x * (1 - k) + z * k).astype(np.uint8))
p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{B}x{H}", "-r", "25", "-i", "-", "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", f"{O}{name}_{a}.mp4"], stdin=subprocess.PIPE); [p.stdin.write(x.tobytes()) for x in out]; p.stdin.close(); p.wait()
cv2.imwrite(f"{O}{name}_{a}.jpg", np.hstack([cv2.resize(x, (360, 640)) for x in (F[0], out[0], out[N // 3], out[2 * N // 3], out[-1])]), [1, 92]); print("written")

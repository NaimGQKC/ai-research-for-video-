"""P85 (doc 87, part D): can the last step, turning 456 small drawings into pictures, be made cheaper without a visible change?  latentsync16 python.   p85_decoder.py [frames]
Every way decodes the same real drawings (encoded faces of a finished clip).  Printed: seconds a picture on a card that starts at the same temperature, memory, and the difference to today's way in the pasted area, in steps of 255."""
import subprocess, sys, time, numpy as np, torch; sys.path[:0] = ["C:/Users/anaim/ai-research-for-video-/harness/product"]
from diffusers import AutoencoderKL
W = "C:/Users/anaim/ai-video-work/"; n = int(sys.argv[1]) if sys.argv[1:] else 32
A = AutoencoderKL.from_pretrained(W + "small/vae16", torch_dtype=torch.float16).to("cuda").eval(); F = np.load(W + "runs/soc_v18es_all/raw.npz", mmap_mode="r")["faces"]; print("faces", F.shape, F.dtype, A.config.force_upcast, type(A.decoder.mid_block.attentions[0].processor).__name__)
import cv2; X = np.stack([cv2.resize(np.asarray(F[i]), (512, 512), interpolation=cv2.INTER_AREA) for i in np.linspace(0, len(F) - 1, n).astype(int)]); x = torch.from_numpy(X).permute(0, 3, 1, 2).half().cuda(); x = x / 127.5 - 1 if x.max() > 2 else x
temp = lambda: int(subprocess.run(["nvidia-smi", "--query-gpu=temperature.gpu", "--format=csv,noheader"], capture_output=True, text=True).stdout)
def cool():
    t = time.time()
    while temp() > 66 and time.time() - t < 40: time.sleep(1)
@torch.no_grad()
def run(name, f, box=None):
    f(z[:4]); cool(); torch.cuda.reset_peak_memory_stats(); torch.cuda.synchronize(); t = time.perf_counter(); y = f(z); torch.cuda.synchronize(); t = (time.perf_counter() - t) / n; m = torch.cuda.max_memory_allocated() / 2**20
    r = REF[:, :, 200:480, 60:452] if REF is not None else None; d = "" if r is None else (lambda e: f"mean {e.mean():.2f}, worst picture {e.mean((1, 2, 3)).max():.2f}, shift of colour {[round(float(q), 2) for q in ((y[:, :, 200:480, 60:452].float() - r.float()) * 127.5).mean((0, 2, 3))]}")((y[:, :, 200:480, 60:452].float() - r.float()).abs() * 127.5); print(f"{name:34} {t * 1000:6.0f} ms a picture  {m:6.0f} MiB  {d}", flush=True); return y.cpu()
with torch.no_grad(): z = torch.cat([A.encode(q[None]).latent_dist.mode() for q in x])
D = A.decode; REF = None; one = lambda b: lambda z: torch.cat([D(z[i:i + b]).sample.half().cpu() for i in range(0, len(z), b)])
REF = run("today: one at a time", one(1)); run("two at a time", one(2)); run("four at a time", one(4))
def cut(r0, c0, c1, b=1):   # only the rows and columns that are pasted, plus a margin
    def f(z):
        o = torch.zeros(len(z), 3, 512, 512, dtype=torch.float16)
        for i in range(0, len(z), b): o[i:i + b, :, r0 * 8:, c0 * 8:c1 * 8] = D(z[i:i + b, :, r0:, c0:c1]).sample.half().cpu()
        return o
    return f
run("rows 16-64", cut(16, 0, 64)); run("rows 16-64, columns 4-60", cut(16, 4, 60)); A.to(memory_format=torch.channels_last); run("channels last", one(1)); run("channels last, two at a time", one(2))

"""E8: how long does ONE denoising call of the LatentSync UNet take on the CPU alone (proxy for a laptop with no GPU)?
Run from the LatentSync (or LatentSync16) repo dir, env latentsync, with CUDA hidden:  python bench_cpu_unet.py 256|512
One call = 16 frames, batch 1 (the unit used by sequential guidance). A clip of N frames needs ceil(N/16) chunks x steps x 2 (guided) calls.
Writes results/cpu_unet_bench.csv (appends)."""
import sys, time, csv, os
sys.path.insert(0, os.getcwd())   # script lives outside the repo; the repo dir is the cwd
import torch
from omegaconf import OmegaConf
from latentsync.models.unet import UNet3DConditionModel

res = int(sys.argv[1]) if len(sys.argv) > 1 else 256
cfg = OmegaConf.load("configs/unet/stage2.yaml" if res == 256 else "configs/unet/stage2_512.yaml")
unet, _ = UNet3DConditionModel.from_pretrained(OmegaConf.to_container(cfg.model), "checkpoints/latentsync_unet.pt", device="cpu")
unet = unet.float().eval()
lat = res // 8
x = torch.randn(1, 13, 16, lat, lat); a = torch.randn(16, 50, cfg.model.cross_attention_dim); t = torch.tensor(500)
rows = []


def bench(label, net, threads, reps=2):
    torch.set_num_threads(threads)
    with torch.no_grad():
        net(x, t, encoder_hidden_states=a)                 # warm-up (first call allocates and plans)
        ts = []
        for _ in range(reps):
            t0 = time.perf_counter(); net(x, t, encoder_hidden_states=a); ts.append(time.perf_counter() - t0)
    s = min(ts); rows.append([res, label, threads, round(s, 2)]); print(f"RESULT res={res} {label} threads={threads}: {s:.2f}s per call", flush=True)


for th in (4, 8, 16):
    bench("fp32", unet, th)
q = torch.ao.quantization.quantize_dynamic(unet, {torch.nn.Linear}, dtype=torch.qint8)   # int8 weights for the Linear layers only
bench("int8-linear", q, 8)
os.makedirs("C:/Users/anaim/ai-research-for-video-/results", exist_ok=True)
with open("C:/Users/anaim/ai-research-for-video-/results/cpu_unet_bench.csv", "a", newline="") as f:
    w = csv.writer(f)
    if f.tell() == 0: w.writerow(["resolution", "variant", "threads", "seconds_per_unet_call"])
    w.writerows(rows)

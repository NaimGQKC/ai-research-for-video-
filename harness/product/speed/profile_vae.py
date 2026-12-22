"""Where the VAE decoder spends its time, and what free switches give (same output). Run from the MuseTalk folder."""
import torch, time, sys, os
sys.path.insert(0, os.getcwd())
from musetalk.utils.utils import load_all_model
dev = torch.device("cuda:0")
vae, unet, pe = load_all_model("./models/musetalkV15/unet.pth", "sd-vae", "./models/musetalkV15/musetalk.json", dev)
del unet; v = vae.vae.half().to(dev).eval(); d = v.decoder; torch.cuda.empty_cache()
z = torch.randn(8, 4, 32, 32, device=dev, dtype=torch.float16)
def run(f, n=6):
    with torch.no_grad():
        for _ in range(2): f()
        torch.cuda.synchronize(); t = time.perf_counter()
        for _ in range(n): f()
        torch.cuda.synchronize(); return (time.perf_counter() - t) / n * 1000 / 8
print("attention", type(d.mid_block.attentions[0].processor).__name__)
print("plain ms/frame", round(run(lambda: v.decode(z).sample), 2))
T = {}
def hook(name):
    def pre(m, i): torch.cuda.synchronize(); m._t = time.perf_counter()
    def post(m, i, o): torch.cuda.synchronize(); T[name] = T.get(name, 0) + time.perf_counter() - m._t
    return pre, post
H = []
for name, m in [("mid", d.mid_block)] + [(f"up{i}", b) for i, b in enumerate(d.up_blocks)] + [("conv_out", d.conv_out)]:
    a, b = hook(name); H += [m.register_forward_pre_hook(a), m.register_forward_hook(b)]
run(lambda: v.decode(z).sample); print("by block ms/frame", {k: round(x / 8 / 8 * 1000, 2) for k, x in T.items()})
for h in H: h.remove()
ref = v.decode(z).sample.detach()
torch.backends.cudnn.benchmark = True; print("cudnn.benchmark", round(run(lambda: v.decode(z).sample), 2))
v.to(memory_format=torch.channels_last); zc = z.contiguous(memory_format=torch.channels_last)
print("channels_last+benchmark", round(run(lambda: v.decode(zc).sample), 2), "max diff", float((v.decode(zc).sample - ref).abs().max()))
torch.backends.cudnn.benchmark = False; print("channels_last", round(run(lambda: v.decode(zc).sample), 2))
print("torch", torch.__version__, torch.version.cuda)

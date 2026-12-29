"""How long does one call of the drawing network take on the processor: PyTorch against OpenVINO?  Full size (16 frames, 64x64), same numbers in.
python bench_ov.py   with the python of ai-video-work/speed_env (openvino is only there).  One call is half of a pass (with and without sound are two calls)."""
import os, sys, time, psutil
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W = "C:/Users/anaim/ai-video-work/"; sys.path[:0] = [R + "/product", W + "LatentSync16"]
import torch, cpu_mode; cpu_mode.install()
if not os.environ.get("CHUNK"): cpu_mode.few_at_a_time = lambda: None   # CHUNK=1: keep the app's feed-forward-in-pieces in the converted model
OV = W + "speed_env/" + os.environ.get("OVDIR", "unet_ov")
from omegaconf import OmegaConf
from latentsync.models.unet import UNet3DConditionModel
import openvino as ov
torch.set_num_threads(8); torch.manual_seed(1); P = psutil.Process(); gb = lambda: P.memory_info().peak_wset / 1e9
net = cpu_mode.unet(UNet3DConditionModel, OmegaConf.to_container(OmegaConf.load(W + "LatentSync16/configs/unet/stage2_512.yaml").model), W + "small/unet_q8.pt")
for m in net.modules():   # unpack every layer once and for all: the converter needs ordinary weights (more memory; speed test only)
    if "_q" in m._buffers: cpu_mode._unpack(m, None); m._forward_pre_hooks.clear(); m._forward_hooks.clear(); del m._q, m._s


class One(torch.nn.Module):
    def __init__(s, n): super().__init__(); s.n = n
    def forward(s, x, t, a): return s.n(x, t, encoder_hidden_states=a).sample


one = One(net).eval(); x, t, a = torch.randn(1, 13, 16, 64, 64), torch.tensor(500), torch.randn(16, 50, 384)
with torch.inference_mode():
    s = time.time(); ref = one(x, t, a); print(f"RESULT PyTorch, weights unpacked beforehand: {time.time() - s:.0f} s", flush=True)
    s = time.time(); m = ov.convert_model(one, example_input=(x, t, a)); print(f"converted in {time.time() - s:.0f} s, peak {gb():.1f} GB", flush=True)
core = ov.Core(); os.makedirs(OV, exist_ok=True); ov.save_model(m, OV + "/unet.xml", compress_to_fp16=True)
if os.environ.get("CHUNK"): print("RESULT saved with feed-forward in pieces", flush=True); sys.exit()
del one, net, m
s = time.time(); c = core.compile_model(OV + "/unet.xml", "CPU", {"PERFORMANCE_HINT": "LATENCY"}); print(f"ready to run in {time.time() - s:.0f} s", flush=True)
for k in (1, 2):
    s = time.time(); out = c([x.numpy(), t.numpy(), a.numpy()])[c.output(0)]; d = abs(torch.from_numpy(out) - ref)
    print(f"RESULT OpenVINO on the processor, try {k}: {time.time() - s:.0f} s   mean difference {d.mean():.4f} (numbers of size {ref.abs().mean():.2f})   peak memory {gb():.1f} GB", flush=True)

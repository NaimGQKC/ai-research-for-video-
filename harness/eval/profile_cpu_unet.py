"""Where does one call of the drawing network go on the processor?  The app's own code path (harness/product/cpu_mode.py), full size.
python profile_cpu_unet.py   (latentsync16 python, run from ai-video-work/LatentSync16)."""
import os, sys, time
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W = "C:/Users/anaim/ai-video-work/"; sys.path[:0] = [R + "/product", W + "LatentSync16"]
import torch, cpu_mode; cpu_mode.install()
T = {"unpack": 0.0}; plain = cpu_mode._unpack
def timed(m, i): s = time.perf_counter(); plain(m, i); T["unpack"] += time.perf_counter() - s
cpu_mode._unpack = timed
from omegaconf import OmegaConf
from latentsync.models.unet import UNet3DConditionModel
torch.set_num_threads(8); torch.manual_seed(1)
net = cpu_mode.unet(UNet3DConditionModel, OmegaConf.to_container(OmegaConf.load(W + "LatentSync16/configs/unet/stage2_512.yaml").model), W + "small/unet_q8.pt")
x, t, a = torch.randn(1, 13, 16, 64, 64), torch.tensor(500), torch.randn(16, 50, 384)
with torch.inference_mode():
    net(x, t, encoder_hidden_states=a); T["unpack"] = 0.0
    with torch.profiler.profile(activities=[torch.profiler.ProfilerActivity.CPU]) as P:
        s = time.perf_counter(); net(x, t, encoder_hidden_states=a); total = time.perf_counter() - s
ev = sorted(P.key_averages(), key=lambda e: -e.self_cpu_time_total); all_ = sum(e.self_cpu_time_total for e in ev)
print(f"RESULT one call {total:.0f} s (with the measuring on); unpacking the 8-bit weights {T['unpack']:.1f} s = {100 * T['unpack'] / total:.0f} %")
for e in ev[:10]: print(f"RESULT {e.key:44s} {100 * e.self_cpu_time_total / all_:5.1f} %  ({e.count} times)")

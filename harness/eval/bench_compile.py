"""P77 (doc 82): one network call as now, with a newer torch, and compiled.  Same folder and LS_ settings as profile_latentsync.py.   bench_compile.py ANY_CFG.json ARM[,ARM]   arms: old new comp;  one line per block of three calls, picture numbers to $W/compile/out_ARM.pt"""
import subprocess, sys, time
arms = sys.argv.pop(2).split(","); src = open("C:/Users/anaim/ai-research-for-video-/harness/eval/profile_latentsync.py", encoding="utf-8").read(); exec(compile(src[:src.index('prof = W / "runs" / "profile_v2.csv"')], "profile_latentsync.py", "exec"))
import torch.nn.functional as F
smi = lambda q: subprocess.run(["nvidia-smi", "--query-gpu=" + q, "--format=csv,noheader,nounits"], capture_output=True, text=True).stdout.strip()
def lin(self, x): return F.linear(x, (self._q.half() * self._s).reshape(self._wshape), self.bias)
def con(self, x):   # the same as the 8-bit hooks, written as one plain step that a compiler can read
    five = x.dim() == 5
    if five: b, c, f, h, w = x.shape; x = x.permute(0, 2, 1, 3, 4).reshape(b * f, c, h, w)
    x = F.conv2d(x, (self._q.half() * self._s).reshape(self._wshape), self.bias, self.stride, self.padding, self.dilation, self.groups)
    return x.reshape(b, f, *x.shape[1:]).permute(0, 2, 1, 3, 4) if five else x
def clean():
    import types; n = 0
    for m in unet.modules():
        if hasattr(m, "_q"): m._forward_pre_hooks.clear(); m._forward_hooks.clear(); m.forward = types.MethodType(lin if isinstance(m, torch.nn.Linear) else con, m); n += 1
    print("BENCH plain 8-bit layers", n, flush=True)
def comp():
    n = 0
    for m in unet.modules():
        if type(m).__name__ in ("BasicTransformerBlock", "ResnetBlock3D", "TemporalTransformerBlock"): m.compile(dynamic=False); n += 1
    print("BENCH blocks to compile", n, flush=True)
CUR.update(seq_cfg=True, plan=None, windows=None, crop_after=None, lie=None, cfg_win=None, g_early=None); CUR["pass"] = 0
g = torch.Generator().manual_seed(1); x = torch.randn(2, 13, 16, 64, 64, generator=g).to("cuda", dtype); e = torch.randn(32, 50, 384, generator=g).to("cuda", dtype); call = lambda: unet(x, torch.tensor(500, device="cuda"), encoder_hidden_states=e).sample
with torch.no_grad():
    for a in arms:
        if a == "comp": clean(); comp(); t = time.perf_counter(); call(); torch.cuda.synchronize(); print(f"BENCH first compiled call {time.perf_counter() - t:.0f} s", flush=True)
        for r in range(2):
            for _ in range(60):
                if int(smi("temperature.gpu")) < 66: break
                time.sleep(2)
            torch.cuda.reset_peak_memory_stats(); d = []
            for i in range(4): torch.cuda.synchronize(); t = time.perf_counter(); o = call(); torch.cuda.synchronize(); d.append(time.perf_counter() - t)
            print(f"RESULT {a:5} torch {torch.__version__} block {r}: {np.mean(d[1:]):.3f} s ({min(d[1:]):.2f}-{max(d[1:]):.2f})  memory {torch.cuda.max_memory_allocated() / 2 ** 20:.0f} MiB  clock, heat {smi('clocks.gr,temperature.gpu')}", flush=True)
        torch.save(o.float().cpu(), f"C:/Users/anaim/ai-video-work/compile/out_{a}.pt")

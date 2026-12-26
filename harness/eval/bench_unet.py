"""P61 (doc 65): one network call, timed in several settings that should not change the picture.  Run like profile_latentsync.py (same folder and LS_ settings), latentsync16 python.   bench_unet.py ANY_CFG.json
Every setting is measured in the order A..E and then E..A, three calls each after one thrown away, starting below 66 C, so heat and order do not favour one."""
import subprocess, sys, time
src = open("C:/Users/anaim/ai-research-for-video-/harness/eval/profile_latentsync.py", encoding="utf-8").read(); exec(compile(src[:src.index('prof = W / "runs" / "profile_v2.csv"')], "profile_latentsync.py", "exec"))
smi = lambda q: subprocess.run(["nvidia-smi", "--query-gpu=" + q, "--format=csv,noheader,nounits"], capture_output=True, text=True).stdout.strip()
def fat(on):   # unpack every 8-bit layer once and keep it, or go back
    for m in unet.modules():
        if not hasattr(m, "_q"): continue
        if on: _deq_pre(m, None); m._keep = (m._forward_pre_hooks.copy(), m._forward_hooks.copy()); m._forward_pre_hooks.clear(); m._forward_hooks.clear()
        elif hasattr(m, "_keep"): m._forward_pre_hooks.update(m._keep[0]); m._forward_hooks.update(m._keep[1]); _deq_post(m, None, None); del m._keep
CUR.update(seq_cfg=True, plan=None, windows=None, crop_after=None, lie=None, cfg_win=None, g_early=None); CUR["pass"] = 0
torch.manual_seed(1); x = torch.randn(2, 13, 16, 64, 64, device="cuda", dtype=dtype); e = torch.randn(32, 50, 384, device="cuda", dtype=dtype); out = {}
def setup(k):
    fat(False); torch.backends.cudnn.benchmark = False; CUR["seq_cfg"] = True; torch.cuda.empty_cache()
    if k != "A q8": fat(True)
    if "bench" in k: torch.backends.cudnn.benchmark = True
    if "both" in k: CUR["seq_cfg"] = False
S = ["A q8", "B unpacked", "C unpacked+bench", "D unpacked+both branches"]; R = {k: [] for k in S}; M = {}
with torch.no_grad():
    for order in (S, S[::-1]):
        for k in order:
            setup(k)
            for _ in range(60):
                if int(smi("temperature.gpu")) < 66: break
                time.sleep(2)
            torch.cuda.reset_peak_memory_stats()
            for i in range(4):
                torch.cuda.synchronize(); t = time.perf_counter(); r = unet(x, torch.tensor(500, device="cuda"), encoder_hidden_states=e).sample; torch.cuda.synchronize(); d = time.perf_counter() - t
                if i: R[k].append(d)
            M[k] = torch.cuda.max_memory_allocated() / 2 ** 20; out.setdefault(k, r.float().cpu()); print("BENCH", k, "%.2f" % np.mean(R[k][-3:]), "s", smi("clocks.gr,temperature.gpu"), flush=True)
for k in S: print(f"RESULT {k:26} mean {np.mean(R[k]):.3f} s  ({min(R[k]):.2f}-{max(R[k]):.2f})  {100 * np.mean(R[k]) / np.mean(R[S[0]]):.0f} %  memory {M[k]:.0f} MiB  largest difference to A {float((out[k] - out[S[0]]).abs().max()):.2g}", flush=True)

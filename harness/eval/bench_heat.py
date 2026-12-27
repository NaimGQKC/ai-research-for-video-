"""P63 (doc 66): how many network calls per minute the hot laptop really manages, pauses included.   musetalk python: bench_heat.py run OUT.csv A B C C B A      (child: latentsync16 python, started by itself)
A as now, B waits asleep + economical processor speed, C pauses at 86 and goes on at 82 C, D85 breathes between calls at 85 C."""
import os, subprocess, sys, time
R = "C:/Users/anaim/ai-research-for-video-/harness/"; W = "C:/Users/anaim/ai-video-work/"; LP = "C:/Users/anaim/anaconda3/envs/latentsync16/python.exe"; SEC = float(os.environ.get("HEAT_SEC", 150))
if sys.argv[1] == "child":
    if os.environ.get("LS_COOL"): sys.path.insert(0, R + "eval"); import cool; print("COOL", cool.on(), flush=True)
    sys.argv[1] = W + "social/v4/lips.json"; src = open(R + "eval/profile_latentsync.py", encoding="utf-8").read(); exec(compile(src[:src.index('prof = W / "runs" / "profile_v2.csv"')], "profile_latentsync.py", "exec"))
    smi = lambda q: subprocess.run(["nvidia-smi", "--query-gpu=" + q, "--format=csv,noheader,nounits"], capture_output=True, text=True).stdout.strip()
    CUR.update(seq_cfg=True, plan=None, windows=None, crop_after=None, lie=None, cfg_win=None, g_early=None); CUR["pass"] = 0
    torch.manual_seed(1); x = torch.randn(2, 13, 16, 64, 64, device="cuda", dtype=dtype); e = torch.randn(32, 50, 384, device="cuda", dtype=dtype)
    pace = None
    if os.environ.get("LS_PACE"): sys.path.insert(0, R + "eval"); import cool; pace = cool.Pace(int(os.environ["LS_PACE"]))
    def call(): pace and pace(); r = unet(x, torch.tensor(500, device="cuda"), encoder_hidden_states=e).sample; torch.cuda.synchronize(); return r
    with torch.no_grad():
        t = time.time(); r = call(); k = 0
        while time.time() - t < 150 and (k % 4 or int(smi("temperature.gpu")) < (80 if os.environ.get("LS_PACE") else 84)): call(); k += 1
        print("WARM", f"{time.time() - t:.0f} s", flush=True); t = time.time(); n = 0; print("START", t, flush=True)
        while time.time() - t < SEC: call(); n += 1
        d = time.time() - t; pace and print("PACE waited", round(pace.wait), "s in", pace.k, "breaths", flush=True); print("DONE", time.time(), n, f"{n / d * 60:.2f}", "sum", f"{float(r.double().abs().sum()):.6f}", flush=True)
else:
    import psutil
    out = sys.argv[2]; new = not os.path.exists(out); f = open(out, "a"); new and f.write("setting,calls_per_min,calls,pauses,gpu_w,gpu_mhz,gpu_c,cpu_pct,checksum\n")
    for s in sys.argv[3:]:
        log = open(out[:-4] + f"_{s}.log", "w+", encoding="utf-8"); g = ["--hot", "86", "--cool", "82"] if s == "C" else []; e = dict(os.environ, PYTHONUTF8="1", PYTHONPATH=W + "LatentSync16", LS_CONFIG="configs/unet/stage2_512.yaml", LS_CKPT="checkpoints/latentsync_unet.pt", LS_SMALL=W + "small/unet_q8.pt", LS_VAE=W + "small/vae16")
        if s == "B": e["LS_COOL"] = "1"
        if s[0] == "D": e["LS_PACE"] = s[1:] or "85"
        p = subprocess.Popen([sys.executable, R + "overnight/guard.py", *g, "--", LP, R + "eval/bench_heat.py", "child"], cwd=W + "LatentSync16", env=e, stdout=log, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL); S = []; psutil.cpu_percent()
        while p.poll() is None:
            time.sleep(2); v = subprocess.run(["nvidia-smi", "--query-gpu=power.draw,clocks.gr,temperature.gpu", "--format=csv,noheader,nounits"], capture_output=True, text=True).stdout.split(","); S.append((time.time(), *map(float, v), psutil.cpu_percent()))
        log.seek(0); L = log.read(); 
        if "DONE" not in L: sys.exit(s + " failed\n" + L[-1500:])
        a = float(L.split("START ")[1].split()[0]); q = L.split("DONE ")[1].split(); S = [x for x in S if a <= x[0] <= float(q[0])]; m = lambda i: sum(x[i] for x in S) / len(S); row = f"{s},{q[2]},{q[1]},{L.split('START ')[1].count('paused')},{m(1):.0f},{m(2):.0f},{m(3):.1f},{m(4):.1f},{q[4]}"; f.write(row + "\n"); f.flush(); print("HEAT", row, flush=True)

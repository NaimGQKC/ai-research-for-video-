"""One engine per fresh process, so the peak memory is its own.  Needs the model saved by bench_ov.py.  Run with the python of ai-video-work/speed_env.
python bench_ov2.py app      the network as the app runs it on the processor (8-bit storage, unpacked layer by layer, feed-forward in pieces)
python bench_ov2.py ov       OpenVINO, 16-bit file
python bench_ov2.py pack8    make the 8-bit copy (NNCF compresses the matrix weights; convolutions stay 16-bit)
python bench_ov2.py ov8      OpenVINO, 8-bit copy
python bench_ov2.py igpu     OpenVINO, 16-bit file, on the built-in Intel graphics"""
import os, sys, time, psutil
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W = "C:/Users/anaim/ai-video-work/"; D = W + "speed_env/" + os.environ.get("OVDIR", "unet_ov") + "/"; mode = sys.argv[1]
import numpy as np, torch
torch.set_num_threads(8); torch.manual_seed(1); P = psutil.Process(); gb = lambda: P.memory_info().peak_wset / 1e9
x, t, a = torch.randn(1, 13, 16, 64, 64), torch.tensor(500), torch.randn(16, 50, 384)
if mode == "pack8":
    import openvino as ov, nncf
    m = nncf.compress_weights(ov.Core().read_model(D + "unet.xml"), mode=nncf.CompressWeightsMode.INT8_ASYM)
    ov.save_model(m, D + "unet8.xml", compress_to_fp16=False); print(f"RESULT 8-bit copy made: {os.path.getsize(D + 'unet8.bin') / 1e9:.2f} GB on disk", flush=True)
    sys.exit()
if mode == "app":
    sys.path[:0] = [R + "/product", W + "LatentSync16"]
    import cpu_mode; cpu_mode.install()
    from omegaconf import OmegaConf
    from latentsync.models.unet import UNet3DConditionModel
    net = cpu_mode.unet(UNet3DConditionModel, OmegaConf.to_container(OmegaConf.load(W + "LatentSync16/configs/unet/stage2_512.yaml").model), W + "small/unet_q8.pt")
    run = lambda: net(x, t, encoder_hidden_states=a).sample
else:
    import openvino as ov
    core = ov.Core(); dev = "GPU.0" if mode == "igpu" else "CPU"; print(f"{mode} on {core.get_property(dev, 'FULL_DEVICE_NAME')}", flush=True); t0 = time.time()
    c = core.compile_model(D + ("unet8.xml" if mode == "ov8" else "unet.xml"), dev, {"PERFORMANCE_HINT": "LATENCY"}); print(f"ready in {time.time() - t0:.0f} s", flush=True)
    run = lambda: torch.from_numpy(c([x.numpy(), t.numpy(), a.numpy()])[c.output(0)].copy())
print(f"{mode} loaded, {gb():.1f} GB", flush=True)
with torch.inference_mode():
    for k in (1, 2):
        s = time.time(); out = run(); took = time.time() - s; extra = ""
        if mode == "app": np.save(D + "app_out.npy", out.numpy())
        elif os.path.exists(D + "app_out.npy"): extra = f"   mean difference from the app's output {(out - torch.from_numpy(np.load(D + 'app_out.npy'))).abs().mean():.4f}"
        print(f"RESULT {mode} try {k}: {took:.0f} s   peak memory {gb():.1f} GB{extra}", flush=True)

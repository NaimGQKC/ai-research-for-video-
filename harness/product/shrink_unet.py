"""Smaller files of the LatentSync main network.  shrink_unet.py IN.pt OUTDIR
fp16 = exactly the numbers we already run with (checked here).  q8 = the P53 8-bit form (one scale per output channel), other tensors fp16. CPU only."""
import os, sys, torch
src, out = sys.argv[1:3]; ck = torch.load(src, map_location="cpu", weights_only=True); sd = ck.get("state_dict", ck); print("top keys", [k for k in ck][:4], "tensors", len(sd), flush=True)
half = {k: v.half() if v.is_floating_point() else v for k, v in sd.items()}
assert all(torch.isfinite(v).all() for v in half.values() if v.is_floating_point())
torch.save({"global_step": ck.get("global_step", 0), "state_dict": half}, out + "/unet_fp16.pt")
back = torch.load(out + "/unet_fp16.pt", map_location="cpu", weights_only=True)["state_dict"]
assert back.keys() == sd.keys() and all(torch.equal(back[k].float().half() if back[k].is_floating_point() else back[k], half[k]) for k in sd); print("fp16 file: same numbers as the running 16-bit network", flush=True)
q = {}; nq = 0
for k, v in half.items():
    if k.endswith(".weight") and v.dim() >= 2 and v.numel() >= 4096:
        w = v.float().reshape(v.shape[0], -1); s = w.abs().amax(1, keepdim=True).clamp_min(1e-8) / 127
        q[k] = {"q": torch.round(w / s).clamp(-127, 127).to(torch.int8).reshape(v.shape), "s": s.half().flatten()}; nq += 1
    else: q[k] = v
torch.save(q, out + "/unet_q8.pt"); print("q8 layers", nq)
for f in (src, out + "/unet_fp16.pt", out + "/unet_q8.pt"): print(os.path.basename(f), round(os.path.getsize(f) / 1e9, 2), "GB")

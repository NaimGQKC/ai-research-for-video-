"""P70: melt a free speed add-on (LoRA, made for Stable Diffusion 1.5) into the lip network and write a new 8-bit file.   add_lora.py UNET_fp16.pt LORA.safetensors OUT_q8.pt [strength]   processor only.
Only parts whose name and size fit are used; the sound layers (attn2) are left alone on purpose: ours listen to 384 numbers of sound, the add-on to 768 numbers of text."""
import sys, torch
from safetensors.torch import load_file
src, lora, out = sys.argv[1:4]; k0 = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
sd = torch.load(src, map_location="cpu", weights_only=True)["state_dict"]; L = load_file(lora); by = {"lora_unet_" + k[:-7].replace(".", "_"): k for k in sd if k.endswith(".weight")}
used, sound, other, rel = 0, 0, [], []
for b in sorted({k.split(".")[0] for k in L}):
    if "attn2" in b: sound += 1; continue
    u, d, a = L[b + ".lora_up.weight"].float(), L[b + ".lora_down.weight"].float(), float(L[b + ".alpha"]); r = d.shape[0]; k = by.get(b)
    w = (u.flatten(1) @ d.flatten(1)) * (a / r * k0)
    if k is None or w.numel() != sd[k].numel(): other.append((b, None if k is None else tuple(sd[k].shape), tuple(w.shape))); continue
    rel.append(float(w.norm() / sd[k].float().norm())); sd[k] = (sd[k].float() + w.reshape(sd[k].shape)).half(); used += 1
q = {}
for k, v in sd.items():
    if k.endswith(".weight") and v.dim() >= 2 and v.numel() >= 4096:
        w = v.float().reshape(v.shape[0], -1); s = w.abs().amax(1, keepdim=True).clamp_min(1e-8) / 127
        q[k] = {"q": torch.round(w / s).clamp(-127, 127).to(torch.int8).reshape(v.shape), "s": s.half().flatten()}
    else: q[k] = v
torch.save(q, out); print(f"used {used}, sound layers left out {sound}, did not fit {len(other)} {other[:8]}; change against the old weights: median {sorted(rel)[len(rel) // 2]:.3f}, largest {max(rel):.3f}")

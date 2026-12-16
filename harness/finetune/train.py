"""Fine-tune MuseTalk's UNet on one person within 8 GB: small LoRA on every attention layer plus the last up block.

Run from the MuseTalk folder:  python <this> DATA.npz OUT_DIR [--steps 4000 --batch 4]
Saves merged weights (drop-in replacement for unet.pth) as OUT_DIR/unet_stepN.pth.
"""
import argparse
import os
import random
import sys
import time

import numpy as np
import torch
from torch import nn

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import DEV, Vgg, load_unet, load_vae, positional, to_img  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("data")
ap.add_argument("out")
ap.add_argument("--steps", type=int, default=4000)
ap.add_argument("--batch", type=int, default=4)
ap.add_argument("--rank", type=int, default=16)
ap.add_argument("--save_every", type=int, default=500)
args = ap.parse_args()
os.makedirs(args.out, exist_ok=True)
torch.manual_seed(41)
random.seed(41)


class LoRALinear(nn.Module):
    def __init__(self, base, rank):
        super().__init__()
        self.base = base
        self.down = nn.Linear(base.in_features, rank, bias=False).to(DEV)
        self.up = nn.Linear(rank, base.out_features, bias=False).to(DEV)
        nn.init.kaiming_uniform_(self.down.weight, a=5 ** 0.5)
        nn.init.zeros_(self.up.weight)

    def forward(self, x, *a, **k):
        return self.base(x) + self.up(self.down(x.float())).to(x.dtype)


unet = load_unet()
unet.requires_grad_(False)
lora = {}
for name, mod in list(unet.named_modules()):
    if isinstance(mod, nn.Linear) and ".attn" in name:
        parent_name, child = name.rsplit(".", 1)
        wrapped = LoRALinear(mod, args.rank)
        unet.get_submodule(parent_name)._modules[child] = wrapped
        lora[name] = wrapped
tail = []
for part in (unet.up_blocks[3], unet.conv_norm_out, unet.conv_out):
    for p in part.parameters():
        if not p.requires_grad:
            p.requires_grad_(True)
            tail.append(p)
lora_params = [p for m in lora.values() for p in (m.down.weight, m.up.weight)]
tail = [p for p in tail if all(p is not q for q in lora_params)]
print(f"LoRA layers {len(lora)}, LoRA params {sum(p.numel() for p in lora_params)/1e6:.1f}M, "
      f"tail params {sum(p.numel() for p in tail)/1e6:.1f}M", flush=True)
unet.enable_gradient_checkpointing()
unet.train()
vae = load_vae()
vae.enable_gradient_checkpointing()
vae.train()
vgg = Vgg()

d = np.load(args.data)
train = np.where(~d["is_test"] & (d["crops"].mean((1, 2, 3)) > 40))[0]  # drop the black fade-in
idx, lat, mlat, audio, crops = d["idx"], d["lat"], d["mlat"], d["audio"], d["crops"]
print("training frames", len(train), flush=True)


def other_frame(i):
    while True:
        j = int(random.choice(train))
        if abs(int(idx[j]) - int(idx[i])) > 25:
            return j


opt = torch.optim.AdamW([{"params": lora_params, "lr": 1e-4}, {"params": tail, "lr": 1e-5}], weight_decay=0.01)
scaler = torch.cuda.amp.GradScaler()
sf = vae.config.scaling_factor


def save(step):
    sd = {}
    for k, v in unet.state_dict().items():
        if ".down.weight" in k or ".up.weight" in k:
            continue
        sd[k.replace(".base.", ".")] = v.detach().cpu().clone()
    for name, m in lora.items():
        sd[name + ".weight"] += (m.up.weight @ m.down.weight).detach().cpu()
    torch.save({k: v.half() for k, v in sd.items()}, os.path.join(args.out, f"unet_step{step}.pth"))


ckpt = os.path.join(args.out, "resume.pt")
first = 1
if os.path.exists(ckpt):  # carry on after a sleep, crash or restart
    c = torch.load(ckpt, map_location=DEV)
    for p, v in zip(lora_params + tail, c["params"]):
        p.data.copy_(v)
    opt.load_state_dict(c["opt"])
    scaler.load_state_dict(c["scaler"])
    first = c["step"] + 1
    random.seed(41 + first)
    print("resuming from step", first, flush=True)
order, t0, running = [], time.time(), []
for step in range(first, args.steps + 1):
    if len(order) < args.batch:
        order = [int(i) for i in train]
        random.shuffle(order)
    ids = [order.pop() for _ in range(args.batch)]
    refs = [other_frame(i) for i in ids]
    inp = torch.from_numpy(np.concatenate([mlat[ids], lat[refs]], axis=1)).to(DEV).float()
    target = torch.from_numpy(lat[ids]).to(DEV).float()
    cond = positional(torch.from_numpy(audio[ids]).to(DEV).float())
    real = to_img(crops[ids])
    with torch.autocast("cuda", dtype=torch.float16):
        pred = unet(inp, torch.tensor([0], device=DEV), encoder_hidden_states=cond).sample
        img = vae.decode(pred / sf).sample
        low_p, low_r = img[:, :, 128:], real[:, :, 128:]
        mouth = (img[:, :, 140:236, 56:200] - real[:, :, 140:236, 56:200]).abs().mean()
        loss = ((pred - target).abs().mean() + (low_p - low_r).abs().mean() + mouth
                + 0.05 * vgg(low_p, low_r))
    opt.zero_grad(set_to_none=True)
    scaler.scale(loss).backward()
    scaler.unscale_(opt)
    torch.nn.utils.clip_grad_norm_(lora_params + tail, 1.0)
    scaler.step(opt)
    scaler.update()
    running.append(loss.item())
    if step % 50 == 0 or step == 10:
        print(f"step {step} loss {np.mean(running[-200:]):.4f} {(time.time()-t0)/(step-first+1):.2f}s/step "
              f"peak {torch.cuda.max_memory_allocated()/2**30:.1f}GB", flush=True)
    if step % args.save_every == 0 or step == args.steps:
        torch.save({"step": step, "params": [p.detach().cpu() for p in lora_params + tail],
                    "opt": opt.state_dict(), "scaler": scaler.state_dict()}, ckpt + ".tmp")
        os.replace(ckpt + ".tmp", ckpt)
        if step % 1000 == 0 or step == args.steps:
            save(step)
        print("saved step", step, flush=True)

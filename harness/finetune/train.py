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
ap.add_argument("--stride", type=int, default=1, help="train on every Nth frame")
ap.add_argument("--sync", type=float, default=0.0, help="weight of the lip-sync judge (MuseTalk uses 0.05)")
ap.add_argument("--wav", help="16 kHz audio of the whole video, needed with --sync")
ap.add_argument("--mouth_first", type=int, default=0, help="score only the mouth for the first N steps")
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
idx, lat, mlat, audio, crops, is_test = (d[k] for k in ("idx", "lat", "mlat", "audio", "crops", "is_test"))
usable = ~is_test & (crops.mean((1, 2, 3)) > 40)  # no held-out speech, no black fade-in
train = np.where(usable & (idx % args.stride == 0))[0]
if args.sync:
    from common import load_judge
    judge, mel = load_judge(args.wav)
    # runs of 16 consecutive training frames, the length the judge looks at
    starts = [k for k in range(len(idx) - 15) if idx[k + 15] - idx[k] == 15 and usable[k:k + 16].all()]
    assert args.batch < 16
    print("judge windows", len(starts), flush=True)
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
order, t0, running, agreement = [], time.time(), [], []
for step in range(first, args.steps + 1):
    if len(order) < args.batch:
        order = [int(i) for i in train]
        random.shuffle(order)
    if args.sync:
        start = random.choice(starts)
        offset = random.randrange(16 - args.batch + 1)
        ids = list(range(start + offset, start + offset + args.batch))  # consecutive frames
    else:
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
        if step <= args.mouth_first:
            zone = (slice(None), slice(None), slice(17, 30), slice(7, 25))  # the mouth, in the small picture
            loss = ((pred[zone] - target[zone]).abs().mean() + mouth
                    + 0.05 * vgg(img[:, :, 140:236, 56:200], real[:, :, 140:236, 56:200]))
        else:
            loss = ((pred - target).abs().mean() + (low_p - low_r).abs().mean() + mouth
                    + 0.05 * vgg(low_p, low_r))
        if args.sync:
            # the judge sees 16 frames: the real ones, with the model's frames put in their places
            window = to_img(crops[start:start + 16])[:, :, 128:]
            window = torch.cat([window[:offset], low_p.float(), window[offset + args.batch:]])
            eyes = judge.get_image_embed(window.reshape(1, 48, 128, 256))
    if args.sync:
        with torch.no_grad():
            ears = judge.get_audio_embed(mel(int(idx[start])))
        agree = torch.nn.functional.cosine_similarity(ears.float(), eyes.float()).clamp(1e-6, 1)
        loss = loss - args.sync * agree.log().mean()
        agreement.append(agree.item())
    opt.zero_grad(set_to_none=True)
    scaler.scale(loss).backward()
    scaler.unscale_(opt)
    torch.nn.utils.clip_grad_norm_(lora_params + tail, 1.0)
    scaler.step(opt)
    scaler.update()
    running.append(loss.item())
    if step % 50 == 0 or step == 10:
        print(f"step {step} loss {np.mean(running[-200:]):.4f} {(time.time()-t0)/(step-first+1):.2f}s/step "
              f"peak {torch.cuda.max_memory_allocated()/2**30:.1f}GB"
              + (f" judge {np.mean(agreement[-200:]):.3f}" if args.sync else ""), flush=True)
    if step % args.save_every == 0 or step == args.steps:
        torch.save({"step": step, "params": [p.detach().cpu() for p in lora_params + tail],
                    "opt": opt.state_dict(), "scaler": scaler.state_dict()}, ckpt + ".tmp")
        os.replace(ckpt + ".tmp", ckpt)
        if step % 1000 == 0 or step == args.steps:
            save(step)
        print("saved step", step, flush=True)

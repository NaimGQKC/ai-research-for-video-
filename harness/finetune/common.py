"""Shared model loading for the one-person fine-tune (run from the MuseTalk folder)."""
import json
import math
import os
import sys

import numpy as np
import torch
from diffusers import AutoencoderKL, UNet2DConditionModel

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

BASE_UNET = "./models/musetalkV15/unet.pth"
DEV = "cuda"


def load_unet(weights=BASE_UNET, dtype=torch.float32):
    with open("./models/musetalkV15/musetalk.json") as f:
        unet = UNet2DConditionModel(**json.load(f))
    unet.load_state_dict(torch.load(weights, map_location="cpu"))
    return unet.to(DEV, dtype)


def load_vae(dtype=torch.float32):
    return AutoencoderKL.from_pretrained("./models/sd-vae").to(DEV, dtype).requires_grad_(False)


def positional(audio):
    """Same positional encoding MuseTalk adds to the (B, 50, 384) audio block."""
    _, n, d = audio.shape
    pos = torch.arange(n, dtype=torch.float32, device=audio.device).unsqueeze(1)
    div = torch.exp(torch.arange(0, d, 2, device=audio.device).float() * (-math.log(10000.0) / d))
    pe = torch.zeros(n, d, device=audio.device)
    pe[:, 0::2] = torch.sin(pos * div)
    pe[:, 1::2] = torch.cos(pos * div)
    return audio + pe.to(audio.dtype)


def to_img(crops_bgr):
    """uint8 BGR (B, H, W, 3) -> RGB float in [-1, 1], (B, 3, H, W)."""
    x = torch.from_numpy(np.ascontiguousarray(crops_bgr[..., ::-1])).to(DEV).float()
    return x.permute(0, 3, 1, 2) / 127.5 - 1.0


class Vgg(torch.nn.Module):
    """Perceptual distance from the VGG16 already on disk (first four blocks)."""

    def __init__(self):
        super().__init__()
        from torchvision.models import VGG16_Weights, vgg16
        f = vgg16(weights=VGG16_Weights.IMAGENET1K_V1).features.eval().requires_grad_(False)
        self.blocks = torch.nn.ModuleList([f[:4], f[4:9], f[9:16], f[16:23]]).to(DEV)
        self.register_buffer("mean", torch.tensor([0.485, 0.456, 0.406], device=DEV).view(1, 3, 1, 1))
        self.register_buffer("std", torch.tensor([0.229, 0.224, 0.225], device=DEV).view(1, 3, 1, 1))

    def forward(self, a, b):
        a = ((a + 1) / 2 - self.mean) / self.std
        b = ((b + 1) / 2 - self.mean) / self.std
        total = 0.0
        for block in self.blocks:
            a, b = block(a), block(b)
            total = total + (a - b).abs().mean()
        return total


def load_judge(wav_path):
    """LatentSync's lip-sync judge as shipped with MuseTalk, plus a function giving its audio input for a frame."""
    from omegaconf import OmegaConf
    from musetalk.data import audio as mel_audio
    from musetalk.models.syncnet import SyncNet
    cfg = OmegaConf.load("./configs/training/syncnet.yaml")
    judge = SyncNet(OmegaConf.to_container(cfg.model))
    judge.load_state_dict(torch.load(cfg.ckpt.inference_ckpt_path, map_location="cpu")["state_dict"])
    judge = judge.to(DEV).eval().requires_grad_(False)
    spec = mel_audio.melspectrogram(mel_audio.load_wav(wav_path, 16000)).T

    def mel(frame):
        start = int(80 * frame / 25)
        return torch.from_numpy(np.ascontiguousarray(spec[start:start + 52].T))[None, None].float().to(DEV)

    return judge, mel

"""Decode only the lower part of the face with the SD VAE decoder.
The cheap low-resolution part (mid block, up block 0) runs on the whole latent; the rest only on rows >= r0 (64-px scale, 1 row = 4 output px).
GroupNorm averages over the whole picture, so a plain crop shifts colours: `stats` holds the per-layer mean/variance of full decodes."""
import torch
import torch.nn.functional as F

class CropDecoder:
    def __init__(self, vae, r0=26):
        self.v, self.d, self.r0 = vae, vae.decoder, r0
        self.norms = [m for b in self.d.up_blocks[1:] for m in b.modules() if isinstance(m, torch.nn.GroupNorm)] + [self.d.conv_norm_out]
        self.mode = "off"; self.rec = None; self.stats = None
        for i, m in enumerate(self.norms): m._idx = i; m.forward = self._make(m)

    def _make(self, m):
        def forward(x):
            if self.mode == "off": return F.group_norm(x, m.num_groups, m.weight, m.bias, m.eps)
            if self.mode == "record":
                g = x.float().reshape(x.shape[0], m.num_groups, -1); cut = self.r0 * x.shape[2] // 64
                u = x[:, :, :cut].float().reshape(x.shape[0], m.num_groups, -1)
                self.rec[m._idx] = (g.mean(-1), g.var(-1, unbiased=False), u.mean(-1), (u * u).mean(-1))
                return F.group_norm(x, m.num_groups, m.weight, m.bias, m.eps)
            st = self.stats[m._idx]
            if self.mode == "upper":   # this frame's own lower part + a borrowed upper part = the averages of the whole picture
                g = x.float().reshape(x.shape[0], m.num_groups, -1); a = 1 - self.r0 / 64
                mean = a * g.mean(-1) + (1 - a) * st[2]; var = (a * (g * g).mean(-1) + (1 - a) * st[3] - mean * mean).clamp_min(0)
            else: mean, var = st[0], st[1]
            rep = x.shape[1] // m.num_groups   # fixed statistics folded into one scale and shift per channel
            sc = torch.rsqrt(var + m.eps).repeat_interleave(rep, 1); w = m.weight[None] * sc; b = m.bias[None] - mean.repeat_interleave(rep, 1) * w
            return x * w[..., None, None].to(x.dtype) + b[..., None, None].to(x.dtype)
        return forward

    def record(self, z):
        """Full decode; returns (picture, [(mean, var) per layer], each (N, groups))."""
        self.mode, self.rec = "record", [None] * len(self.norms); out = self.v.decode(z).sample; self.mode = "off"; return out, self.rec

    def low(self, z):
        d = self.d; x = d.conv_in(self.v.post_quant_conv(z)); return d.up_blocks[0](d.mid_block(x))

    def crop(self, z, stats=None, mode="upper"):
        """Output rows from 4*r0 down. stats=None: plain crop (own averages)."""
        d = self.d; x = self.low(z)[:, :, self.r0:]
        self.mode, self.stats = ("off", None) if stats is None else (mode, stats)
        for b in d.up_blocks[1:]: x = b(x)
        x = d.conv_out(d.conv_act(d.conv_norm_out(x))); self.mode = "off"; return x

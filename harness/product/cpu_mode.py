"""LS_CPU=1: the mouth step with no graphics card, in as little memory as we can (doc 103).  The graphics card path does not use this file.
install()  after the LatentSync folder is on sys.path and before its pipeline is imported: every "cuda" becomes the processor, numbers are 32-bit (the processor cannot do most 16-bit sums).
unet(...)  builds the drawing model without ever holding a full-size copy: the 8-bit file stays compressed in memory (read from disk as needed) and each layer is unpacked just before it runs."""
import atexit, types
import torch
from torch import nn

DT = torch.float32


def _cpu(d): return torch.device("cpu") if (isinstance(d, str) and d.startswith("cuda")) or (isinstance(d, torch.device) and d.type == "cuda") else d


def _moved(orig):
    return lambda self, *a, **k: orig(self, *[_cpu(x) for x in a], **{n: _cpu(v) for n, v in k.items()})


def note(stage):   # which stage pushed the peak up
    import psutil; m = psutil.Process().memory_info()
    print(f"PROFILE memory after {stage}: held {m.rss / 1e9:.2f} GB, most held so far {m.peak_wset / 1e9:.2f} GB, most asked for {m.peak_pagefile / 1e9:.2f} GB", flush=True)


def install():
    for f in ("synchronize", "empty_cache", "reset_peak_memory_stats", "set_per_process_memory_fraction"): setattr(torch.cuda, f, lambda *a, **k: None)
    for f in ("max_memory_allocated", "max_memory_reserved", "memory_allocated"): setattr(torch.cuda, f, lambda *a, **k: 0)
    torch.cuda.get_device_properties = lambda *a: types.SimpleNamespace(total_memory=0)
    torch.Tensor.cuda = lambda self, *a, **k: self
    nn.Module.cuda = lambda self, *a, **k: self
    torch.Tensor.to, nn.Module.to = _moved(torch.Tensor.to), _moved(nn.Module.to)
    from latentsync.utils.affine_transform import AlignRestore
    init = AlignRestore.__init__
    AlignRestore.__init__ = lambda self, *a, **k: init(self, *a, **dict(k, device="cpu", dtype=DT))
    atexit.register(note, "the end")
    note("start")


def _unpack(mod, inp): mod.weight.data = (mod._q.to(DT) * mod._s.to(DT)).reshape(mod._wshape)


def _drop(mod, inp, out): mod.weight.data = torch.empty(0, dtype=DT)


def few_at_a_time(tokens=4096):
    """The widening layers of the attention blocks (8 times as wide inside) work on every point by itself: give them a few thousand points at a time.  Same numbers out, much less memory."""
    from diffusers.models.attention import FeedForward
    whole = FeedForward.forward
    def part(self, x, *a, **k):
        y = [whole(self, p, *a, **k) for p in x.reshape(-1, x.shape[-1]).split(tokens)]
        return torch.cat(y).reshape(*x.shape[:-1], y[0].shape[-1])
    FeedForward.forward = part


def unet(cls, model_config, path):
    """The drawing model from the 8-bit file of harness/product/shrink_unet.py.  Same layers and numbers as load_small in profile_latentsync.py."""
    with torch.device("meta"): net = cls.from_config(model_config)          # shapes only, no memory
    d = torch.load(path, map_location="cpu", weights_only=True, mmap=True)  # the file is read from disk as it is used
    mods = dict(net.named_modules()); plain = {}; n = 0
    for k in net.state_dict():
        v = d[k]
        if not isinstance(v, dict): plain[k] = v.to(DT) if v.is_floating_point() else v; continue
        m = mods[k[:-len(".weight")]]; assert v["q"].shape == m.weight.shape, k
        o = v["q"].shape[0]; m._wshape = v["q"].shape; m.weight = nn.Parameter(torch.empty(0, dtype=DT), requires_grad=False)
        m.register_buffer("_q", v["q"].reshape(o, 1, -1), persistent=False); m.register_buffer("_s", v["s"].reshape(o, 1, 1), persistent=False)
        m.register_forward_pre_hook(_unpack); m.register_forward_hook(_drop); n += 1
    missing, _ = nn.Module.load_state_dict(net, plain, strict=False, assign=True)   # the class has its own, without "assign"
    left = [k for k, t in list(net.named_parameters()) + list(net.named_buffers()) if t.is_meta]
    assert n == 522 and not left, ("small file does not fill the network", n, left[:5])
    few_at_a_time()
    return net.eval().requires_grad_(False)

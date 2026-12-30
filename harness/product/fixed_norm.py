"""Decode only the part of the face that is pasted (docs/research/87, P85b).  The picture decoder divides by averages over the whole picture, so a cut-out alone changes the skin colour.
For one person in one clip these averages hardly change: they are measured on 8 whole faces spread over the clip, then kept fixed while the rest is decoded without the forehead (rows 16 to 63 of 64; the redrawn area starts at row 24)."""
import types, torch


class Cut:
    def __init__(s, decoder, top=16, learn=8):
        s.top, s.learn, s.mode, s.st = top, learn, "plain", {m: [] for m in decoder.modules() if isinstance(m, torch.nn.GroupNorm)}
        for m in s.st: m.forward = types.MethodType(s._norm, m)

    def _norm(s, m, x):
        if s.mode == "plain": return torch.nn.GroupNorm.forward(m, x)
        if s.mode == "learn": q = x.float().reshape(x.shape[0], m.num_groups, -1); s.st[m].append((q.mean(2), (q ** 2).mean(2))); return torch.nn.GroupNorm.forward(m, x)
        a, k = s.st[m]; w = [1, -1] + [1] * (x.dim() - 2); return (x - a.view(w)) * k.view(w) * m.weight.view(w) + m.bias.view(w)

    def __call__(s, decode, z):   # z: 1 x 4 x frames x 64 x 64; decode gives frames x 3 x 512 x 512; the rows left out stay 0 and are replaced by the real picture afterwards
        return torch.cat(list(s.pieces(decode, z)))

    def pieces(s, decode, z):   # the same in order, a few pictures at a time
        n = z.shape[2]; pick = sorted({round(i * (n - 1) / (s.learn - 1)) for i in range(s.learn)}); done = 0
        if n < 4 * s.learn:
            s.mode = "plain"
            for q in range(0, n, 16): yield decode(z[:, :, q:q + 16]).half().cpu()
            return
        s.st = {m: [] for m in s.st}; s.mode = "learn"; out = {i: decode(z[:, :, i:i + 1]).half().cpu()[0] for i in pick}
        for m, v in s.st.items():
            a = torch.cat([q[0] for q in v]).mean(0); b = torch.cat([q[1] for q in v]).mean(0); k = m.num_channels // m.num_groups; s.st[m] = (a.repeat_interleave(k).half(), (1 / (b - a ** 2 + m.eps).sqrt()).repeat_interleave(k).half())
        s.mode = "fixed"; rest = [i for i in range(n) if i not in pick]
        for q in range(0, len(rest), 16):
            i = rest[q:q + 16]; s.mode = "fixed"; d = decode(z[:, :, i, s.top:]).half().cpu(); s.mode = "plain"
            for k, p in zip(i, d): out[k] = torch.cat([torch.zeros(3, s.top * 8, z.shape[4] * 8, dtype=p.dtype), p], dim=1)
            a = done
            while done in out: done += 1
            if done > a: yield torch.stack([out.pop(k) for k in range(a, done)])
        s.mode = "plain"


class Net:
    """The same for the lip network (P86).  key = (pass, run without or with sound): the averages differ between them.  "learn" collects them from blocks run whole, "fixed" uses them for blocks run without the forehead."""
    def __init__(s, net):
        s.mode, s.key, s.st, s.ready = "plain", None, {}, {}
        for m in net.modules():
            if isinstance(m, torch.nn.GroupNorm): m.forward = types.MethodType(s._norm, m)
    def clear(s): s.st, s.ready = {}, {}
    def _norm(s, m, x):
        v5 = x.dim() == 5; f = x.shape[2] if v5 else 0
        if v5: assert x.shape[0] == 1; x = x[0].transpose(0, 1)   # frames x channels x h x w
        if s.mode == "fixed":
            r = s.ready.get((s.key, m))
            if r is None: v = s.st[(s.key, m)]; k = m.num_channels // m.num_groups; a = torch.cat([q[0] for q in v]).mean(0); d = torch.cat([q[1] for q in v]).mean(0); r = s.ready[(s.key, m)] = (a.repeat_interleave(k).to(x.dtype), (1 / (d + m.eps).sqrt()).repeat_interleave(k).to(x.dtype))
            w = [1, -1] + [1] * (x.dim() - 2); y = (x - r[0].view(w)) * r[1].view(w) * m.weight.view(w).to(x.dtype) + m.bias.view(w).to(x.dtype)
        else:
            if s.mode == "learn": q = x.float().reshape(x.shape[0], m.num_groups, -1); s.st.setdefault((s.key, m), []).append((q.mean(2), q.var(2, unbiased=False)))
            y = torch.nn.GroupNorm.forward(m, x)
        return y.transpose(0, 1)[None] if v5 else y

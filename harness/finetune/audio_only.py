"""E2: can a tiny model that never sees the face predict how open his mouth is, from the audio alone?

Run:  python <this> FULL_DATA.npz
Model choice uses a validation block cut out of the training footage; the held-out speech is scored once.
"""
import sys

import numpy as np
import torch
from torch import nn

torch.manual_seed(0)
d = np.load(sys.argv[1])
idx, opened, is_test = d["idx"], d["open"], d["is_test"]
audio = d["audio"].astype(np.float32).reshape(len(idx), 10, 5 * 384)  # 10 time steps around each frame
dev = "cuda"
train_all = np.where(~is_test)[0]
# validation: every 8th block of 10 s of the training footage
block = (idx // 250) % 8 == 3
train, val = train_all[~block[train_all]], train_all[block[train_all]]
mean = audio[train].mean(axis=(0, 1))
std = audio[train].std(axis=(0, 1)) + 1e-5
x = torch.from_numpy((audio - mean) / std).to(dev)
y = torch.from_numpy(opened).to(dev)
y_mean, y_std = y[torch.from_numpy(train).to(dev)].mean(), y[torch.from_numpy(train).to(dev)].std()


def net(width, drop):
    return nn.Sequential(
        nn.Conv1d(1920, width, 1), nn.GELU(), nn.Dropout(drop),
        nn.Conv1d(width, width, 3, padding=1), nn.GELU(), nn.Dropout(drop),
        nn.Conv1d(width, width, 3, padding=1), nn.GELU(),
        nn.Flatten(), nn.Linear(width * 10, width), nn.GELU(), nn.Linear(width, 1)).to(dev)


def predict(m, ids):
    m.eval()
    with torch.no_grad():
        return (m(x[ids].transpose(1, 2)).squeeze(1) * y_std + y_mean).cpu().numpy()


def corr(a, b):
    return float(np.corrcoef(a, b)[0, 1])


best = None
for width, drop, lr in ((64, 0.1, 1e-3), (64, 0.4, 1e-3), (128, 0.4, 5e-4), (32, 0.4, 2e-3), (256, 0.5, 3e-4)):
    torch.manual_seed(0)
    m = net(width, drop)
    opt = torch.optim.AdamW(m.parameters(), lr=lr, weight_decay=0.05)
    ids = torch.from_numpy(train).to(dev)
    for epoch in range(30):
        m.train()
        for b in ids[torch.randperm(len(ids), device=dev)].split(128):
            pred = m(x[b].transpose(1, 2)).squeeze(1)
            loss = nn.functional.smooth_l1_loss(pred, (y[b] - y_mean) / y_std)
            opt.zero_grad()
            loss.backward()
            opt.step()
        score = corr(predict(m, val), opened[val])
        if best is None or score > best[0]:
            best = (score, width, drop, lr, epoch, predict(m, np.where(is_test)[0]))
    print(f"width {width} drop {drop}: best validation so far {best[0]:.3f}", flush=True)

score, width, drop, lr, epoch, pred = best
test = np.where(is_test)[0]
sec = idx[test] / 25
params = sum(p.numel() for p in net(width, drop).parameters())
print(f"chosen width {width} drop {drop} epoch {epoch}: validation {score:.3f}, {params/1e6:.2f}M weights")
for name, mask in (("en", sec < 100), ("es", sec >= 100)):
    print(name, "held-out follows real mouth:", round(corr(pred[mask], opened[test][mask]), 3))
np.savez(sys.argv[1].replace("data.npz", "audio_only_pred.npz"), idx=idx[test], pred=pred, real=opened[test])

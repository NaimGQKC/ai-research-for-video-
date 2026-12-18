"""How much footage does the audio-only mouth-opening model need? Same tiny net as audio_only.py, trained on
1, 2, 4, 8 minutes of random 10-second blocks (3 draws each, the last one all), scored on the same held-out speech.

Run:  python <this> FULL_DATA.npz OUT.csv
"""
import csv
import sys

import numpy as np
import torch
from torch import nn

d = np.load(sys.argv[1])
idx, opened, is_test = d["idx"], d["open"], d["is_test"]
audio = d["audio"].astype(np.float32).reshape(len(idx), 10, 5 * 384)
dev = "cuda"
pool = np.where(~is_test)[0]
block_id = idx // 250                      # 10-second blocks
val_blocks = {b for b in np.unique(block_id[pool]) if b % 8 == 3}
val = pool[np.isin(block_id[pool], list(val_blocks))]
train_pool = pool[~np.isin(block_id[pool], list(val_blocks))]
blocks = np.array(sorted(set(block_id[train_pool])))
test = np.where(is_test)[0]
sec = idx[test] / 25
mean, std = audio[train_pool].mean(axis=(0, 1)), audio[train_pool].std(axis=(0, 1)) + 1e-5
x = torch.from_numpy((audio - mean) / std).to(dev)
y_all = torch.from_numpy(opened).to(dev)


def net(width=64, drop=0.4):
    return nn.Sequential(
        nn.Conv1d(1920, width, 1), nn.GELU(), nn.Dropout(drop),
        nn.Conv1d(width, width, 3, padding=1), nn.GELU(), nn.Dropout(drop),
        nn.Conv1d(width, width, 3, padding=1), nn.GELU(),
        nn.Flatten(), nn.Linear(width * 10, width), nn.GELU(), nn.Linear(width, 1)).to(dev)


def corr(a, b):
    return float(np.corrcoef(a, b)[0, 1])


def fit(train_ids, seed):
    torch.manual_seed(seed)
    ids = torch.from_numpy(train_ids).to(dev)
    ym, ys = y_all[ids].mean(), y_all[ids].std()
    m = net()
    opt = torch.optim.AdamW(m.parameters(), lr=1e-3, weight_decay=0.05)

    def predict(sel):
        m.eval()
        with torch.no_grad():
            return (m(x[sel].transpose(1, 2)).squeeze(1) * ys + ym).cpu().numpy()
    best = (-9, None)
    for epoch in range(30):
        m.train()
        for b in ids[torch.randperm(len(ids), device=dev)].split(128):
            loss = nn.functional.smooth_l1_loss(m(x[b].transpose(1, 2)).squeeze(1), (y_all[b] - ym) / ys)
            opt.zero_grad()
            loss.backward()
            opt.step()
        s = corr(predict(val), opened[val])           # pick the epoch on validation, never on the test speech
        if s > best[0]:
            best = (s, predict(test))
    return best[1]


rows = []
rng = np.random.RandomState(0)
for minutes, draws in ((1, 3), (2, 3), (4, 3), (8, 3), (None, 1)):
    for draw in range(draws):
        n = len(blocks) if minutes is None else int(minutes * 6)      # 6 blocks of 10 s per minute
        chosen = blocks if minutes is None else rng.choice(blocks, size=min(n, len(blocks)), replace=False)
        ids = train_pool[np.isin(block_id[train_pool], chosen)]
        pred = fit(ids, draw)
        en = corr(pred[sec < 100], opened[test][sec < 100])
        es = corr(pred[sec >= 100], opened[test][sec >= 100])
        rows.append((minutes or round(len(ids) / 1500, 1), draw, len(ids), round(en, 3), round(es, 3)))
        print("minutes", rows[-1][0], "draw", draw, "frames", len(ids), "EN", rows[-1][3], "ES", rows[-1][4], flush=True)
with open(sys.argv[2], "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["minutes", "draw", "frames", "corr_en", "corr_es"])
    w.writerows(rows)

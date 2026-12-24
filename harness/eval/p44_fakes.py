"""P44 known-answer clips from finished runs (CPU).  p44_fakes.py KIND AMOUNT FROMPREFIX TOPREFIX ID...
KIND: sharp (plain sharpening, amount 0.8 = first setting), glass (same noise on every frame), crawl (new noise on every frame)"""
import os, sys
import cv2, numpy as np
kind, amt, src, dst, *I = sys.argv[1:]; amt = float(amt); W = "C:/Users/anaim/ai-video-work/runs/"
for i in I:
    z = np.load(W + f"{src}{i}/raw.npz"); F = z["faces"].astype(np.float32); g = np.random.default_rng(0); n, h, w = F.shape[:3]; mk = lambda: cv2.GaussianBlur(g.standard_normal((h, w)).astype(np.float32), (0, 0), .8)[..., None] * amt; one = mk()
    X = np.stack([f + (amt * (cv2.GaussianBlur(f, (0, 0), .7) - cv2.GaussianBlur(f, (0, 0), 1.8)) if kind == "sharp" else one if kind == "glass" else mk()) for f in F]); os.makedirs(W + dst + i, exist_ok=True); np.savez_compressed(W + dst + i + "/raw.npz", faces=X.clip(0, 255).astype(np.uint8), mats=z["mats"])

"""MuseTalk inference with the chin-free crop. Run from the MuseTalk folder like scripts.inference;
set CHINFREE to the multipliers.json written by rebox.py."""
import json
import os
import runpy
import sys

import cv2
import numpy as np

sys.path.insert(0, os.getcwd())
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chinfree  # noqa: E402
import musetalk.utils.preprocessing as pp  # noqa: E402
from mmpose.apis import inference_topdown  # noqa: E402

mult = json.load(open(os.environ["CHINFREE"]))


def get_landmark_and_bbox(img_list, upperbondrange=0):
    frames = [cv2.imread(p) for p in img_list]
    coords = []
    for f in frames:
        pts = inference_topdown(pp.model, f)[0].pred_instances.keypoints[0][23:91].astype(np.float32)
        x1, y1, x2, y2 = chinfree.box(pts, mult, f.shape[1], f.shape[0])
        coords.append((x1, y1, x2, y2 - 10))  # inference adds its 10 px margin back
    return coords, frames


pp.get_landmark_and_bbox = get_landmark_and_bbox
sys.argv[0] = "scripts.inference"
runpy.run_module("scripts.inference", run_name="__main__")

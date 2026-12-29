"""Put the objects in front of the face back into finished clips.   python faces_keep.py DIR NAME[,NAME] ARM JOB_PREFIX
Reads DIR/NAME.mp4, DIR/NAME_ARM.mp4 and runs/JOB_PREFIXNAME/raw.npz, writes DIR/NAME_ARM_keep.mp4."""
import os, subprocess, sys, cv2, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "product")); import occluders
W = "C:/Users/anaim/ai-video-work/"


def read(f):
    c = cv2.VideoCapture(f); V = []
    while True:
        ok, im = c.read()
        if not ok: return V
        V.append(im)


D, arm, prefix = sys.argv[1] + "/", sys.argv[3], sys.argv[4]
for name in sys.argv[2].split(","):
    z = np.load(W + f"runs/{prefix}{name}/raw.npz"); made, filmed = read(D + f"{name}_{arm}.mp4"), read(D + name + ".mp4"); n = min(len(made), len(filmed), len(z["mats"]))
    V = occluders.keep(made[:n], filmed[:n], z["mats"][:n], (z["faces"].shape[2], z["faces"].shape[1])); h, w = V[0].shape[:2]
    e = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-r", "25", "-i", "-", "-i", D + name + ".wav", "-shortest", "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", D + f"{name}_{arm}_keep.mp4"], stdin=subprocess.PIPE)
    for im in V: e.stdin.write(im.tobytes())
    e.stdin.close(); e.wait(); print("RESULT kept", name, flush=True)

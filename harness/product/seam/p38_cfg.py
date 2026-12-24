"""P38: LatentSync job list for the new windows.  p38_cfg.py OUT.json ID...   Cuts picture and sound to exactly the frames MuseTalk made, from the window's own start; runs `new` and `ls` of a clip one after the other."""
import json, subprocess, sys
import cv2, numpy as np
W = "C:/Users/anaim/ai-video-work/"; FF = "C:/Users/anaim/anaconda3/envs/musetalk/Library/bin/ffmpeg.exe"; base = json.load(open(W + "p31/p36c.json"))[2]; o = []
base = {k: v for k, v in base.items() if k not in ("name", "video", "audio", "init", "ref_map", "strength", "lips_npz", "lips_part", "lips_grow")}
for i in sys.argv[2:]:
  try:
    z = np.load(W + f"seam/dump/{i}.npz"); S, n = int(z["start"]), len(z["res"]); L = z["real_lm"].astype(float)[:, 48:68]; v, a, d = W + f"p32/in/{i}.mp4", W + f"p32/in/{i}.wav", W + f"p34/draft_{i}.mp4"
    subprocess.run([FF, "-y", "-v", "error", "-i", str(z["video"]), "-vf", f"trim=start_frame={S}:end_frame={S + n},setpts=PTS-STARTPTS", "-an", "-r", "25", "-c:v", "libx264", "-crf", "8", "-pix_fmt", "yuv420p", "-threads", "4", v], check=True)
    subprocess.run([FF, "-y", "-v", "error", "-i", W + f"seam/dump/{i}.wav", "-t", str(n / 25), "-ar", "16000", "-ac", "1", a], check=True)
    c, s, q = cv2.VideoCapture(v), cv2.VideoCapture(str(z["video"])), cv2.VideoCapture(d); assert int(c.get(7)) == int(q.get(7)) == n, (i, n, c.get(7), q.get(7)); [s.grab() for _ in range(S)]
    f, g = c.read()[1], s.read()[1]; assert np.abs(f.astype(float) - g).mean() < 3, ("wrong window", i)
    gap = np.linalg.norm(L[:, 13:16] - L[:, [19, 18, 17]], axis=2).mean(1) / np.linalg.norm(L[:, 0] - L[:, 6], axis=1); ok = np.where(gap <= np.quantile(gap, .2))[0]; b = dict(base, video=v, audio=a, ref_map=[int(ok[np.argmin(abs(ok - k))]) for k in range(n)], skip_done=True)
    o += [dict(b, name=f"p38_new_{i}", init=d, strength=.55, lips_npz=W + f"seam/dump/{i}.npz", lips_part="inner", lips_grow=10), dict(b, name=f"p38_ls_{i}")]; print(i, "start", S, "frames", n)
  except Exception as e: print("SKIPPED", i, repr(e)[:200])   # one bad window must not stop a night
json.dump(o, open(sys.argv[1], "w")); print(len(o), "runs")

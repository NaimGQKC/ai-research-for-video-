"""P38: cut the 20 new windows (4 people, 5 each, 80 frames at 25 fps) into one video per person, plus own-voice sound; writes items and jobs lists.  p38_build.py FACE..."""
import json, os, subprocess, sys
import cv2
W = "C:/Users/anaim/ai-video-work/"; FF = "C:/Users/anaim/anaconda3/envs/musetalk/Library/bin/ffmpeg.exe"; O = W + "p38/"; os.makedirs(O + "in", exist_ok=True)
for f in sys.argv[1:]:
    J = json.loads(open(W + f"p38_{f}.txt").read().strip().splitlines()[-1]); src = W + ("testset/train_raw/steve.webm" if f == "presenter" else f"faces/{f}/{f}.webm")
    if f == "en_kendra": J["voices"][2] = 187.0   # was 5.0: opening seconds, may be music
    if f == "en_omar": J["voices"][2] = 181.0      # was 93.5: heard in the 45 s rehearsal
    if f == "en_william": J["voices"][1] = 132.0   # was 11.5: used in an older test
    parts = []
    for j, (w, t) in enumerate(zip(J["windows"], J["voices"])):
        q = O + f"in/part_{f}_{j}.mp4"; subprocess.run([FF, "-y", "-v", "error", "-ss", str(w[0]), "-i", src, "-an", "-vf", "fps=25", "-frames:v", "80", "-c:v", "libx264", "-crf", "6", "-pix_fmt", "yuv420p", "-threads", "3", q], check=True); assert int(cv2.VideoCapture(q).get(7)) == 80; parts.append(q)
        subprocess.run([FF, "-y", "-v", "error", "-ss", str(t), "-t", "3.0", "-i", src, "-vn", "-ar", "16000", "-ac", "1", O + f"in/voice_{f}_{j}.wav"], check=True)
    lst = O + f"in/list_{f}.txt"; open(lst, "w").write("".join(f"file '{p}'\n" for p in parts)); v = O + f"in/{f}.mp4"; subprocess.run([FF, "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", v], check=True); assert int(cv2.VideoCapture(v).get(7)) == 80 * len(parts)
    it = O + f"items_{f}.tsv"; open(it, "w").write("id\twav\tstart\n" + "".join(f"n38_{f}_{j}\t{O}in/voice_{f}_{j}.wav\t{80 * j}\n" for j in range(len(parts))))
    open(O + f"jobs_{f}.tsv", "w").write("id\tvideo\titems\n" + "".join(f"n38_{f}_{j}\t{v}\t{it}\n" for j in range(len(parts)))); print("BUILT", f, J["windows"], J["voices"])

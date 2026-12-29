"""Does one pass hold up on other lines?  (doc 103)  Each clip: A against B, one is today's (4 passes, today's paste), one is one pass + narrow paste + steadied lip colour.
  python pairs.py draw      (musetalk python, ffmpeg on the PATH; one graphics card job at a time)
  python pairs.py show      one video: pair 1, 2, 3, each A then B, order hidden"""
import os, sys, json, subprocess, random
import ladder
W = ladder.W; OUT = W + "pairs/"
CLIPS = dict(bread="videos/my-grandma-never-measured-anyt-39917/", jordan="videos/jordan-s-house-4ce3e/", spain="social/v21es/")   # two English lines, one Spanish (Spain)


def use(tag):
    ladder.SRC = W + CLIPS[tag]; ladder.D = OUT + tag + "/"; os.makedirs(ladder.D, exist_ok=True)


def draw():
    for tag in CLIPS:
        use(tag); [ladder.draw(f"{tag}_{r}") for r in ("big4", "big1")]
        subprocess.run([sys.executable, "-u", ladder.R + "harness/eval/lip_colour.py", "steady", f"{tag}_big1"], cwd=W + "MuseTalk", env=dict(os.environ, PYTHONPATH=W + "MuseTalk", PYTHONUTF8="1", LADDER_D=ladder.D, LADDER_SRC=ladder.SRC), check=True)


def show(seconds=6):
    parts = []; key = {}
    for i, tag in enumerate(CLIPS, 1):
        use(tag); ladder.sound()
        two = [("today", f"{tag}_big4/all_face.mp4"), ("one pass", f"{tag}_big1s/narrow_face.mp4")]; random.shuffle(two)
        for L, (what, f) in zip("AB", two):
            out = OUT + f"seg_{i}{L}.mp4"; parts.append(out); key[f"{i}{L}"] = what
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", ladder.D + f, "-i", ladder.D + "voice48.wav", "-map", "0:v", "-map", "1:a", "-t", str(seconds),
                            "-vf", f"scale=720:-2,drawtext=fontfile='C\\:/Windows/Fonts/arialbd.ttf':text='{i}{L}':fontsize=110:fontcolor=white:box=1:boxcolor=black@0.6:boxborderw=24:x=40:y=40",
                            "-r", "25", "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-ar", "48000", out], check=True)
    open(OUT + "list.txt", "w").write("".join(f"file '{p}'\n" for p in parts))
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", OUT + "list.txt", "-c", "copy", "-movflags", "+faststart", OUT + "pairs.mp4"], check=True)
    json.dump(key, open(OUT + "KEY_private.json", "w")); print(OUT + "pairs.mp4")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True); draw() if sys.argv[1] == "draw" else show()

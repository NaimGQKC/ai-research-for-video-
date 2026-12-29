"""Where things are on this computer; every other file of the tool asks here.   Python:  tv_paths.py  prints them and says what is missing
Defaults: this repository, ~/ai-video-work and two conda environments under ~/anaconda3.  To change one, set the environment variable with its name, or write it in talking-video.json next to README.md: {"TV_WORK": "D:/video"}"""
import json, os, shutil
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace("\\", "/") + "/"
_f = REPO + "talking-video.json"; _own = json.load(open(_f, encoding="utf-8")) if os.path.exists(_f) else {}
def _get(name, default): return os.path.expanduser(os.environ.get(name) or _own.get(name) or default).replace("\\", "/")
WORK = _get("TV_WORK", "~/ai-video-work").rstrip("/") + "/"   # models, people, videos: nothing in here belongs in the repository
PY = _get("TV_PY", "~/anaconda3/envs/musetalk/python.exe")   # script, choice of footage, pasting, edit, pitch measure.  One folder for both fails: librosa 0.10.1 there needs pkg_resources (doc 103)
LIPS_PY = _get("TV_LIPS_PY", "~/anaconda3/envs/latentsync16/python.exe")   # voice and lips
FFMPEG = _get("TV_FFMPEG", "~/anaconda3/envs/musetalk/Library/bin/ffmpeg.exe")
HF = _get("TV_HF", "~/.cache/huggingface/hub").rstrip("/") + "/"
if __name__ == "__main__":
    for k in ("REPO", "WORK", "PY", "LIPS_PY", "FFMPEG", "HF"): v = globals()[k]; print(f"{k:8} {'ok     ' if os.path.exists(v) else 'MISSING'} {v}")
    print(f"{'node':8} {'ok     ' if shutil.which('node') else 'MISSING'} {shutil.which('node') or 'needed for the drawings and captions'}")

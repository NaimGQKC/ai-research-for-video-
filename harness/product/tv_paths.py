"""Where things are on this computer; every other file of the tool asks here.   Python:  tv_paths.py  prints them and says what is missing
Defaults: this repository, ~/ai-video-work and two conda environments under ~/anaconda3.  To change one, set the environment variable with its name, or write it in talking-video.json next to README.md: {"TV_WORK": "D:/video"}"""
import json, os, shutil, subprocess
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace("\\", "/") + "/"
_f = REPO + "talking-video.json"; _own = json.load(open(_f, encoding="utf-8")) if os.path.exists(_f) else {}
def _get(name, default): return os.path.expanduser(os.environ.get(name) or _own.get(name) or default).replace("\\", "/")
WORK = _get("TV_WORK", "~/ai-video-work").rstrip("/") + "/"   # models, people, videos: nothing in here belongs in the repository
PY = _get("TV_PY", "~/anaconda3/envs/musetalk/python.exe")   # script, choice of footage, pasting, edit, pitch measure.  One folder for both fails: librosa 0.10.1 there needs pkg_resources (doc 103)
LIPS_PY = _get("TV_LIPS_PY", "~/anaconda3/envs/latentsync16/python.exe")   # voice and lips
FFMPEG = _get("TV_FFMPEG", "~/anaconda3/envs/musetalk/Library/bin/ffmpeg.exe")
HF = _get("TV_HF", "~/.cache/huggingface/hub").rstrip("/") + "/"
def card_gb():
    """Memory of the best NVIDIA graphics card in GB, 0 = none.  TV_CARD_GB=0 pretends there is none."""
    if os.environ.get("TV_CARD_GB"): return float(os.environ["TV_CARD_GB"])
    try: r = subprocess.run(["nvidia-smi", "--query-gpu=memory.total", "--format=csv,noheader,nounits"], capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=20, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)); return max([float(x) / 1024 for x in r.stdout.split() if x.replace(".", "").isdigit()] or [0]) if not r.returncode else 0.
    except (OSError, subprocess.TimeoutExpired): return 0.
def no_card():
    """True: make the video on the processor alone.  Sets LS_CPU, which every step reads.  LS_CPU=1 or 0 in the environment decides; otherwise a card with less than 5.5 GB counts as none (the whole chain has used up to 4.5 GB)."""
    v = os.environ.get("LS_CPU")
    if v is None: v = "0" if card_gb() >= 5.5 else "1"
    if v in ("", "0"): os.environ.pop("LS_CPU", None); return False
    os.environ["LS_CPU"] = "1"; return True
if __name__ == "__main__":
    for k in ("REPO", "WORK", "PY", "LIPS_PY", "FFMPEG", "HF"): v = globals()[k]; print(f"{k:8} {'ok     ' if os.path.exists(v) else 'MISSING'} {v}")
    print(f"{'node':8} {'ok     ' if shutil.which('node') else 'MISSING'} {shutil.which('node') or 'needed for the drawings and captions'}"); g = card_gb(); print(f"{'card':8} {g:.0f} GB, " + ("makes videos on the processor alone: slow, best overnight" if no_card() else "makes videos on the graphics card"))

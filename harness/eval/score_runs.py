"""Score finished runs on every metric and append ONE row per run to results/ledger.csv (the master table).
Usage (syncnet env, ffmpeg on PATH):  python score_runs.py RUN_NAME [RUN_NAME ...]
RUN_NAME is a folder in %USERPROFILE%/ai-video-work/runs, ending in _sNN_xx (sentence id + language), e.g. ls15_steps5_s02_en.
Columns: seconds / peak VRAM come from runs/results.csv (written by run_musetalk.ps1 / run_latentsync.ps1).
Quality: SyncNet LSE-D/LSE-C, closure_depth, art_p90 (closure_metric.py), and sharpness of mouth/chin/eye boxes vs the real source
(patch_check idea: mouth/chin sharpness relative to eyes tells how much the lower face is softened). Source = testset/face.mp4 only."""
import csv, os, pathlib, re, subprocess, sys, tempfile
import cv2, numpy as np
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
import closure_metric as cm

W = pathlib.Path(os.environ["USERPROFILE"]) / "ai-video-work"
REPO = HERE.parent.parent
LEDGER = REPO / "results" / "ledger.csv"
COLS = ["run", "idea", "config", "lang", "seconds", "peak_vram_mib", "lse_d", "lse_c", "closure_depth", "art_p90",
        "sharp_eyes", "sharp_mouth", "sharp_chin", "chin_vs_eyes", "frames"]
BOX = {"eyes": (400, 560, 150, 190), "mouth": (430, 540, 235, 300), "chin": (430, 540, 300, 360)}


def frames(p, n=400):
    c = cv2.VideoCapture(str(p)); out = []
    while len(out) < n:
        ok, f = c.read()
        if not ok: break
        out.append(f)
    return out


def sharp(f, b):
    x0, x1, y0, y1 = b
    return cv2.Laplacian(cv2.cvtColor(f[y0:y1, x0:x1], cv2.COLOR_BGR2GRAY), cv2.CV_64F).var()


def find_video(name):
    d = W / "runs" / name
    for pat in ("out.mp4", "v15/*.mp4", "*.mp4"):
        m = sorted(d.glob(pat))
        if m: return m[0]
    return None


def runlog(name):
    """Last successful row for this run in runs/results.csv. Tolerant: older rows have commas inside the mode label,
    so take name = first field, exit/seconds/peak = last three, mode = everything between."""
    best = {}
    for line in open(W / "runs" / "results.csv", encoding="utf-8-sig"):
        f = line.strip().split(",")
        if len(f) >= 5 and f[0] == name and f[-3] == "0":
            best = {"name": name, "mode": ";".join(f[1:-3]), "exit_code": "0", "seconds": f[-2], "peak_vram_mib": f[-1]}
    return best


def sentence(id_):
    for r in csv.DictReader(open(REPO / "harness" / "testset" / "sentences.tsv", encoding="utf-8"), delimiter="\t"):
        if r["id"] == id_: return r["text"]


def refill():
    """Fill blank config/seconds/peak columns in the ledger from runs/results.csv."""
    rows = list(csv.DictReader(open(LEDGER)))
    for r in rows:
        if not r["seconds"]:
            rl = runlog(r["run"])
            if rl: r["config"], r["seconds"], r["peak_vram_mib"] = rl["mode"], rl["seconds"], rl["peak_vram_mib"]
    with open(LEDGER, "w", newline="") as f:
        w = csv.DictWriter(f, COLS); w.writeheader(); w.writerows(rows)
    print("refilled; blanks left:", sum(1 for r in rows if not r["seconds"]))


def main(names):
    if names == ["--refill"]: return refill()
    done = set()
    if LEDGER.exists(): done = {r["run"] for r in csv.DictReader(open(LEDGER))}
    new = not LEDGER.exists()
    src = frames(W / "testset" / "face.mp4")
    for name in names:
        if name in done: print("skip (already in ledger):", name); continue
        m = re.search(r"_s(\d\d)_(en|es)$", name)
        v = find_video(name)
        if not m or v is None: print("cannot score:", name); continue
        sid, lang = m.groups()
        rl = runlog(name)
        with tempfile.TemporaryDirectory() as td:
            out = pathlib.Path(td) / "s.csv"
            subprocess.run([sys.executable, str(HERE / "score_sync.py"), str(W / "syncnet_python"), str(out), str(v)],
                           capture_output=True, text=True)
            sy = list(csv.DictReader(open(out)))[0] if out.exists() else {}
        c = cm.evaluate(v, sentence(sid), lang)
        g = frames(v); n = min(len(g), len(src))
        rat = {k: float(np.mean([sharp(g[i], b) / max(sharp(src[i], b), 1e-6) for i in range(n)])) for k, b in BOX.items()}
        idea = re.sub(r"_s\d\d_(en|es)$", "", name)
        row = {"run": name, "idea": idea, "config": rl.get("mode", ""), "lang": lang, "seconds": rl.get("seconds", ""),
               "peak_vram_mib": rl.get("peak_vram_mib", ""), "lse_d": sy.get("lse_d", ""), "lse_c": sy.get("lse_c", ""),
               "closure_depth": round(c.get("closure_depth", float("nan")), 3), "art_p90": round(c.get("art_p90", float("nan")), 3),
               "sharp_eyes": round(rat["eyes"], 2), "sharp_mouth": round(rat["mouth"], 2), "sharp_chin": round(rat["chin"], 2),
               "chin_vs_eyes": round(rat["chin"] / rat["eyes"], 2), "frames": n}
        with open(LEDGER, "a", newline="") as f:
            w = csv.DictWriter(f, COLS)
            if new: w.writeheader(); new = False
            w.writerow(row)
        print(row, flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])

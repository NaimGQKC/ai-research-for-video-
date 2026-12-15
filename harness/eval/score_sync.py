"""Score lip-sync (SyncNet LSE-D / LSE-C) for videos, using the official joonson/syncnet_python repo.
LSE-D = min audio-video distance (LOWER is better; ~6-7 is good for real video).
LSE-C = confidence (HIGHER is better; ~7-9 for real video).
Usage: python score_sync.py SYNCNET_DIR OUT_CSV video1.mp4 [video2.mp4 ...]
Run it with the python of an env that has syncnet's deps (CPU is fine)."""
import csv, os, re, subprocess, sys, tempfile, shutil, pathlib
sn, out_csv, vids = pathlib.Path(sys.argv[1]), sys.argv[2], sys.argv[3:]
rows = []
for v in vids:
    v = pathlib.Path(v).resolve(); ref = "clip"
    d = tempfile.mkdtemp(prefix="sync_")
    try:
        # min_track 50 (2 s) because our clips are only 3-5 s long (default 100 frames would drop them)
        p = subprocess.run([sys.executable, "run_pipeline.py", "--videofile", str(v), "--reference", ref, "--data_dir", d,
                            "--min_track", "50", "--min_face_size", "60"], cwd=sn, capture_output=True, text=True)
        s = subprocess.run([sys.executable, "run_syncnet.py", "--videofile", str(v), "--reference", ref, "--data_dir", d],
                           cwd=sn, capture_output=True, text=True)
        txt = s.stdout + s.stderr
        g = lambda k: (re.findall(k + r":\s*(-?[\d.]+)", txt) or [""])[-1]
        rows.append([v.parent.parent.name if v.parent.name == "v15" else v.parent.name, v.name, g("AV offset"), g("Min dist"), g("Confidence")])
    finally:
        shutil.rmtree(d, ignore_errors=True)
    print(rows[-1], flush=True)
with open(out_csv, "w", newline="") as f:
    w = csv.writer(f); w.writerow(["run", "file", "av_offset", "lse_d", "lse_c"]); w.writerows(rows)

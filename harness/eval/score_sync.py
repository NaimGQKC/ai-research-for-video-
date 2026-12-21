"""Score lip-sync (SyncNet LSE-D / LSE-C) for videos, using the official joonson/syncnet_python repo.
LSE-D = min audio-video distance (LOWER is better; ~6-7 is good for real video).
LSE-C = confidence (HIGHER is better; ~7-9 for real video).
Usage: python score_sync.py SYNCNET_DIR OUT_CSV video1.mp4 [video2.mp4 ...]
Run it with the python of an env that has syncnet's deps (CPU is fine)."""
import csv, os, re, subprocess, sys, tempfile, shutil, pathlib, concurrent.futures
sn, out_csv, vids = pathlib.Path(sys.argv[1]), sys.argv[2], sys.argv[3:]
# Each video is independent (own temp dir), so score several at once; CPU threads are split between workers. Order of rows is preserved.
WORKERS = int(os.environ.get("SYNC_WORKERS", "3"))
env = dict(os.environ, OMP_NUM_THREADS=str(max(1, (os.cpu_count() or 8) // (2 * WORKERS))), MKL_NUM_THREADS=str(max(1, (os.cpu_count() or 8) // (2 * WORKERS))))
def score(v):
    v = pathlib.Path(v).resolve(); ref = "clip"
    d = tempfile.mkdtemp(prefix="sync_")
    try:
        # min_track 50 (2 s) because our clips are only 3-5 s long (default 100 frames would drop them)
        p = subprocess.run([sys.executable, "run_pipeline.py", "--videofile", str(v), "--reference", ref, "--data_dir", d,
                            "--min_track", "50", "--min_face_size", "60"], cwd=sn, capture_output=True, text=True, env=env)
        s = subprocess.run([sys.executable, "run_syncnet.py", "--videofile", str(v), "--reference", ref, "--data_dir", d],
                           cwd=sn, capture_output=True, text=True, env=env)
        txt = s.stdout + s.stderr
        g = lambda k: (re.findall(k + r":\s*(-?[\d.]+)", txt) or [""])[-1]
        return [v.parent.parent.name if v.parent.name == "v15" else v.parent.name, v.name, g("AV offset"), g("Min dist"), g("Confidence")]
    finally:
        shutil.rmtree(d, ignore_errors=True)
with concurrent.futures.ThreadPoolExecutor(WORKERS) as ex:
    rows = []
    for row in ex.map(score, vids):
        rows.append(row); print(row, flush=True)
with open(out_csv, "w", newline="") as f:
    w = csv.writer(f); w.writerow(["run", "file", "av_offset", "lse_d", "lse_c"]); w.writerows(rows)

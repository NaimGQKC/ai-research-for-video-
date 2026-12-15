"""Lip-closure + articulation metrics for lip-synced videos (what SyncNet LSE-D/C does not see).

For each clip we need the video (with the audio muxed in) and the exact script text.
 1. Force-align the script to the audio (torchaudio MMS_FA, multilingual) -> time of every letter.
 2. Track the inner-lip gap per video frame (MediaPipe FaceMesh): gap = |lip13 - lip14| / mouth width.
 3. Report:
    closure_rate   share of bilabial letters (p, b, m; plus v in Spanish) where the gap drops below CLOSE_T
                   inside +-WIN seconds of the letter (WIN absorbs small audio/video offset).
    closure_depth  mean over bilabial letters of (min gap in window) / (median gap over speech). 0 = fully shut.
    art_p90        90th percentile of the gap over speech frames = how wide the mouth really opens (articulation).
    env_corr       best Pearson correlation (+-0.12 s lag) between the gap and the audio loudness envelope.
Real speech should show: high closure_rate, small closure_depth, art_p90 comparable to natural speakers, env_corr clearly > 0.
Caveats: letter-based (not phoneme-based) so English silent/odd letters add noise; thresholds are first guesses
(CLOSE_T) and must be calibrated on real speech video WITH audio, which we do not have yet.

Usage:
  python closure_metric.py OUT.csv --text "script" --lang es video.mp4 [video2.mp4 ...]
  python closure_metric.py OUT.csv --sentences sentences.tsv --template "runs/mt15_s{id}_{lang}/v15/face_s{id}_{lang}.mp4"
  python closure_metric.py OUT.csv --gap-only video.mp4     # only the gap distribution (no script), e.g. for a source clip
Needs ffmpeg on PATH. Run with an env that has torch, torchaudio, mediapipe, opencv, numpy.
"""
import argparse, csv, json, math, pathlib, subprocess, sys, tempfile, unicodedata
import cv2, numpy as np, torch, torchaudio
import torchaudio.functional as AF

CLOSE_T = 0.05     # gap/mouth-width below this counts as lips closed (first guess)
WIN = 0.08         # seconds either side of a bilabial letter
BIL = {"en": set("pbm"), "es": set("pbmv")}


def norm_text(t):
    t = unicodedata.normalize("NFKD", t.lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    words = ["".join(ch for ch in w if ch.isalpha() and ch.isascii() or ch == "'") for w in t.split()]
    return [w for w in words if w]


def load_audio(video):
    with tempfile.TemporaryDirectory() as d:
        wav = pathlib.Path(d) / "a.wav"
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(video), "-ar", "16000", "-ac", "1", str(wav)], check=True)
        from scipy.io import wavfile
        sr, x = wavfile.read(str(wav))
    x = x.astype(np.float32) / (32768.0 if x.dtype == np.int16 else 1.0)
    return torch.from_numpy(x)[None], sr


_FA = {}
def aligner():
    if not _FA:
        b = torchaudio.pipelines.MMS_FA
        _FA.update(bundle=b, model=b.get_model(), dict=b.get_dict())
    return _FA


def letter_times(wave, sr, words):
    fa = aligner()
    with torch.inference_mode():
        emis, _ = fa["model"](wave)
    chars = [c for w in words for c in w]
    targets = torch.tensor([[fa["dict"][c] for c in chars]], dtype=torch.int32)
    ali, sc = AF.forced_align(emis, targets, blank=0)
    spans = AF.merge_tokens(ali[0], sc[0].exp())
    assert len(spans) == len(chars), f"aligner gave {len(spans)} spans for {len(chars)} letters"
    sec = wave.shape[1] / sr / emis.shape[1]
    return [(c, s.start * sec, s.end * sec) for c, s in zip(chars, spans)]


def lip_gap(video):
    import mediapipe as mp
    cap = cv2.VideoCapture(str(video)); fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
    fm = mp.solutions.face_mesh.FaceMesh(static_image_mode=False, max_num_faces=1, refine_landmarks=False,
                                         min_detection_confidence=0.5, min_tracking_confidence=0.5)
    gaps = []
    while True:
        ok, fr = cap.read()
        if not ok: break
        h, w = fr.shape[:2]
        r = fm.process(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB))
        if not r.multi_face_landmarks: gaps.append(np.nan); continue
        L = r.multi_face_landmarks[0].landmark
        p = lambda i: np.array([L[i].x * w, L[i].y * h])
        gaps.append(np.linalg.norm(p(13) - p(14)) / max(np.linalg.norm(p(61) - p(291)), 1e-6))
    return np.array(gaps), fps


def envelope(wave, sr, fps, n):
    x = wave[0].numpy(); hop = int(sr / fps)
    e = np.array([np.sqrt(np.mean(x[i * hop:(i + 1) * hop] ** 2) + 1e-12) if i * hop < len(x) else 0 for i in range(n)])
    return np.log(e + 1e-4)


def best_corr(gap, env, fps, max_lag=0.12):
    ok = ~np.isnan(gap); best = float("nan")
    for lag in range(-int(max_lag * fps), int(max_lag * fps) + 1):
        a, b = (gap[lag:], env[:len(env) - lag]) if lag >= 0 else (gap[:lag], env[-lag:])
        m = ~np.isnan(a)
        if m.sum() > 10 and np.std(a[m]) > 0 and np.std(b[m]) > 0:
            c = np.corrcoef(a[m], b[m])[0, 1]
            if math.isnan(best) or c > best: best = c
    return best


def evaluate(video, text=None, lang="en"):
    gap, fps = lip_gap(video)
    out = {"video": str(video), "frames": len(gap), "face_found": float(np.mean(~np.isnan(gap)))}
    if text is None:
        v = gap[~np.isnan(gap)]
        out.update(art_p90=float(np.percentile(v, 90)), art_med=float(np.median(v)), closed_frac=float(np.mean(v < CLOSE_T)))
        return out
    wave, sr = load_audio(video)
    lt = letter_times(wave, sr, norm_text(text))
    t = np.arange(len(gap)) / fps
    speech = np.zeros(len(gap), bool)
    for _, a, b in lt: speech |= (t >= a) & (t <= b)
    sp = gap[speech & ~np.isnan(gap)]
    med = float(np.median(sp)) if len(sp) else float("nan")
    events = []
    for c, a, b in lt:
        if c in BIL[lang]:
            m = (t >= (a + b) / 2 - WIN) & (t <= (a + b) / 2 + WIN) & ~np.isnan(gap)
            if m.any(): events.append((c, float(gap[m].min())))
    mins = np.array([e[1] for e in events]) if events else np.array([])
    env = envelope(wave, sr, fps, len(gap))
    out.update(n_bilabial=len(events), closure_rate=float(np.mean(mins < CLOSE_T)) if len(mins) else float("nan"),
               closure_depth=float(np.mean(mins) / med) if len(mins) and med > 0 else float("nan"),
               art_p90=float(np.percentile(sp, 90)) if len(sp) else float("nan"), art_med=med,
               env_corr=float(best_corr(gap, env, fps)))
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("out_csv"); ap.add_argument("videos", nargs="*")
    ap.add_argument("--text"); ap.add_argument("--lang", default="en")
    ap.add_argument("--sentences"); ap.add_argument("--template")
    ap.add_argument("--gap-only", action="store_true")
    a = ap.parse_intermixed_args()
    jobs = []
    if a.sentences:
        for r in csv.DictReader(open(a.sentences, encoding="utf-8"), delimiter="\t"):
            jobs.append((a.template.format(id=r["id"], lang=r["lang"]), r["text"], r["lang"]))
    else:
        jobs = [(v, None if a.gap_only else a.text, a.lang) for v in a.videos]
    rows = []
    for v, txt, lg in jobs:
        try: r = evaluate(v, txt, lg)
        except Exception as ex: r = {"video": v, "error": repr(ex)}
        rows.append(r); print(json.dumps({k: (round(x, 3) if isinstance(x, float) else x) for k, x in r.items()}), flush=True)
    keys = sorted({k for r in rows for k in r}, key=lambda k: (k != "video", k))
    with open(a.out_csv, "w", newline="") as f:
        w = csv.DictWriter(f, keys); w.writeheader(); w.writerows(rows)

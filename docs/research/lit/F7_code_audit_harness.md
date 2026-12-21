# F7 - Adversarial code audit of the P13/P14/P15/P16 harness (2026-12-21, ~20:50)

Scope: tight_batch.py, tight_shift.py, tight_fast.py, p13/p14_p15/p16 analyzers, p16_windows.py, score_sync.py, run_p13/p14_p15/p16.sh (run_p17.sh only where it interacts). Nothing was edited, killed or run on the GPU. "Run" below = CPU-only Python on existing caches/CSVs, or a harmless shell test. Tags: [R] verified by reading, [X] verified by running.

State seen: P16 generation finished 20:38, scoring in progress (CPU only: syncnet env is torch 2.14.1+cpu [X]). During the audit the other session edited tight_batch.py (per-row `start` column, 20:47), rewrote run_p14_p15.sh to wait for "P17 ALL DONE", and started run_p17.sh. I audited the current versions.

## 1. Verdicts

| Script | Verdict |
|---|---|
| harness/product/tight_batch.py | OK for queued runs (add asserts, see B1) |
| harness/product/tight_shift.py | P14 sample/advance: OK. P15 mode arm: FIX BEFORE RUN (B3) |
| harness/product/tight_fast.py | OK for demos; not evidence-grade (ping-pong loop, B1, B8) |
| harness/eval/p13_analyze.py | OK (rule a is redundant, rule b chin-only, see B9) |
| harness/eval/p14_p15_analyze.py | INVALID as written: crashes on the first face, no rule code (B2) |
| harness/eval/p16_analyze.py | FIX BEFORE RUN (pairing, missing Spearman, B5) |
| harness/eval/p16_windows.py | OK, but "jaw motion" is mostly head motion (B6) |
| harness/eval/score_sync.py | OK with caveats (B7) |
| run_p13.sh / run_p16.sh | OK |
| run_p14_p15.sh | OK now (LF, waits for P17). Was a collision before the 20:47 relaunch (B4) |

## 2. Findings, most serious first

### B2. p14_p15_analyze.py cannot run (INVALID) - [R]
- `FACES` has `stock` first (line 7). run_p14_p15.sh generates and scores only `driver`. First loop iteration opens `results/round3/p14_sync_stock_sample_adv0.csv`, which will never exist, so the script raises FileNotFoundError before writing `p14_p15_summary.json`. Nothing is computed for the driver either.
- Doc 19 says "ONE presenter only" and, in the same paragraph, "passes if on BOTH faces". Doc 20 says two faces. With one face that rule cannot be evaluated as written. `stock` is frames 0-249 of `driver` (E6), so it is a repeat, not a second face. Amend the docs now (before the data exist) to "one presenter".
- Rules are not coded, so the verdict is left to eyeballing (forking-paths risk):
  - P14 (a): share offset 0 >= 0.6 and mean offset moves ~ -1; (b) LSE-C diff CI. Only raw numbers are printed.
  - P15 (b): "lower by >= 5 %" is relative, the code prints an absolute difference of ratios (`mode_minus_sample`).
  - P15 (c): 90th percentile lip opening >= 0.9 x sample is computed nowhere.
- Missing clips give a silent NaN: `cv2.VideoCapture` on a missing path returns no frames, `mouth_change` returns nan with a warning.
- What does work (verified): the landmark cache key. Recomputing md5(abspath|size|mtime) for en_driver gives `6ee4116a7c49` and `cache_6ee4116a7c49.pt` exists [X]; tight_shift default `--work` is the same `w_batch` dir [R]. The sid regex `^.*?_adv\d+_` returns the right ids for `sample_adv0_enre10hb.mp4`, `mode_adv0_...` [X]. CSV names `p14_sync_{face}_{arm}.csv` match what the shell script writes [R].

### B3. P15 "mode" arm recomputes landmarks, so it is not a one-factor change - [R], magnitude [X proxy]
tight_shift.py:36 uses a separate cache `cache_{key}_mode.pt`. When absent, the whole branch (lines 40-51) reruns DWPose and the face detector on all 377 frames, and saves new `coords` and `real_lm`. The sample arm uses the P13 cache from 18:37. Any 1-px change in a box changes the 256-px crop (so latents, generated mouth and the paste). Proxy: comparing the stock cache with the driver cache for the same 250 frames (two encodes at 54 dB PSNR, not the same bytes) gives 11 % of boxes differing, max 10 px, mean mouth-landmark shift 0.32 px [X]. Same-input GPU nondeterminism will be smaller but is unmeasured. This leaks into exactly the P15 metric (frame-to-frame mouth change) and LSE-C.
Also: the sample cache holds ONE noise draw per frame, reused by all sentences. So P15 compares one noise realisation to the mode, which is fine for a paired test but should be stated.
Patch (tight_shift.py, replace lines 37-51):
```python
sample_cpath = os.path.join(a.work, f"cache_{key}.pt")
if os.path.exists(cpath):
    C = torch.load(cpath, weights_only=False); coords, real_lm, lat = C["coords"], C["real_lm"], C["lat"]
elif a.latent == "mode" and os.path.exists(sample_cpath):      # reuse geometry, re-encode latents only
    C0 = torch.load(sample_cpath, weights_only=False); coords, real_lm = C0["coords"], C0["real_lm"]
    assert all(tuple(c) != tuple(coord_placeholder) for c in coords)
    lat = []
    for bb, fr in zip(coords, frames):
        x1, y1, x2, y2 = bb; y2 = min(y2 + 10, fr.shape[0]); lat.append(vae.get_latents_for_unet(cv2.resize(fr[y1:y2, x1:x2], (256, 256), interpolation=cv2.INTER_LANCZOS4)))
    torch.save({"coords": coords, "real_lm": real_lm, "lat": lat}, cpath)
else:
    ...existing code...
```
The monkeypatch itself is correct [R]: `vae` is the wrapper object, `get_latents_for_unet` calls `self.encode_latents`, an instance attribute shadows the method and is called with `(image)` only; `vae.vae.dtype` is half after the earlier `.half()`; `.mode()` and `scaling_factor` match the original.

### B1. Index alignment (a): latent list drops frames, nothing asserts - [R]; actual impact none [X]
tight_batch.py:43-45, tight_shift.py:48-50, tight_fast.py:54-56 skip `lat` for placeholder frames while `frames/coords/real_lm` keep them. With `--start S`, `lat[S:S+n]` and `coords[S+i]` shift apart as soon as ANY placeholder precedes S+n; if the placeholder is before the window the crash on `(0,0,0,0)` never triggers, so output is silently wrong (mouth latent from another frame). `--freeze k` is hit too (`lat[k]` is not frame k).
Checked on the real caches [X]: en_driver 377 frames/377 coords/377 landmarks/377 latents, zero placeholders; stock 250/250/250/250, zero. So P13/P16/(P14 sample) are NOT affected. Not yet checked: en_real, es_driver (378 frames), es_real used by P17: they get new caches on first use.
Fix, right after the cache is built or loaded in all three scripts:
```python
assert len(lat) == len(frames) == len(coords) == len(real_lm), f"alignment: lat {len(lat)} frames {len(frames)} (face-less frames)"
```
Also `bb == coord_placeholder` is a tuple compare; if the detector fallback `bb` were an ndarray it raises "ambiguous truth value" (rare, loud).

### P16 early reading (not a code bug, but affects what to expect) - [X]
From the CSVs already written (same 10 sentences): gap (official - m7 LSE-C) in window w172 (LOWEST jaw energy) = 1.39 (sd 0.43), while the P13 driver run, which is frames 0-74 = window w0 (HIGHEST energy), gives 1.14 (sd 0.28) on the same 10 ids. The hypothesis predicts the opposite order. Only 1 of 5 windows is in; frozen decides. Paired sd is small, so rule (b) is well powered if the true frozen-vs-w0 difference is >= 1.0 (power 0.8-0.98 at sd 0.5-1.1); weak at 0.7 (~0.5) [X, simulation].

### B5. p16_analyze.py - [R]
- Line 22: `gaps["w0"][:n] - gaps["frozen"][:n]` pairs by position in two independently built, sorted `ids` lists. If one clip fails SyncNet in any arm of any one window (the filter at line 17 is per window), the lists differ in length and the subtraction silently pairs the wrong sentences and truncates. Today all windows have the same 10 ids, so it is correct, but the failure is silent. Patch:
```python
def gapdict(w):
    d = {a: load(w, a) for a in ("official", "m7")}
    return {i: d["official"][i][0] - d["m7"][i][0] for i in d["official"] if i in d["m7"] and not np.isnan(d["official"][i][0]) and not np.isnan(d["m7"][i][0])}
g0, gf = gapdict("w0"), gapdict("frozen"); common = sorted(set(g0) & set(gf)); out["n_pairs_w0_frozen"] = len(common)
diff = np.array([g0[i] - gf[i] for i in common]); out["highest_minus_frozen_gap"] = boot(diff)
```
- Doc 21 asks for Spearman of gap vs energy over the 4 natural windows; not coded. Add `from scipy.stats import spearmanr` (or rank by hand) over `[(en[w], out[w]["gap_official_minus_m7"][0]) for w in en]`. Descriptive only.
- Rules (a)/(b) otherwise match doc 21 (mean < 0.5; difference >= 0.7 and lower CI > 0; 3000 resamples) [R]. The energy dict matches p16_windows.json [X].
- Add the free replication check: window w0 is the same 75 frames as P13, so per-sentence `official - m7` for w0 must reproduce P13 driver (mean 1.14 on these 10 ids). A difference > ~0.2 would be run-to-run noise to report. Same for P14 `sample_adv0` vs P13 m7 on the 24 shared ids.

### B4. Queue and shell scripts (d) - [R]/[X]
- Before 20:47, run_p17.sh and the original run_p14_p15.sh both waited on "P16 ALL DONE": they would have started together on the GPU. The other session killed and relaunched run_p14_p15.sh at 20:47:39 (new PID, now waits on "P17 ALL DONE", LF endings) [X process list]. Correct now. Order: P16 (gen done, scoring CPU) -> P17 -> P14/15. No GPU overlap. The GPU idles through the P16 scoring (~2 min per arm, ~30 min total), acceptable.
- Never edit a bash script while it runs: bash reads incrementally. Here the edited line has the same byte length, so the old process was not corrupted; it was killed anyway.
- CRLF: git has `core.autocrlf=true`, so the working copy of every .sh is CRLF-prone (`git ls-files --eol`: i/lf w/crlf). The Git Bash here ignores CR: a test script with CRLF set variables without CR, ran `until`/`for` blocks correctly [X]. Still add `.gitattributes`: `*.sh text eol=lf`. A different shell (WSL, Cygwin) would fail.
- `until grep -q "P1x ALL DONE"` waits on the right log files (p16_master.log, p17_master.log exist) [X]. If the upstream script dies without printing the sentinel, downstream waits forever; if it errors per step it still prints the sentinel and downstream runs on partial results (no `set -e`): fine for an unattended queue, but the analysers must check clip counts.
- `IFS=: read name flag val <<< "$win"` and `$flag $val` expand correctly; argparse accepts `--margins 7 24 --freeze 260` [R]. `p16_freeze.txt` = `260`, no trailing newline; frame 260 has landmark inner-lip opening 0.0, among the lowest in the clip [X]. `ls ... | sed 's#/c/#C:/#'` is fine for paths without spaces. If a gen step fails, `ls` returns nothing and score_sync is called with no files, writing a header-only CSV; p16_analyze then crashes in `boot([])` (loud).
- Shared work dir: P13/P16 both write `w_batch/{id}_t.wav` (same 3.0 s content), sequential, harmless.
- P17 interplay: `S = int(r.get('start') or a.start)` is correct for "0" (non-empty string) [R]; windows 0..300 fit the clips (377/377/378/377 frames, 300+75=375) [X]. The P17 ids contain underscores (`en_driver_0`), so the P13/P16 sid regexes (`[a-z]{4}\d`, `official|m\d+_`) will mis-parse `official_en_driver_0.mp4` and `src_en_driver_0.mp4`; write the P17 analyser with an explicit `split("_", 1)`. Three of the four P17 clips have no cache yet: first-use cache build now includes the new assert (B1).

### B6. p16_windows.py: "jaw energy" is mostly head motion - [X]
`energy()` uses absolute landmark positions of jaw 5-11 and mouth 48-67 divided by face width; no head-motion compensation, and landmarks are int32 (1 px = 0.0027 of face width, comparable to the window differences). Using only nose-bridge points (27-30) the same formula gives 0.0104/0.0052/0.0053/0.0085 for w0/w86/w172/w258, i.e. 63-83 % of the number. Subtracting the nose centroid first gives 0.0118/0.0092/0.0073/0.0106. The ordering is unchanged, the spread shrinks from 1.8x to 1.6x. Report "jaw+head motion" or add the compensated number; do not call it jaw motion. Doc 21 also says frozen removes blink and head motion, not only jaw: the frozen-vs-natural contrast is "any source motion", which is what the hypothesis text should say.

### B7. score_sync.py / SyncNet - [R]
- Takes the LAST `AV offset/Min dist/Confidence` printed; run_syncnet prints one set per face track. If a mouth artefact makes the tracker split a 3 s clip into a long and a short track, the short last one is scored. Prefer the track with the most frames (parse `activesd.pckl`, or log the number of tracks and flag > 1).
- Failures give empty strings; analysers drop the sentence for ALL arms (listwise) silently. Add a printed drop count per arm; a drop correlated with the arm (tight mouths losing the face track) is itself a finding.
- CSV is written once at the end: a crash loses the whole batch.
- Offset is integer frames; the analysers could also save `dists_npy` for a parabola fit (D6 T3). Cheap, not done.

### B8. tight_fast.py - [R]
- Ping-pong loop `frames + frames[::-1]` when audio is longer than video (line 58) violates RESEARCH_RULES (no looped footage) and is invisible in the output name; `lat + lat[::-1]` is misaligned with `frames + frames[::-1]` if there were placeholders (B1).
- `os.system(f"ffmpeg ... -i {a.audio} -i {tmp} {a.out}")` (line 94): unquoted paths (spaces break it), second lossy re-encode (crf 18 then default x264), no `-shortest`. The default `--work` is `product_work`, not `w_batch`, so its cache is separate from the experiment cache (same format).
Not in the queue; no action needed for P13-P17.

### B9. p13_analyze.py - [R]/[X]
- Regex `^.*?_(?=[a-z]{4}\d)` is right for `official_enph07hb.mp4`, `m14_...` [X]. Rule (a): `upper_CI >= -0.5 and mean >= -0.5` equals "mean >= -0.5" (the first clause is implied by the second). Doc 18 states exactly that (mean), so the output is correct, just misleading to read. Rule (b) tests only chin (cheek is 1.0 by construction), and for m7 compares the arm with itself. Already known (E6).
- details.csv is rebuilt from `rep` each run; a resumed `tight_batch` (skip logic at line 75) writes a details.csv with only the NEW rows, so p13_analyze would KeyError on the older ids. Not hit so far (single complete run). Fix: append mode or reload existing rows. Also the skip test only checks that files exist: a truncated mp4 from a killed run is skipped silently.

### P14 audio advance (f) - [R]
Does it really advance by the stated ms? Yes. `-ss 0.04 -i wav0 -af apad -t 3.0` seeks sample-accurately on PCM, pads the tail with silence to exactly 3.0 s (75 frames, `librosa_length` = 48000), original wav0 is muxed. Direction is right per SyncNet's sign convention (offset +1 = lips late; D6) because the mouth at frame i then reflects audio at i*40 ms + d. Two honest caveats:
1. Whisper tokens are 20 ms, MuseTalk frames are 40 ms: adv40 is exactly a one-frame chunk shift, adv80 exactly two. The P14 pass rule (a) (offset 1 -> 0) is therefore close to tautological for a SyncNet that reads whole frames; only (b) LSE-C and the blind human look carry information. Consider adding 20 and 60 ms (exactly representable) and sub-frame parabola fits.
2. The constant +1 is not yet separated from the encode chain: D6 T1 (take a real clip, push it through exactly the 640 px / crf 14 / 16 kHz mono AAC mux of tight_batch, score it) is not in any queued run. If it also reads +1, P14 is correcting a measurement artefact. Run it before claiming anything about the model.
Edge: `if os.path.exists(outp): continue` skips a truncated earlier file (same as above). The two tight_shift processes (sample 0/40/80, then mode 0) are separate launches, each reloads models; fine.

## 3. Prioritised fix list
1. (before P14 starts, after P17) p14_p15_analyze.py: drop `stock`, make the face list = faces whose CSVs exist; code the rules (relative 5 %, p90 opening, share offset 0, LSE-C CI) and print PASS/FAIL; fail loudly on missing clips. Amend docs 19/20 "both faces" -> "one presenter".
```python
FACES = {"driver": FACES["driver"]}
rel = (np.mean(ch["mode_adv0"]) - np.mean(ch["sample_adv0"])) / np.mean(ch["sample_adv0"])
res["P15"]["mode_vs_sample_relative"] = round(float(rel), 3)
res["P15"]["rule_b"] = bool(rel <= -0.05 and res["P15"]["mode_minus_sample"][2] < 0)
assert all(os.path.exists(f"{P}{face}/{a}_{i}.mp4") for a in ch for i in ids)
```
2. tight_shift.py: reuse sample geometry for the mode cache (B3 patch). Changes P15 validity.
3. tight_batch/tight_shift/tight_fast: add the 4-way length assert (B1) before P17 builds three new caches.
4. p16_analyze.py: keyed pairing, Spearman, w0-vs-P13 replication line (B5). Run it only when `P16 ALL DONE` is logged.
5. Write the P17 analyser with explicit id parsing (ids contain `_`), the `src` ceiling arm and the same listwise-drop counts.
6. Add the D6 T1 mux control to the queue (real clip through the same encode path); it decides whether P14 has a model-side target at all.
7. `.gitattributes` `*.sh text eol=lf`; do not edit shell scripts while they run.
8. tight_batch.py: append-mode details.csv (or merge) and a size check on existing mp4 in the skip test; score_sync: pick the longest track, log track count.

## 4. What I did NOT find
No indexing bug between `frames/coords/real_lm/latents` in the data actually used (zero placeholders), no wrong-sentence pairing in current P13/P16 CSVs (id sets identical), no file-name/regex mismatch for P13/P14/P16, no bootstrap bug (paired resampling of sentences, seeded), no GPU collision in the present queue, and the mask-margin arithmetic in `tight()` is identical across tight_batch/tight_shift/tight_fast (`int(margin*s)|1`; margin 7 equals the fast version).

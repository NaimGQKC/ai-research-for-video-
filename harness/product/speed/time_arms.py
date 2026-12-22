"""P28 rule 3: 10 s clip, full / crop / crop16, five rounds in rotating order in one process, person cached, each run started at 65 C or below. Run from the MuseTalk folder.  python time_arms.py OUT.jsonl"""
import json, os, sys, time
R = "C:/Users/anaim/ai-research-for-video-/"; W = "C:/Users/anaim/ai-video-work/"; sys.path[:0] = [R + "harness/product", R + "harness/product/speed", os.getcwd()]
import dub_fast as df
from crop_decode import CropDecoder
D = df.Dubber(jit=True); crop = CropDecoder(D.vae.vae, 28)   # the traced full decoder was made before this and is not affected by it
arms = [("full", None, "flip"), ("crop", crop, "flip"), ("crop16", crop, "flip16")]
def run(name, c, lm, sec, wav, log=True):
    D.cropper, D.lm_mode, D.vae_mode = c, lm, "full" if c is None else "crop"; t = time.time()
    while D.mon.samples and D.mon.samples[-1][1] > 65 and time.time() - t < 240: time.sleep(1)
    start = D.mon.samples[-1][1:3]; i, _ = D.dub(W + "ft/clips/en_driver.mp4", wav, W + f"dub_fast/p28/t_{name}.mp4", sec); i.update(arm=name, start_temp_clock=start)
    if log: open(sys.argv[1], "a").write(json.dumps(i) + "\n"); print(name, sec, "s clip:", i["script_s"], "s | start", start[0], "C", i["gpu"]["temp_C"], i["gpu_during_generation"].get("sm_clock_MHz"), {k: v for k, v in i["stages_s"].items() if k in ("unet", "vae_decode", "landmarks_generated_face", "post_phase_wall")}, flush=True)
for a in arms: run(*a, 3.0, W + "p1/audio/enre01hb.wav", log=False)   # warm-up, not counted
for r in range(5):
    for k in range(3): run(*arms[(k + r) % 3], 10.0, W + "dub_fast/ten_seconds.wav")
for a in arms: run(*a, 3.0, W + "p1/audio/enre01hb.wav")
D.mon.close(); print("TIMING DONE")

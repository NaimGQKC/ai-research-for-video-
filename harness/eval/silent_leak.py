"""Silent-audio leak test: feed SILENT audio to a lip-sync pipeline. A leak-free model should keep lips mostly closed and NOT copy the source video's mouth motion.
Prints per output: closed fraction, 90th percentile opening, and the correlation (best lag +-3 frames) of its mouth opening with the SOURCE video's mouth opening.
Usage (syncnet env, has mediapipe): python silent_leak.py SOURCE.mp4 OUT1.mp4 [OUT2.mp4 ...]"""
import sys, numpy as np
sys.path.insert(0, __file__.rsplit("harness", 1)[0] + "harness/eval")
from closure_metric import lip_gap, CLOSE_T
src, _ = lip_gap(sys.argv[1]); print("source: closed %.3f p90 %.3f" % (np.nanmean(src < CLOSE_T), np.nanpercentile(src, 90)))
for v in sys.argv[2:]:
    g, _ = lip_gap(v); n = min(len(g), len(src)); a, b = g[:n], src[:n]; m = ~np.isnan(a) & ~np.isnan(b)
    best = max(np.corrcoef(np.roll(a, k)[m], b[m])[0, 1] for k in range(-3, 4))
    print("%s: closed %.3f p90 %.3f corr_with_source %.2f" % (v.split("/")[-1], np.nanmean(g < CLOSE_T), np.nanpercentile(g, 90), best))

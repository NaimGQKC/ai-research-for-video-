"""P79 (doc 84): the outfit on ONE still frame of the person's own clip, from a photo of a real garment.   fit/env python.   p79_dress.py GARMENT.jpg OUT.png [FRAME] [STEPS] [SEED] [flat-lay|model]
FASHN VTON 1.5 (Apache 2.0).  Its people-parser is left out: with a garment on a plain ground and without masking its answer is not used, and its licence was not checked.  The pose finder runs on the processor.
Face, hair, neck and background are put back from the filmed frame afterwards (look.py finds the clothes)."""
import sys, time, types
W = "C:/Users/anaim/ai-video-work/"; R = "C:/Users/anaim/ai-research-for-video-/harness/"; sys.path[:0] = [W + "fit/fashn/src", R + "product"]
import cv2, numpy as np, torch
from PIL import Image
class NoParser:
    def __init__(s, **k): pass
    def predict(s, x): return np.zeros(x.shape[:2], np.uint8)
stub = types.ModuleType("fashn_human_parser"); stub.FashnHumanParser = NoParser; stub.CATEGORY_TO_BODY_COVERAGE = {"tops": "upper"}; stub.BODY_COVERAGE_TO_LABELS = {"upper": ["top"]}; stub.LABELS_TO_IDS = {"top": 3}; stub.IDENTITY_LABELS = ["face"]; sys.modules["fashn_human_parser"] = stub
import fashn_vton.pipeline as F
F.DWposeDetector = lambda checkpoints_dir, device, D=F.DWposeDetector: D(checkpoints_dir=checkpoints_dir, device="cpu")
torch.cuda.is_bf16_supported = lambda *a, **k: False
class Half(F.TryOnPipeline):   # this card has no fast bf16: 16-bit floats instead
    def _setup_tryon_model(s): s.inference_dtype = torch.float16; m = F.TryOnModel(); m.load_state_dict(F.load_checkpoint(s.weights_dir + "/model.safetensors", device="cpu")); s.tryon_model = m.to(s.device, dtype=torch.float16).eval()
g, out = sys.argv[1:3]; fr = int(sys.argv[3]) if len(sys.argv) > 3 else 64; n = int(sys.argv[4]) if len(sys.argv) > 4 else 30; seed = int(sys.argv[5]) if len(sys.argv) > 5 else 42; kind = sys.argv[6] if len(sys.argv) > 6 else "flat-lay"
assert kind == "flat-lay", "a worn garment needs the parser"
c = cv2.VideoCapture(str(np.load(W + "seam/dump/me45f.npz")["video"])); c.set(1, fr); f = c.read()[1]; t = time.time(); P = Half(W + "fit/fashn_w"); print(f"loaded {time.time() - t:.0f} s", flush=True); t = time.time(); torch.cuda.reset_peak_memory_stats()
r = P(Image.fromarray(f[:, :, ::-1]), Image.open(g).convert("RGB"), category="tops", garment_photo_type=kind, num_timesteps=n, seed=seed).images[0]; r = np.array(r)[:, :, ::-1]
assert r.std() > 5, "empty picture (16-bit overflow?)"
print(f"{n} steps {time.time() - t:.0f} s, most graphics memory {torch.cuda.max_memory_allocated() / 2 ** 30:.1f} GB, picture {r.shape[1]}x{r.shape[0]} from {f.shape[1]}x{f.shape[0]}", flush=True); cv2.imwrite(out, r); cv2.imwrite(out.replace(".png", "_side.jpg"), np.hstack([cv2.resize(f, (r.shape[1], r.shape[0]), interpolation=cv2.INTER_AREA), r]), [1, 94])

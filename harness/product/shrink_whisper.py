"""Whisper small as word checker, stored at 8 bits (doc 58, trial 18).  shrink_whisper.py OUT.pt [test]   load(OUT.pt) gives the model at 16 bits.  Test compares with voice/tiny.csv (verdicts at 16 bits)."""
import os, sys; sys.path.append(os.path.dirname(os.path.abspath(__file__))); import tv_paths
import csv, glob, os, re, sys, torch
from transformers import WhisperConfig, WhisperForConditionalGeneration, WhisperProcessor
SRC = glob.glob(tv_paths.HF + "models--openai--whisper-small/snapshots/*")[0]
def pack(out):
    M = WhisperForConditionalGeneration.from_pretrained(SRC, torch_dtype=torch.float32); S = {}
    for k, v in M.state_dict().items():
        if k == "proj_out.weight": continue   # same table as the word table
        if v.dim() == 2 and v.numel() > 50000 and "positions" not in k: s = v.abs().amax(1, keepdim=True).clamp(min=1e-8) / 127; S[k] = ((v / s).round().to(torch.int8), s.half() if s.min() > 1e-6 else s)
        else: S[k] = v.half().clone()
    torch.save(S, out)
def load(out):
    S = {k: (v[0].float() * v[1].float()).half() if isinstance(v, tuple) else v for k, v in torch.load(out, map_location="cpu").items()}; M = WhisperForConditionalGeneration(WhisperConfig.from_pretrained(SRC)).half()
    r = M.load_state_dict(S, strict=False); assert r.missing_keys in ([], ["proj_out.weight"]) and not r.unexpected_keys, r; M.tie_weights(); M.generation_config = type(M.generation_config).from_pretrained(SRC); return M.eval()
if __name__ == "__main__":
    pack(sys.argv[1]); print(os.path.getsize(sys.argv[1]) // 10 ** 6, "MB")
    if sys.argv[2:]:
        import librosa; s = open(tv_paths.REPO + "harness/eval/voice_score.py", encoding="utf-8").read(); ns = {"re": re}; exec(s[s.index("TXT = "):s.index("def pitch")], ns)
        R = list(csv.DictReader(open(tv_paths.WORK + "voice/tiny.csv", encoding="utf-8"))); P = WhisperProcessor.from_pretrained(SRC); M = load(sys.argv[1]).cuda(); H = []
        for i in range(0, len(R), 12):
            q = P([librosa.load(r["file"], sr=16000)[0] for r in R[i:i + 12]], sampling_rate=16000, return_tensors="pt").input_features.cuda().half()
            with torch.no_grad(): H += P.batch_decode(M.generate(q, task="transcribe", language="en"), skip_special_tokens=True)
        a = [int(r["small_wrong"]) > 0 for r in R]; b = [ns["wrong"](ns["TXT"][os.path.basename(r["file"]).split("_")[1]].split(), ns["norm"](h)) > 0 for r, h in zip(R, H)]
        print(f"{len(R)} takes: same verdict {sum(x == y for x, y in zip(a, b))} ({100 * sum(x == y for x, y in zip(a, b)) / len(R):.1f} %), rejects missed {sum(x and not y for x, y in zip(a, b))} of {sum(a)}, extra rejects {sum(y and not x for x, y in zip(a, b))}, same text {sum(r['small_text'] == h.strip() for r, h in zip(R, H))}")
        for r, h, x, y in zip(R, H, a, b):
            if x != y: print(os.path.basename(r["file"]), "| 16 bits:", r["small_text"][:140], "| 8 bits:", h.strip()[:140])

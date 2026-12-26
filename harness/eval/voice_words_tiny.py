"""Trial 17 (doc 58): Whisper tiny, already shipped with the lip step, as word checker, against Whisper small.  latentsync16 python; writes voice/tiny.csv"""
import csv, glob, os, re, sys, numpy as np, torch
R, W = "C:/Users/anaim/ai-research-for-video-/", "C:/Users/anaim/ai-video-work/"; sys.path.insert(0, W + "LatentSync16"); D = W + "voice/"
from latentsync.whisper.whisper import load_model; from latentsync.whisper.whisper.audio import log_mel_spectrogram, pad_or_trim; from latentsync.whisper.whisper.decoding import DecodingOptions, decode; from latentsync.whisper.whisper.tokenizer import get_tokenizer
s = open(R + "harness/eval/voice_score.py", encoding="utf-8").read(); ns = {"re": re}; exec(s[s.index("TXT = "):s.index("def pitch")], ns); TXT, norm, wrong = ns["TXT"], ns["norm"], ns["wrong"]
SAY = dict(re.findall(r'T\[(\w+)\]="([^"]+)"', "".join(open(R + "harness/overnight/" + f, encoding="utf-8").read() for f in ("voice_arms_ref.sh", "voice_new_texts.sh"))))
F = [f for t in ("t7", "t11") for f in sorted(glob.glob(f"{D}{t}/*_[a-z]*_[0-9]*.wav")) if not re.match(r"q6B[STL]_", os.path.basename(f))]; hook = lambda f: os.path.basename(f).split("_")[1]
if len(sys.argv) > 1: F = F[::int(sys.argv[1])]
import subprocess
def snd(f): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], stdout=subprocess.PIPE, stdin=subprocess.DEVNULL, check=True, timeout=60).stdout, np.int16).astype(np.float32) / 32768
Y = [snd(f) for f in F]; M = load_model(W + "LatentSync16/checkpoints/whisper/tiny.pt", device="cuda"); M = M[0] if isinstance(M, tuple) else M; M = M.float().eval(); K = get_tokenizer(M.is_multilingual, language="en", task="transcribe"); O = []
with torch.no_grad():
    for f, y in zip(F, Y):
        mel = log_mel_spectrogram(pad_or_trim(torch.from_numpy(y))).cuda(); h = decode(M, mel, DecodingOptions(language="en", without_timestamps=True, fp16=False)).text
        t = K.encode(" " + SAY[hook(f)]); p = list(K.sot_sequence_including_notimestamps); a = M.embed_audio(mel[None]); a = a[0] if isinstance(a, tuple) else a
        if a.dim() == 4: a = a[:, -1]
        g = M.logits(torch.tensor([p + t]).cuda(), a); g = (g[0] if isinstance(g, tuple) else g)[0].float().log_softmax(-1)[len(p) - 1:-1]; q = (g[range(len(t)), t] - g.max(-1).values).cpu().numpy()
        w = [(v, K.decode([k])) for v, k in zip(q, t) if re.search(r"[a-zA-Z0-9]", K.decode([k]))]; v, k = min(w); O.append([f, wrong(TXT[hook(f)].split(), norm(h)), round(float(v), 2), k.strip(), h.strip()])
del M; torch.cuda.empty_cache()
from transformers import WhisperProcessor, WhisperForConditionalGeneration
m = glob.glob("C:/Users/anaim/.cache/huggingface/hub/models--openai--whisper-small/snapshots/*")[0]; P = WhisperProcessor.from_pretrained(m); S = WhisperForConditionalGeneration.from_pretrained(m, torch_dtype=torch.float16).eval().cuda(); H = []
for i in range(0, len(F), 12):
    with torch.no_grad(): H += P.batch_decode(S.generate(P(Y[i:i + 12], sampling_rate=16000, return_tensors="pt").input_features.cuda().half(), task="transcribe", language="en"), skip_special_tokens=True)
E = [wrong(TXT[hook(f)].split(), norm(h)) for f, h in zip(F, H)]; csv.writer(open(D + "tiny.csv", "w", newline="", encoding="utf-8")).writerows([["file", "tiny_wrong", "surprise", "word", "tiny_text", "small_wrong", "small_text"]] + [o + [e, h.strip()] for o, e, h in zip(O, E, H)])
T = np.array(["/t11" in f for f in F]); bad = np.array(E) > 0; A = np.array([o[1] > 0 for o in O]); V = np.array([o[2] for o in O])
def say(n, r, m): print(f"  {n}: catches {(r & bad & m).sum()} of {(bad & m).sum()}, rejects {(r & ~bad & m).sum()} of {(~bad & m).sum()} good ones ({100 * (r & ~bad & m).sum() / max(1, (~bad & m).sum()):.0f} %)")
lim = np.quantile(V[bad & ~T], .9, method="higher"); print(f"{len(F)} takes, limit for B set on t7: {lim:.2f}")
for n, m in (("t7", ~T), ("t11", T)): print(n); say("A writes down", A, m); say("B follows the script", V <= lim, m); say("A or B", A | (V <= lim), m)

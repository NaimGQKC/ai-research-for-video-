"""P69: is it Spanish from Spain?  latentsync16 python, processor.   p69_accent.py OUT.csv NAME=WAV::TEXT.txt ...   or   p69_accent.py OUT.csv DIR (DIR/*.wav named ARM__sNN.wav, texts in DIR/texts.json)
In Spain z, ce, ci sound like English th, in Latin America like s.  A sound recogniser writes down phonetic letters; its line is laid onto the letters the text should give, and at every z/ce/ci place we look whether it heard th or s."""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/product"); import tv_paths
import csv, glob, json, os, re, sys, unicodedata; sys.path[:0] = [tv_paths.REPO + "harness/eval", tv_paths.REPO + "harness/product"]
import numpy as np, torch
W = tv_paths.WORK + "voice/"
def letters(t):   # Spanish text -> rough sounds; T marks a z/ce/ci place
    t = re.sub(r"[^a-zñáéíóúü ]", " ", t.lower()); t = t.replace("ñ", "N").replace("ü", "w"); t = "".join(c for c in unicodedata.normalize("NFD", t) if unicodedata.category(c) != "Mn")
    for a, b in (("ch", "C"), ("ll", "Y"), ("qu", "k"), ("gue", "ge"), ("gui", "gi"), ("rr", "r"), ("cc", "kT"), ("ce", "Te"), ("ci", "Ti"), ("z", "T"), ("ge", "xe"), ("gi", "xi"), ("j", "x"), ("c", "k"), ("h", ""), ("v", "b"), ("w", "u")): t = t.replace(a, b)
    return t.replace(" ", "")
SAME = {"T": "θðszf", "s": "szʃθ", "b": "bβvp", "d": "dðt", "g": "ɡgɣk", "k": "kɡ", "x": "xhχɣ", "r": "rɾɹ", "l": "lɫ", "m": "mnŋ", "n": "nŋmɲ", "N": "ɲn", "C": "tʃ", "Y": "ʎʝjʤdʒɟ", "y": "ʝjiɪ", "t": "td", "p": "pb", "f": "fθ", "a": "aɑɐæʌə", "e": "eɛəɪ", "i": "iɪjy", "o": "oɔəʊ", "u": "uʊwo"}
def places(want, got):   # what was heard at every T: list of phonetic letters, "" when nothing
    n, m = len(want), len(got); C = np.full((n + 1, m + 1), 1e9); B = np.zeros((n + 1, m + 1), int); C[0] = np.arange(m + 1) * .7; C[:, 0] = np.arange(n + 1) * .8; B[0] = 2; B[:, 0] = 1
    for i in range(1, n + 1):
        for j in range(1, m + 1): c = 0 if got[j - 1][0] in SAME.get(want[i - 1], want[i - 1]) else 1.1; o = (C[i - 1, j - 1] + c, C[i - 1, j] + .8, C[i, j - 1] + .7); B[i, j] = int(np.argmin(o)); C[i, j] = min(o)
    i, j, o = n, m, []
    while i:
        if j and B[i, j] == 0:
            if want[i - 1] == "T": o.append(got[j - 1])
            i, j = i - 1, j - 1
        elif B[i, j] == 1 or not j:
            if want[i - 1] == "T": o.append("")
            i -= 1
        else: j -= 1
    return o[::-1], C[n, m] / n
class Ear:
    def __init__(s, dev=os.environ.get("CHECK_DEV", "cpu")):
        from transformers import Wav2Vec2ForCTC; s.V = {v: k for k, v in json.load(open(W + "phon/vocab.json", encoding="utf-8")).items()}; s.M = Wav2Vec2ForCTC.from_pretrained(W + "phon").eval(); s.M = s.M if dev == "cpu" else s.M.half().to(dev)
    def __call__(s, y):
        x = torch.tensor((y - y.mean()) / (y.std() + 1e-7), dtype=torch.float32)[None]
        with torch.no_grad(): i = s.M(x.to(s.M.device, s.M.dtype)).logits[0].argmax(-1).tolist()
        return [s.V[a] for k, a in enumerate(i) if (k == 0 or a != i[k - 1]) and not s.V[a].startswith(("<", "[", "|"))]
if __name__ == "__main__":
    import voice_cam as V; from transformers import WhisperProcessor; import shrink_whisper as S
    from transformers.models.whisper.english_normalizer import BasicTextNormalizer
    torch.set_num_threads(4); E = Ear(); P = WhisperProcessor.from_pretrained(S.SRC); M = S.load(tv_paths.WORK + "small/whisper_small_q8.pt").float(); N = BasicTextNormalizer(remove_diacritics=True); me = V.mean(V.parts(V.wav(W + "ref/full24.wav"))); out = sys.argv[1]; d = sys.argv[2]
    if os.path.isdir(d): X = json.load(open(d + "/texts.json", encoding="utf-8")); J = [(os.path.basename(f)[:-4], f, X[f[:-4].split("__")[1]]) for f in sorted(glob.glob(d + "/*__*.wav"))]
    else: J = [(a.split("=")[0], *a.split("=", 1)[1].split("::")) for a in sys.argv[2:]]
    done = {r["name"] for r in csv.DictReader(open(out, encoding="utf-8"))} if os.path.exists(out) else set(); fh = open(out, "a", newline="", encoding="utf-8"); w = csv.writer(fh); done or w.writerow(["name", "places", "th", "s", "other", "off", "words_right", "wrong", "like", "seconds", "heard"])
    for n, f, t in J:
        if n in done: continue
        y = V.wav(f)
        with torch.no_grad(): h = P.batch_decode(M.generate(P(y, sampling_rate=16000, return_tensors="pt").input_features, task="transcribe", language="es"), skip_special_tokens=True)[0].strip()
        t = t if t else h; p, off = places(letters(t), E(y)); th = sum(q[:1] in ("θ", "ð") for q in p); s = sum(q[:1] in ("s", "z", "ʃ") for q in p); a, b = N(h).split(), N(t).split()
        import difflib; wrong = max(len(a), len(b)) - sum(x.size for x in difflib.SequenceMatcher(None, a, b, False).get_matching_blocks())
        w.writerow([n, len(p), th, s, len(p) - th - s, round(off, 2), int(a == b), wrong, round(float(V.embed(y) @ me), 3), round(len(y) / 16000, 2), h]); fh.flush(); print(n, f"places {len(p)} th {th} s {s} off {off:.2f} wrong {wrong} like {float(V.embed(y) @ me):.2f}", flush=True)

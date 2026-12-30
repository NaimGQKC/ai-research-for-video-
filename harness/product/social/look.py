"""Looks at the found photos and puts them in order: which one shows what was searched, and is a real, modern colour photo.  A title proves nothing (30 December: "sit down at the table" got a pencil sketch).
Model: SigLIP base (Google, Apache 2.0), on the processor.  Input on stdin: [{"q": search words, "say": the sentence, "files": [small pictures]}]; output: one JSON line, for each the numbers of the usable pictures, best first."""
import json, os, sys
import torch
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import tv_paths
DIR = tv_paths.WORK + "small/look"
OLD = ["a drawing, sketch or engraving", "a painting", "an old black and white photograph", "an object in a museum", "a scan of an old printed page", "a map or a diagram", "a statue", "an official portrait of a politician with a flag", "a group of people posing for a photo", "an advertising sign with a name and a phone number"]
NEVER = {"a swastika": .088, "a naked person": .08}   # descriptions keep silent about these.  A clock with a swastika: .110, the highest of 149 other photos .068 (31 December, one example only); the second limit is a guess, the highest harmless photo had .040
NICE, DULL = "a beautiful, bright, professional photograph", "a dull, blurry snapshot"
MATCH, ART = float(os.environ.get("LOOK_MATCH", .06)), float(os.environ.get("LOOK_ART", .05))   # see harness/eval/p95_look.py


def light(f):   # how bright, 0 to 255, and how much there is to see: the words on it need a dimmed photo, so a dark one ends up black
    x = Image.open(f).convert("L").resize((48, 48)); v = sorted(x.tobytes()); return sum(v) / len(v), v[len(v) * 95 // 100] - v[len(v) * 5 // 100]


class Look:
    def __init__(s):
        from tokenizers import Tokenizer; from transformers import SiglipImageProcessor, SiglipModel
        torch.set_num_threads(max(2, (os.cpu_count() or 4) // 2)); s.m = SiglipModel.from_pretrained(DIR, torch_dtype=torch.float32).eval(); s.p = SiglipImageProcessor.from_pretrained(DIR); s.t = Tokenizer.from_file(DIR + "/tokenizer.json"); s.old, s.new, s.taste = s.words(OLD), s.words(["a modern colour photograph"]), s.words([NICE, DULL]); s.never, s.limit = s.words(list(NEVER)), torch.tensor(list(NEVER.values()))
    def words(s, L):
        I = [[*(i for i in s.t.encode(x.lower().strip(" .")).ids if i != 1)][:63] + [1] for x in L]
        with torch.no_grad(): v = s.m.get_text_features(input_ids=torch.tensor([i + [1] * (64 - len(i)) for i in I]))
        return v / v.norm(dim=-1, keepdim=True)
    def pictures(s, F):
        with torch.no_grad(): v = torch.cat([s.m.get_image_features(**s.p(images=[Image.open(f).convert("RGB") for f in F[i:i + 4]], return_tensors="pt")) for i in range(0, len(F), 4)])
        return v / v.norm(dim=-1, keepdim=True)
    def scores(s, q, say, F):   # for each picture: shows the searched thing, fits the sentence, looks like art or an old photo, looks good
        I = s.kept = s.pictures(F); return (I @ s.words([f"a photo of {q}"]).T)[:, 0], (I @ s.words([say or q]).T)[:, 0], (I @ s.old.T).max(1)[0] - (I @ s.new.T)[:, 0], (I @ s.taste.T) @ torch.tensor([1., -1.])
    def order(s, q, say, F, about=None):   # about: what the whole video is about, so that a bar in a coffee story is a coffee bar
        if not F: return []
        a, b, c, d = s.scores(q, say, F); B = [light(f) for f in F]; v = a - .03 * torch.tensor([max(0., 90 - x) / 50 for x, _ in B]) + .5 * b - .5 * c.clamp(min=0) + .4 * d + (.4 * (s.kept @ s.words([about]).T)[:, 0] if about else 0); never = (s.kept @ s.never.T >= s.limit).any(1); return [i for i in v.argsort(descending=True).tolist() if not never[i] and a[i] >= MATCH and c[i] <= ART and B[i][0] >= 45 and B[i][1] >= 40]


if __name__ == "__main__": J = json.load(sys.stdin); L = Look(); print(json.dumps([L.order(x["q"], x.get("say"), x["files"], x.get("about")) for x in J]))

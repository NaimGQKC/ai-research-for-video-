"""The app's own photo search (doc 107): a list of free photos with descriptions lies on this computer (pack_build.py), only the few photos that are really looked at are fetched.
Stays open and answers one JSON line per JSON line on stdin: {"ask": [{"q": words, "say": sentence}], "n": photos looked at for each} -> [{"q": the words in English, "list": [{"title": "pd:ID", "words": description, "file": name}, ...best first]}, ...].
Order: words in common (300) -> meaning (MiniLM, Apache 2.0) -> the photos themselves (look.py).  Nothing about the person or their text leaves the computer except the numbers of the photos.
pack.py FOLDER   (fetched photos go there, at most 1600 px wide)"""
import concurrent.futures as cf, hashlib, io, json, os, re, sqlite3, sys, threading, time, urllib.request
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]; import tv_paths
DB, WORDS, SITE = tv_paths.WORK + "small/photos.db", tv_paths.WORK + "small/words", "https://pd12m.s3.us-west-2.amazonaws.com/images/"
SKIP = set("a an the of on in at to for with and or from by is are was were be been it its this that these those i you he she we they my your his her our their me him them not no but so if then than as do does did have has had will would can could just very more most all one two what when who how why there here up out about into over after before".split())
IDLE = 240   # seconds without a question; then the memory is given back
name = lambda i: hashlib.sha1(("pd:" + i).encode()).hexdigest()[:16]
url = lambda i: SITE + (i if i.endswith(".jpg") else i + ".jpeg")


def there(): return all(os.path.exists(f) for f in (DB, WORDS + "/model.safetensors", tv_paths.WORK + "small/look/model.safetensors"))


def fetch(i, folder, wait=25):   # the file, or None
    from PIL import Image, ImageOps
    f = f"{folder}/{name(i)}.jpg"
    if os.path.exists(f): return f
    try:
        x = Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(url(i), headers={"User-Agent": "free-photo-search/1.0"}), timeout=wait).read())); x.draft("RGB", (3200, 3200)); x = ImageOps.exif_transpose(x).convert("RGB"); x.thumbnail((1600, 2400))
        os.makedirs(folder, exist_ok=True); x.save(f + ".tmp", "JPEG", quality=88); os.replace(f + ".tmp", f); return f
    except Exception as e: print("photo", i, repr(e)[:120], file=sys.stderr, flush=True); return None


def peek(i, folder):   # a small picture without fetching the whole file (4 MB, up to 14): most cameras put one at its start.  72 files: 13 s, 60 % had one (30 December)
    from PIL import Image, ImageOps
    f, g = f"{folder}/{name(i)}.jpg", f"{folder}/{name(i)}_s.jpg"
    if os.path.exists(f): return f
    if os.path.exists(g): return g
    try:
        r = urllib.request.urlopen(urllib.request.Request(url(i), headers={"User-Agent": "free-photo-search/1.0", "Range": "bytes=0-98303"}), timeout=8); b = r.read(98304); full = int((r.headers.get("Content-Range") or "/0").split("/")[1]); k = b.find(b"\xff\xd8\xff", 200); r.close()
        if full and full <= len(b): x = Image.open(io.BytesIO(b))
        elif 0 < k < 65536: x = Image.open(io.BytesIO(b[k:])); x.load()
        else: return None
        if max(x.size) < 140: return None
        turn = Image.open(io.BytesIO(b)).getexif().get(0x112, 1); x = x.convert("RGB")
        if x is not None and turn in (3, 6, 8): x = x.rotate({3: 180, 6: 270, 8: 90}[turn], expand=True)
        os.makedirs(folder, exist_ok=True); x.save(g + ".tmp", "JPEG", quality=90); os.replace(g + ".tmp", g); return g
    except Exception as e: print("peek", i, repr(e)[:120], file=sys.stderr, flush=True); return None


class Pack:
    def __init__(s, folder):
        import torch; from transformers import AutoModel, AutoTokenizer; import look
        s.t, s.folder = torch, folder; s.db = sqlite3.connect(f"file:{DB}?mode=ro", uri=True, check_same_thread=False); s.tok = AutoTokenizer.from_pretrained(WORDS); s.m = AutoModel.from_pretrained(WORDS).eval(); s.eye = look.Look()
    def meaning(s, L):
        out = []
        for i in range(0, len(L), 64):
            b = s.tok(L[i:i + 64], padding=True, truncation=True, max_length=48, return_tensors="pt")
            with s.t.no_grad(): h = s.m(**b).last_hidden_state
            m = b["attention_mask"][..., None]; v = (h * m).sum(1) / m.sum(1); out.append(v / v.norm(dim=-1, keepdim=True))
        return s.t.cat(out)
    def by_words(s, q, say, n, about=None):   # the n best descriptions
        w = [x for x in dict.fromkeys(re.findall(r"[a-z0-9]+", q.lower())) if x not in SKIP and len(x) > 1][:12]
        if not w: return []
        R = s.db.execute("select words, id, w, h from p where p match ? order by rank limit 300", (" OR ".join(f'"{x}"' for x in w),)).fetchall()
        if not R: return []
        T = [re.split(r"\. ", r[0])[0][:150] for r in R]; e = s.meaning(T); v = (e @ s.meaning([q]).T)[:, 0] + (.25 * (e @ s.meaning([say]).T)[:, 0] if say else 0) + (.25 * (e @ s.meaning([about]).T)[:, 0] if about else 0)
        big = s.t.tensor([max(0, r[2] * r[3] / 1e6 - 12) * .004 for r in R]); wide = s.t.tensor([.03 * min(1, r[3] / r[2] * 9 / 16) for r in R])   # a huge file takes long to fetch; an upright photo fills the screen without being cut
        out, seen = [], []
        for i in (v - big + wide).argsort(descending=True).tolist():
            if v[i] < .35 or len(out) >= n: break
            if any(float(e[i] @ e[j]) > .93 for j in seen): continue   # four photos of the same thing by the same person
            seen.append(i); out.append((R[i][1], R[i][0]))
        return out
    def english(s, L):   # opus-mt-es-en (Apache 2.0), a tenth of a second a sentence
        O = tv_paths.WORK + "small/es_en"
        if not os.path.exists(O + "/model.safetensors"): return L
        if not hasattr(s, "mt"): from transformers import MarianMTModel, MarianTokenizer; s.mt = MarianTokenizer.from_pretrained(O), MarianMTModel.from_pretrained(O, torch_dtype=s.t.float32).eval()
        with s.t.no_grad(): return s.mt[0].batch_decode(s.mt[1].generate(**s.mt[0](L, return_tensors="pt", padding=True, truncation=True, max_length=120), num_beams=2, max_new_tokens=120), skip_special_tokens=True)
    def ask(s, A, n=18):   # "es": which of a question's texts are Spanish, "q", "say" or "q say"
        T = [(a, k) for a in A for k in a.get("es", "").split() if a.get(k)]
        if T:
            for (a, k), x in zip(T, s.english([a[k] for a, k in T])): a[k] = x
        out = s.found(A, n); no = [i for i, o in enumerate(out) if not o["list"] and A[i].get("about") and "n" not in A[i]]   # nothing for these words: a photo of what the video is about is better than none
        for i, o in zip(no, s.found([dict(A[i], q=A[i]["about"]) for i in no], n)): out[i] = o
        return out
    def found(s, A, n):
        L = [s.by_words(a["q"], a.get("say"), min(n, a.get("n", n)), a.get("about")) for a in A]
        with cf.ThreadPoolExecutor(24) as x: F = [[(i, w, x.submit(peek, i, s.folder)) for i, w in l] for l in L]; F = [[(i, w, f.result()) for i, w, f in l] for l in F]
        out = []
        for a, l in zip(A, F):
            l = [z for z in l if z[2]]; o = s.eye.order(a["q"], a.get("say"), [z[2] for z in l], a.get("about"))
            out.append(dict(q=a["q"], list=[dict(title="pd:" + l[k][0], words=l[k][1], file=name(l[k][0])) for k in o]))
        return out


if __name__ == "__main__":
    last = [time.time()]; busy = [False]
    def sleepy():
        while time.time() - last[0] < IDLE or busy[0]: time.sleep(5)
        os._exit(0)
    sys.stdout.reconfigure(encoding="utf-8"); sys.stdin.reconfigure(encoding="utf-8"); P = Pack(sys.argv[1]); threading.Thread(target=sleepy, daemon=True).start(); print("ready", flush=True)
    for l in sys.stdin:
        busy[0] = True
        try: J = json.loads(l); r = P.ask(J["ask"], J.get("n", 18))
        except Exception as e: r = dict(error=repr(e))
        print(json.dumps(r, ensure_ascii=False), flush=True); last[0] = time.time(); busy[0] = False

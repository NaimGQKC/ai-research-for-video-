"""Which step makes a bad automatic picture: the search words, the search or the choice?  (doc 111)
p97_pictures.py words SET OUTDIR        the app's python (3.14); run it first
p97_pictures.py run SET ARM OUTDIR      latentsync16 python; SET: dev | test.  The writer's search words are asked once per SET and kept (OUTDIR/SET_words.json), so every arm starts from the same ones.
p97_pictures.py judge SET FROM OUTDIR   the app's python: the writer looks at the best 6 of run FROM and takes one or none; writes SET_judge.json
p97_pictures.py rules SET FROM OUTDIR   latentsync16 python: drops black and white photos and big faces from run FROM; writes SET_rules.json
p97_pictures.py sheet SET ARM OUTDIR    every candidate of every part, numbered; a red frame marks the one the app would take"""
import concurrent.futures as cf, json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path[:0] = ([os.environ["P97_CODE"]] if os.environ.get("P97_CODE") else []) + [ROOT + "/product", ROOT + "/product/social", ROOT + "/product/app"]   # P97_CODE: a frozen copy of pack.py and look.py, for the "today" arm
import tv_paths

N = 14   # candidates looked at for each part, as in the app


def words_for(S, f):
    if os.path.exists(f): return json.load(open(f, encoding="utf-8"))
    import writer; out = []
    for x in S:
        t = time.time(); out.append(writer.look_for(" ".join([x["hook"], *x["show"]]), x["show"])); print(out[-1], round(time.time() - t), "s", flush=True)
    json.dump(out, open(f, "w", encoding="utf-8"), indent=1, ensure_ascii=False); return out


def items(S, Q):
    for x, q in zip(S, Q):
        for s, w in zip(x["show"], q):
            yield dict(q=w or s, say=s, about=x["hook"], es=("say about" if w else "q say about") if x["lang"] == "es" else "", lang=x["lang"])


def whole(i, folder):   # no small preview in the file: the whole photo is fetched (median 1.3 MB)
    return pack.peek(i, folder) or pack.fetch(i, folder, 20)


def today(P, a, get=None):   # what the app does now (pack.py): words -> meaning -> look at the best 14
    a = dict(a)
    T = [k for k in a.get("es", "").split() if a.get(k)]
    if T:
        for k, v in zip(T, P.english([a[k] for k in T])): a[k] = v
    def look(q):
        L = P.by_words(q, a.get("say"), N, a.get("about"))
        with cf.ThreadPoolExecutor(14) as x: F = list(x.map(lambda z: (get or pack.peek)(z[0], P.folder), L))
        K = [k for k, f in enumerate(F) if f]; o = P.eye.order(q, a.get("say"), [F[k] for k in K], a.get("about")); return L, F, [K[k] for k in o]
    L, F, order = look(a["q"])
    if not order and a.get("about"): L, F, order = look(a["about"])
    return dict(q=a["q"], say=a["say"], about=a["about"], found=[dict(id=i, words=w, file=f) for (i, w), f in zip(L, F)], order=order)


def new(P, a):   # the app's own code as it stands now (pack.py and look.py of the repository)
    o = P.ask([dict(a)], N)[0]; F = [next(f for f in (f"{P.folder}/{x['file']}.jpg", f"{P.folder}/{x['file']}_s.jpg") if os.path.exists(f)) for x in o["list"]]
    return dict(q=o["q"], say=a["say"], about=a["about"], found=[dict(id=x["title"][3:], words=x["words"], file=f) for x, f in zip(o["list"], F)], order=list(range(len(F))))


def pixabay(P, a):   # a stock library with the person's own free key (PIXABAY_API_KEY); the key is in the address, so no address or error text is ever printed
    import urllib.error, urllib.parse, urllib.request
    a = dict(a); T = [k for k in a.get("es", "").split() if a.get(k)]
    if T:
        for k, v in zip(T, P.english([a[k] for k in T])): a[k] = v
    def get(url):   # Pixabay answers 429 when photos are fetched too fast: wait as long as it says and try again
        for n in range(6):
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "picture-test"}), timeout=30) as r: return r.read()
            except urllib.error.HTTPError as e:
                if e.code != 429 or n == 5: raise
                wait = int(e.headers.get("Retry-After") or e.headers.get("X-RateLimit-Reset") or 10 * (n + 1)); print("too fast, waiting", wait, "s", flush=True); time.sleep(min(max(wait, 5 * (n + 1)), 120))
    try: hits = json.loads(get("https://pixabay.com/api/?" + urllib.parse.urlencode(dict(key=os.environ["PIXABAY_API_KEY"], q=a["q"][:100], image_type="photo", safesearch="true", per_page=N))))["hits"]
    except Exception as e: print("search failed", type(e).__name__, flush=True); hits = []
    def one(h, key="previewURL", end=""):   # chosen from the small previews; only the winner is fetched larger (those downloads are limited)
        f = f"{P.folder}/px{h['id']}{end}.jpg"
        if not os.path.exists(f) or not os.path.getsize(f): b = get(h[key]); open(f, "wb").write(b)   # fetched first: a failed fetch leaves no empty file
        return f
    with cf.ThreadPoolExecutor(2) as x: F = list(x.map(one, hits))
    order = P.eye.order(a["q"], a.get("say"), F, a.get("about"))
    if order: F[order[0]] = one(hits[order[0]], "webformatURL", "_big")
    return dict(q=a["q"], say=a["say"], about=a["about"], found=[dict(id=f"px{h['id']}", words=h["tags"], file=f, page=h["pageURL"]) for h, f in zip(hits, F)], order=order)


ARMS = {"new": new, "pixabay": pixabay, "today": today, "seen": lambda P, a: today(P, a, whole)}


def run(name, arm, out):
    global pack
    import pack
    S = json.load(open(HERE + "/p97_pictures.json", encoding="utf-8"))[name]; pictures = f"{out}/pictures_{name}_{arm}"; os.makedirs(pictures, exist_ok=True)   # its own folder, so that no arm is faster because of an earlier one
    Q = words_for(S, f"{out}/{name}_words.json"); P = pack.Pack(pictures); R = []; began = time.time()
    for a in items(S, Q):
        t = time.time(); R.append(ARMS[arm](P, a)); r = R[-1]; print(f"{len(R):2} {r['q'][:40]:40} {len(r['found']):2} found, {sum(not x['file'] for x in r['found']):2} unseen, {len(r['order']):2} usable, {time.time() - t:4.1f} s", flush=True)
    print("all", round(time.time() - began), "s", flush=True)
    json.dump(R, open(f"{out}/{name}_{arm}.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)


def rules(name, frm, out):   # out go black and white photos and photos with one face filling a good part of the picture (a stranger standing in for somebody)
    import mediapipe as mp, numpy as np; from PIL import Image
    R = json.load(open(f"{out}/{name}_{frm}.json", encoding="utf-8")); D = mp.solutions.face_detection.FaceDetection(model_selection=1, min_detection_confidence=.5)
    def fine(f):
        x = Image.open(f).convert("RGB"); s = np.asarray(x.resize((64, 64)), np.int16); A = [d.location_data.relative_bounding_box for d in D.process(np.asarray(x)).detections or []]
        return (s.max(2) - s.min(2)).mean() >= 8 and max([b.width * b.height for b in A], default=0) <= .03
    for r in R: r["order"] = [k for k in r["order"] if fine(r["found"][k]["file"])]; print(len(r["order"]), "left:", r["say"][:50])
    json.dump(R, open(f"{out}/{name}_rules.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)


ASK = """A short video is being made. While one sentence of it is spoken, a photo fills the screen. You get the sentence, what the video is about, and numbered photos.
Choose the photo that a viewer would at once connect with the sentence. Do not choose a photo that shows something else, looks dark or blurry, or is mainly one stranger. If none fits at all, answer 0.
Answer with the number only."""


def judge(name, frm, out, most=6):   # the writer looks at the best few of an earlier run and takes one, or none
    import base64, contextlib, io, socket, subprocess, urllib.request; import writer; from PIL import Image
    R = json.load(open(f"{out}/{name}_{frm}.json", encoding="utf-8")); S = json.load(open(HERE + "/p97_pictures.json", encoding="utf-8"))[name]
    for r, a in zip(R, items(S, json.load(open(f"{out}/{name}_words.json", encoding="utf-8")))): r["about"] = a["about"]
    with socket.socket() as s: s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]
    p = subprocess.Popen([writer.BIN, "-m", writer.MODEL, "--mmproj", os.path.dirname(writer.MODEL) + "/mmproj-F16.gguf", "--host", "127.0.0.1", "--port", str(port), "-c", "8192", "-t", "8", "--parallel", "1", "--reasoning-budget", "0", "--image-max-tokens", "256", "--no-webui"], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=open(out + "/judge_server.log", "w"), creationflags=subprocess.CREATE_NO_WINDOW)
    def small(f):
        x = Image.open(f).convert("RGB"); x.thumbnail((448, 448)); b = io.BytesIO(); x.save(b, "JPEG", quality=85); return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()
    try:
        for _ in range(400):
            if p.poll() is not None: sys.exit("the writer did not start: see judge_server.log")
            try:
                if urllib.request.urlopen(f"http://127.0.0.1:{port}/health", timeout=2).status == 200: break
            except OSError: time.sleep(.25)
        for n, r in enumerate(R, 1):
            C = r["order"][:most]
            if not C: continue
            body = [dict(type="text", text=f"The video is about: {r['about']}\nThe sentence: {r['say']}")]
            for j, k in enumerate(C, 1): body += [dict(type="text", text=f"Photo {j}:"), dict(type="image_url", image_url=dict(url=small(r["found"][k]["file"])))]
            q = dict(messages=[dict(role="system", content=ASK), dict(role="user", content=body)], temperature=0, max_tokens=8, chat_template_kwargs=dict(enable_thinking=False))
            t = time.time()
            with urllib.request.urlopen(urllib.request.Request(f"http://127.0.0.1:{port}/v1/chat/completions", json.dumps(q).encode(), {"Content-Type": "application/json"}), timeout=300) as a: said = json.load(a)["choices"][0]["message"]["content"]
            d = [int(x) for x in __import__("re").findall(r"\d+", said)[:1]]; r["said"] = said.strip(); r["shortlist"] = C
            r["order"] = [] if d == [0] else [C[d[0] - 1]] if d and 1 <= d[0] <= len(C) else C[:1]
            print(f"{n:2} of {len(C)} said {said.strip()!r:6} -> {r['order']} {time.time() - t:4.1f} s", flush=True)
    finally: p.kill(); p.wait()
    json.dump(R, open(f"{out}/{name}_judge.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)


def sheet(name, arm, out, per=4):
    from PIL import Image, ImageDraw, ImageFont
    R = json.load(open(f"{out}/{name}_{arm}.json", encoding="utf-8")); F = ImageFont.truetype("arial.ttf", 20); W, H = 200, 200
    for page in range(0, len(R), per):
        C = Image.new("RGB", (7 * W, per * (2 * H + 56)), "white"); D = ImageDraw.Draw(C)
        for j, r in enumerate(R[page:page + per]):
            y = j * (2 * H + 56); D.text((6, y + 4), f"{page + j + 1}. {r['say']}", fill="black", font=F); D.text((6, y + 28), f"searched: {r['q']}", fill="blue", font=F)
            for k, x in enumerate(r["found"][:14]):
                X, Y = k % 7 * W, y + 56 + k // 7 * H
                if x["file"]:
                    p = Image.open(x["file"]).convert("RGB"); p.thumbnail((W - 8, H - 8)); C.paste(p, (X + 4, Y + 4))
                else: D.text((X + 40, Y + 90), "not seen", fill="gray", font=F)
                pick = r["order"][:1] == [k]
                if pick: D.rectangle([X + 1, Y + 1, X + W - 2, Y + H - 2], outline="red", width=6)
                D.rectangle([X + 4, Y + 4, X + 34, Y + 30], fill="black"); D.text((X + 8, Y + 6), str(k + 1), fill="white", font=F)
        C.save(f"{out}/{name}_{arm}_{page // per + 1}.jpg", quality=82); print(f"{out}/{name}_{arm}_{page // per + 1}.jpg")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if sys.argv[1] == "words": os.makedirs(sys.argv[3], exist_ok=True); words_for(json.load(open(HERE + "/p97_pictures.json", encoding="utf-8"))[sys.argv[2]], f"{sys.argv[3]}/{sys.argv[2]}_words.json")   # the app's own python: the writer does not start under the other one
    else: {"run": run, "sheet": sheet, "judge": judge, "rules": rules}[sys.argv[1]](*sys.argv[2:5])

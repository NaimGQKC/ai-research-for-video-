"""Free pictures for the cutaways, no account and no key.   photos.py find "words" ["more words" ...]      prints candidates from Wikimedia Commons (public domain / CC0 only), nothing is saved
photos.py cat "Category name" ...      lists one category of Wikimedia Commons (and names its sub-categories); works also when their search is overloaded
photos.py nasa "words" ...      the same in NASA's own library (its photos are free to use, but not to suggest that NASA backs you)
photos.py sheet "Michael Jordan" OUT.jpg      the twelve that would fill an upright screen best, numbered on one page, so that an AI can look and choose (owner, 29 December: real pictures instead of one-colour screens)
photos.py sheet "bread dough" OUT.jpg everyday      the same for things without a name of their own, from Openverse (CC0 photos only; no key; 10 searches a day per computer).  Commons is strong on people and places, but "bread loaf" there is three thousand years old and stands in a museum
photos.py get DIR name="File title.jpg" | name=nasa:ID | name=ov:ID ...      saves the named ones to DIR/art/name.jpg, at most 1600 px wide, and writes DIR/art/sources.json (title, licence, page) for the credits"""
import json, os, re, sys, time, urllib.error, urllib.parse, urllib.request
OK = re.compile(r"^(public domain|cc0|pd)", re.I)
WAIT = (15, 45, 0)
DOWN = {}   # a library that did not even answer the door is left alone for five minutes (30 December: one was unreachable, and every search waited a minute for it)
def ask(u, raw=False):   # a busy server is asked again later, politely; an error is never taken for "nothing found"
    host = urllib.parse.urlsplit(u).netloc
    if DOWN.get(host, 0) > time.time(): raise OSError(f"{host} cannot be reached")
    for wait in WAIT:
        try:
            r = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "free-photo-search/1.0"}), timeout=12 if "api" in u[:40] else 40).read(); e = None if raw else json.loads(r)
            if raw or "error" not in e: return r if raw else e
            e = e["error"].get("info")
        except urllib.error.HTTPError as x: e = x; assert x.code in (429, 503), x
        except (urllib.error.URLError, TimeoutError): DOWN[host] = time.time() + 300; raise
        if wait: time.sleep(wait)
    sys.exit(f"the photo library is busy: {e}")
def query(**k): return ask("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(dict(action="query", format="json", prop="imageinfo", iiprop="url|size|extmetadata", iiurlwidth=1600, iiextmetadatafilter="LicenseShortName|Artist", **k))).get("query", {}).get("pages", {}).values()
def row(p): i = p["imageinfo"][0]; return dict(title=p["title"][5:], w=i["width"], h=i["height"], mb=round(i["size"] / 1e6, 2), licence=i["extmetadata"].get("LicenseShortName", {}).get("value", "?"), url=i.get("thumburl") or i["url"], page=i["descriptionurl"])
def nasa(i):
    u = [x["href"].replace("http://", "https://") for x in ask("https://images-api.nasa.gov/asset/" + urllib.parse.quote(i))["collection"]["items"]]; u = next(x for k in ("~large.jpg", "~medium.jpg", "~orig.jpg") for x in u if x.endswith(k)); return dict(title=i, licence="Public domain (NASA)", url=urllib.parse.quote(u, safe=":/~"), page="https://images.nasa.gov/details/" + i)
OV = "https://api.openverse.org/v1/images/"
def ov_row(x): return dict(title=f"ov:{x['id']}", name=re.sub(r"<[^>]+>|^File:", "", x.get("title") or "").strip()[:70], w=x.get("width") or 0, h=x.get("height") or 0, licence="CC0" if x["license"] == "cc0" else x["license"], url=x["url"], small=x.get("thumbnail") or x["url"], page=x["foreign_landing_url"])
def given(words, most=12):
    L = given_from(words, most, "unsplash"); return (L + [r for r in given_from(words, most, "-museum -painting -drawing -engraving -sculpture -unsplash") if r["title"] not in {x["title"] for x in L}])[:most] if len(L) < 3 else L
def given_from(words, most, more):
    """Photos given away by their makers (CC0) on Commons, among them the old Unsplash collection.  No daily limit, unlike Openverse (10 searches a day without an account, 30 December)."""
    for go in range(3):   # the search there is often "too busy" for a moment
        try: P = query(generator="search", gsrsearch=words + f" haswbstatement:P275=Q6938433 filetype:bitmap {more}", gsrnamespace=6, gsrlimit=40); break
        except (SystemExit, AssertionError, OSError):
            if go == 2 or DOWN.get("commons.wikimedia.org", 0) > time.time(): return []
            time.sleep(2)
    L = [r for r in map(row, sorted(P, key=lambda p: p["index"])) if OK.match(r["licence"]) and min(r["w"], r["h"]) >= 680 and not NOT.search(r["title"]) and r["title"].lower().endswith((".jpg", ".jpeg"))]
    for i, r in enumerate(L): r["v"] = min(1, r["h"] / r["w"] * 9 / 16) - .25 * max(0, max(1080 / r["w"], 1920 / r["h"]) - 1) - .03 * i + .3 * bool(re.search("unsplash", r["title"], re.I))
    return sorted(L, key=lambda r: -r["v"])[:most]
SPENT = [0]
def everyday(words, most=12): return time.time() > SPENT[0] and openverse(words, most) or given(words, most)
SMALL_WORDS = set("a an the of on in at to for with and or from by de la el los las un una en con del y o por para".split())
def pool(words, enough=6, most=12):
    """More photos when a phrase finds too little: parts of it are searched too, longest first.  Only sensible with look.py behind it, which sees whether a photo fits the whole phrase."""
    w = [x for x in words.split() if x.lower() not in SMALL_WORDS]; L = []
    for q in dict.fromkeys([words] + ([" ".join(w[-2:]), " ".join(w[:2])] if len(w) > 2 else []) + w[::-1]):
        L += [r for r in given(q, most) if r["title"] not in {x["title"] for x in L}][:most - len(L) if q == words else 6]
        if len(L) >= enough or DOWN: break
    return L[:most + 6]
def openverse(words, most=12):
    """Free photos of ordinary things.  CC0 only: "public domain" is often set by mistake on Flickr.  Best first: what fills an upright screen."""
    try: L = ask(OV + "?" + urllib.parse.urlencode(dict(q=words, license="cc0", category="photograph", page_size=20, mature="false")))["results"]
    except (SystemExit, AssertionError, OSError): SPENT[0] = time.time() + 3600; return []   # the day's searches are used up, or no internet: not asked again for an hour
    L = [r for r in map(ov_row, L) if min(r["w"], r["h"]) >= 680 and not NOT.search(r["name"])]
    for i, r in enumerate(L): r["v"] = min(1, r["h"] / r["w"] * 9 / 16) - .25 * max(0, max(1080 / r["w"], 1920 / r["h"]) - 1) - .03 * i
    return sorted(L, key=lambda r: -r["v"])[:most]
NOT = re.compile(r"statue|sculpt|mural|painting|drawing|logo|poster|cover|report|scan|newspaper|document|map\b|coin|stamp|signature|autograph|plaque|grave|diagram|chart|cartoon|wax|shoe|\bcard|screenshot|freeway|street sign", re.I)   # a photo of somebody else's artwork is not free, and papers are not pictures
plain = lambda t: " ".join(re.findall(r"[^\W_]+", re.sub(r"\.\w+$", "", t).lower()))
def about(name, most=12):
    """Free photos for a name or a thing, those that fill an upright screen well first.  A title proves nothing ("Michael Jordan" is also a sailor with a fire hose): somebody has to look, see sheet()."""
    R = {}; words = plain(name)
    for q in (f'intitle:"{name}"', f"{name} haswbstatement:P6216=Q19652"):   # the second: marked as public domain; else hundreds of other licences stand in front
        for p in query(generator="search", gsrsearch=q + " filetype:bitmap", gsrnamespace=6, gsrlimit=50):
            r = row(p); t = plain(r["title"]); up = max(1080 / r["w"], 1920 / r["h"])   # how much it must be blown up to fill the screen
            if not OK.match(r["licence"]) or NOT.search(r["title"]) or not r["title"].lower().endswith((".jpg", ".jpeg")) or up > 2.3: continue
            r["v"] = min(1, r["h"] / r["w"] * 9 / 16) - .25 * max(0, up - 1) - .01 * p["index"] + (f" {words} " in f" {t} ")   # the part of its width that stays on the screen; size; place in the search; the name in the title
            k = " ".join(re.sub(r"\b(cropped|closeup|crop|edit|\d{1,2})\b", "", t).split()); R[k] = max(R.get(k, r), r, key=lambda x: x["v"])   # crops of one photo count once
    return sorted(R.values(), key=lambda r: -r["v"])[:most]
def sheet(name, out, usual=False):   # numbered small pictures on one page, for the AI (or the person) that chooses
    import concurrent.futures as cf, io; from PIL import Image, ImageDraw, ImageFont
    global WAIT; WAIT = (6, 12, 0); L = usual and everyday(name) or about(name)   # a chat program is waiting
    def small(r):
        try: return Image.open(io.BytesIO(ask(r.get("small") or re.sub(r"/\d+px-", "/330px-", r["url"]), True))).convert("RGB")
        except (OSError, AssertionError): return None
    with cf.ThreadPoolExecutor(3) as x: P = list(x.map(small, L))
    G = [(r, p) for r, p in zip(L, P) if p]; F = ImageFont.load_default(34); S = Image.new("RGB", (4 * 250, 300 * ((len(G) + 3) // 4) or 1), "white")
    for k, (r, p) in enumerate(G): p.thumbnail((240, 290)); x, y = k % 4 * 250 + 5, k // 4 * 300 + 5; S.paste(p, (x, y)); D = ImageDraw.Draw(S); D.rectangle([x, y, x + 40, y + 42], fill="black"); D.text((x + 10, y), str(k + 1), fill="white", font=F)
    S.save(out, quality=80); [print(f"{k}. {r['title']}" + (f"   ({r['name']})" if r.get("name") else "")) for k, (r, _) in enumerate(G, 1)]
def jpeg(b):   # some sources send WebP
    if b[:4] != b"RIFF": return b
    import io; from PIL import Image; o = io.BytesIO(); Image.open(io.BytesIO(b)).convert("RGB").save(o, "JPEG", quality=92); return o.getvalue()
def fit(f, most=1600):   # some sources send 20 megapixels
    from PIL import Image, ImageOps; x = Image.open(f)
    if x.width > most * 1.25: ImageOps.exif_transpose(x).convert("RGB").resize((most, round(ImageOps.exif_transpose(x).height * most / ImageOps.exif_transpose(x).width))).save(f, quality=90)
if __name__ == "__main__":
    if sys.argv[1] == "sheet": sheet(sys.argv[2], sys.argv[3], "everyday" in sys.argv[4:])
    elif sys.argv[1] == "find":
        for q in sys.argv[2:]:
            print("##", q); time.sleep(1)
            for r in [row(p) for p in sorted(query(generator="search", gsrsearch=q + " filetype:bitmap", gsrnamespace=6, gsrlimit=30), key=lambda p: p["index"])]:
                if OK.match(r["licence"]) and min(r["w"], r["h"]) >= 700: print(f"  {r['title'][:100]}   {r['w']}x{r['h']}  {r['mb']} MB  {r['licence']}")
    elif sys.argv[1] == "cat":
        for q in sys.argv[2:]:
            print("##", q); time.sleep(1); sub = ask("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(dict(action="query", format="json", list="categorymembers", cmtitle="Category:" + q, cmtype="subcat", cmlimit=60)))["query"]["categorymembers"]
            for r in map(row, (p for p in query(generator="categorymembers", gcmtitle="Category:" + q, gcmtype="file", gcmlimit=50) if "imageinfo" in p)):
                if OK.match(r["licence"]) and min(r["w"], r["h"]) >= 700: print(f"  {r['title'][:100]}   {r['w']}x{r['h']}  {r['mb']} MB  {r['licence']}")
            if sub: print("  inside:", " | ".join(x["title"][9:] for x in sub))
    elif sys.argv[1] == "nasa":
        for q in sys.argv[2:]:
            print("##", q); time.sleep(1)
            for x in ask("https://images-api.nasa.gov/search?" + urllib.parse.urlencode(dict(q=q, media_type="image", page_size=8)))["collection"]["items"]: v = x["data"][0]; print(f"  nasa:{v['nasa_id']}   {v['title'][:80]}   {v.get('date_created', '')[:10]}")
    else:
        d = sys.argv[2] + "/art"; os.makedirs(d, exist_ok=True); f = d + "/sources.json"; S = json.load(open(f, encoding="utf-8")) if os.path.exists(f) else {}
        for a in sys.argv[3:]:
            n, t = a.split("=", 1)
            if t.startswith("file:"):   # the person's own photo
                from PIL import Image, ImageOps; o = f"{d}/{n}.jpg"; x = ImageOps.exif_transpose(Image.open(t[5:])).convert("RGB"); x.thumbnail((1920, 1920)); x.save(o, quality=92); S[n + ".jpg"] = dict(title="own photo", licence="own", page="own photo"); print(o); continue
            if t.startswith("pd:"):   # from the app's own list (pack.py); usually fetched already
                import pack, shutil; i = t[3:]; assert re.fullmatch(r"[0-9a-f-]{36}(\.jpg)?", i), t; q = pack.fetch(i, os.path.dirname(os.path.abspath(sys.argv[2])) + "/pictures", 60); assert q, "photo not reachable"; o = f"{d}/{n}.jpg"; shutil.copy(q, o); S[n + ".jpg"] = dict(title=t, licence="CC0", page=pack.url(i)); print(o); continue
            r = nasa(t[5:]) if t.startswith("nasa:") else ov_row(ask(OV + urllib.parse.quote(t[3:].split()[0]) + "/")) if t.startswith("ov:") else row(next(iter(query(titles="File:" + t)))); assert OK.match(r["licence"]), (t, r["licence"]); b = jpeg(ask(r["url"], True)); assert b[:2] == b"\xff\xd8" or b[:4] == b"\x89PNG", "not a picture"
            o = f"{d}/{n}." + ("jpg" if b[:2] == b"\xff\xd8" else "png"); open(o, "wb").write(b); fit(o); S[os.path.basename(o)] = {k: r[k] for k in ("title", "licence", "page")}; print(o, len(b) // 1000, "KB"); time.sleep(1)
        json.dump(S, open(f, "w", encoding="utf-8"), indent=1, ensure_ascii=False)

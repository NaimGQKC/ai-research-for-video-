"""Free pictures for the cutaways, no account and no key.   photos.py find "words" ["more words" ...]      prints candidates from Wikimedia Commons (public domain / CC0 only), nothing is saved
photos.py cat "Category name" ...      lists one category of Wikimedia Commons (and names its sub-categories); works also when their search is overloaded
photos.py nasa "words" ...      the same in NASA's own library (its photos are free to use, but not to suggest that NASA backs you)
photos.py get DIR name="File title.jpg" | name=nasa:ID ...      saves the named ones to DIR/art/name.jpg, at most 1600 px wide, and writes DIR/art/sources.json (title, licence, page) for the credits"""
import json, os, re, sys, time, urllib.error, urllib.parse, urllib.request
OK = re.compile(r"^(public domain|cc0|pd)", re.I)
def ask(u, raw=False):   # a busy server is asked again later, politely; an error is never taken for "nothing found"
    for wait in (15, 45, 0):
        try:
            r = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "free-photo-search/1.0"}), timeout=40).read(); e = None if raw else json.loads(r)
            if raw or "error" not in e: return r if raw else e
            e = e["error"].get("info")
        except urllib.error.HTTPError as x: e = x; assert x.code in (429, 503), x
        if wait: time.sleep(wait)
    sys.exit(f"the photo library is busy: {e}")
def query(**k): return ask("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(dict(action="query", format="json", prop="imageinfo", iiprop="url|size|extmetadata", iiurlwidth=1600, iiextmetadatafilter="LicenseShortName|Artist", **k))).get("query", {}).get("pages", {}).values()
def row(p): i = p["imageinfo"][0]; return dict(title=p["title"][5:], w=i["width"], h=i["height"], mb=round(i["size"] / 1e6, 2), licence=i["extmetadata"].get("LicenseShortName", {}).get("value", "?"), url=i.get("thumburl") or i["url"], page=i["descriptionurl"])
def nasa(i):
    u = [x["href"].replace("http://", "https://") for x in ask("https://images-api.nasa.gov/asset/" + urllib.parse.quote(i))["collection"]["items"]]; u = next(x for k in ("~large.jpg", "~medium.jpg", "~orig.jpg") for x in u if x.endswith(k)); return dict(title=i, licence="Public domain (NASA)", url=urllib.parse.quote(u, safe=":/~"), page="https://images.nasa.gov/details/" + i)
if __name__ == "__main__":
    if sys.argv[1] == "find":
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
            n, t = a.split("=", 1); r = nasa(t[5:]) if t.startswith("nasa:") else row(next(iter(query(titles="File:" + t)))); assert OK.match(r["licence"]), (t, r["licence"]); b = ask(r["url"], True); assert b[:2] == b"\xff\xd8" or b[:4] == b"\x89PNG", "not a picture"
            o = f"{d}/{n}." + ("jpg" if b[:2] == b"\xff\xd8" else "png"); open(o, "wb").write(b); S[os.path.basename(o)] = {k: r[k] for k in ("title", "licence", "page")}; print(o, len(b) // 1000, "KB"); time.sleep(1)
        json.dump(S, open(f, "w", encoding="utf-8"), indent=1, ensure_ascii=False)

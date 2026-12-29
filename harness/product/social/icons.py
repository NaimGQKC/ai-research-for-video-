"""One illustration for a word card, found by the words themselves; no AI, any trade, English and Spanish.   icons.py check TREE.json  |  icons.py "SENTENCE" ... [--es]
The list is icons.txt: add a line for your own trade.  A first try took every word of the Unicode picture dictionary; about a third were wrong ("dies" gave a dice, "book a flight" gave books), so only clear words are listed.
Pictures: Fluent Emoji by Microsoft (MIT); a picture is fetched the first time it is needed and then kept."""
import os, re, sys, unicodedata, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); URL = "https://raw.githubusercontent.com/microsoft/fluentui-emoji/main/"
plain = lambda t: " ".join(re.findall(r"[a-zñ0-9]+", unicodedata.normalize("NFC", "".join(c for c in unicodedata.normalize("NFD", t.lower()) if unicodedata.category(c) != "Mn" or c == "\u0303"))))
path = lambda n: f"assets/{n}/Color/{n.lower().replace(' ', '_')}_color.svg"
def table(lang):
    T = {}
    for l in open(HERE + "/icons.txt", encoding="utf-8"):
        q = l.strip().split("|")
        if len(q) == 3 and l[0] != "#": T.update({plain(w): q[0] for w in q[1 + (lang == "es")].split(",") if w.strip()})
    return T
def find(words, lang="en"):   # [(position of the word, path in the library)], best first: the last one is mostly the point of the sentence
    T = table(lang); w = [plain(re.sub(r"['’]s$", "", x.strip(".,;:?!"))) for x in words]; hit = [(i, T[" ".join(w[i:i + n])]) for i in range(len(w)) for n in (1, 2, 3, 4) if i + n <= len(w) and " ".join(w[i:i + n]) in T]; return [(i, path(n)) for i, n in reversed(hit)]
def fetch(p, folder):   # the picture on this computer, or None without internet: then the card stays without one
    f = f"{folder}/{os.path.basename(p)}"; os.makedirs(folder, exist_ok=True)
    if not os.path.exists(f):
        try: x = urllib.request.urlopen(urllib.request.Request(URL + urllib.request.quote(p), headers={"User-Agent": "research-script/1.0"}), timeout=8).read()
        except OSError: return None
        if not x.lstrip().startswith(b"<svg") or b"<script" in x.lower(): return None
        open(f, "wb").write(x)
    return f
if __name__ == "__main__":
    if sys.argv[1] == "check":
        import json; have = {x["path"] for x in json.load(open(sys.argv[2]))["tree"]}; names = [l.split("|")[0] for l in open(HERE + "/icons.txt", encoding="utf-8") if l[0] != "#"]; print(len(names), "pictures; not in the library:", [n for n in names if path(n) not in have])
    else:
        for w in [a for a in sys.argv[1:] if a[:2] != "--"]: print(f"{w:60}", ", ".join(p.split("/")[1] for _, p in find(w.split(), "es" if "--es" in sys.argv else "en")) or "-")

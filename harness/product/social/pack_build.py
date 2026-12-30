"""Builds the searchable list of free photos that the app carries (doc 107): pack_build.py OUT.db part.parquet [part.parquet ...]
Source: PD12M (Spawning, list under CDLA-Permissive-2.0): 12.4 million pictures marked public domain or CC0, each with a description, on a server meant for bulk use.
Kept: CC0 only (its owner gave it away; "public domain mark" is only somebody's opinion), from Wikimedia Commons, big enough for a phone screen, not described as art, old, printed or a specimen; at most CAP with the same opening words, or half the list would be butterflies and churches."""
import collections, re, sqlite3, sys
import pyarrow.parquet as pq
CAP = 150
NOT = re.compile(r"(for sale|sold|real estate|for rent|to let) sign|sign (that )?(reads|says)|\brealt(or|y)|phone number|business card|campaign sign|\bnaked|\bnude|corpse|swastika|\bnazi|topless|black and white|sepia|old photo|vintage photo|painting|drawing|sketch|illustration|engraving|cartoon|comic|poster|logo|diagram|chart|graph\b|\bmap\b|statue|sculpture|\bcoins? with|stamp|manuscript|document|piece of paper|newspaper|book cover|page of|screenshot|text that reads|with text|written on|there is text|contains text|\bflag\b|emblem|coat of arms|icon\b|white background|black background|museum|specimen|herbarium|barcode|microscop|fossil|x-ray|scan\b|digital art|render|computer generated|graphic|mosaic|stained glass|relief|carving|plaque|gravestone|tombstone|collage|naked|nude|topless|lingerie|bikini|underwear|blood|corpse|dead\b|weapon|swastika|nazi", re.I)
START = re.compile(r"^(the|this) (image|photo|picture|photograph) (shows|is of|features|depicts|displays|captures|contains)( us)?\s*", re.I)
STOP = set("a an the of on in at to with and is are it its two three four several some large small group standing sitting top next other surrounded by".split())


def main(out, parts):
    db = sqlite3.connect(out); db.execute("pragma journal_mode=off"); db.execute("pragma synchronous=off")
    db.execute("create table if not exists done(part text primary key)"); db.execute("create virtual table if not exists p using fts5(words, id unindexed, w unindexed, h unindexed, tokenize='porter unicode61', detail=column)")
    seen = collections.Counter(k for (x,) in db.execute("select words from p") for k in [head(x)]); n = 0
    for f in parts:
        import os; name = os.path.basename(f)
        if db.execute("select 1 from done where part=?", (name,)).fetchone(): continue
        t = pq.read_table(f, columns=["url", "caption", "width", "height", "license", "source"]).to_pydict(); add = []
        for u, c, w, h, l, s in zip(*t.values()):
            if s != "Wikimedia Commons" or not l or "/zero/" not in l or not c or min(w or 0, h or 0) < 900 or max(w, h) > 2.2 * min(w, h) or NOT.search(c) or not u.endswith((".jpeg", ".jpg")): continue
            c = START.sub("", c); k = head(c)
            if seen[k] >= CAP: continue
            seen[k] += 1; add.append((c[:260].rsplit(" ", 1)[0], u.rsplit("/", 1)[1].rsplit(".", 1)[0] + ("" if u.endswith(".jpeg") else ".jpg"), w, h))
        db.executemany("insert into p(words, id, w, h) values(?,?,?,?)", add); db.execute("insert into done values(?)", (name,)); db.commit(); n += len(add); print(name, len(add), "kept", flush=True)
    print(db.execute("select count(*) from p").fetchone()[0], "photos", round(os.path.getsize(out) / 1e6), "MB")


def head(c): return " ".join([w for w in re.findall(r"[a-z]+", c.lower()) if w not in STOP][:2])


if __name__ == "__main__": main(sys.argv[1], sys.argv[2:])

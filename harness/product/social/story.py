"""Is the script a story, and is it written to be spoken?   story.py DIR|story.json ...      only reads the words, before any voice or picture is made; stops nothing
Rules and their basis: docs/research/81-storytelling.md, section 4.  E = some evidence (borrowed from ads, films, articles), G = our guess, O = the owner's wish or our own rule.  No study shows that a script that follows them keeps more people."""
import json, os, re, sys
TURN = {"but", "so", "then", "though", "until", "except", "instead", "still", "yet"}; ME = r"\bI (sold|bought|had|met|worked|found|lost|saw|went)\b|\bmy (client|buyer|seller|customer)s?\b"; ASK = r"\b(send|share|tell|go check|go look|check|look for|read|ask|follow|comment|save|know (someone|anyone))\b"
def rules(lines):
    t = " ".join(lines); S = [s.strip() for s in re.split(r"(?<=[.?!])\s+", t) if s.strip()]; W = lambda s: re.findall(r"[\w'’-]+", s); n = [len(W(s)) for s in S]; w = [x.lower() for x in W(t)]; at = [i for i, x in enumerate(w) if x in TURN]; gap = max(b - a for a, b in zip([0] + at, at + [len(w)])); end = " ".join(S[-3:])
    num = len(re.findall(r"\d[\d,.]*|\b(?:hundred|thousand|million)\b", t)); key = {x.lower() for x in W(S[0]) if len(x) > 3} - {"there's", "that's", "this", "that", "your", "with", "from", "they"}; stem = lambda x: x.rstrip("s'")
    return [("G", "60 to 90 words", 60 <= len(w) <= 90, len(w)), ("G", "first sentence at most 13 words", n[0] <= 13, n[0]), ("E", "no announcing (let me tell you, did you know, in this video)", not re.search(r"let me tell|did you know|in this video|today i", t, re.I), ""), ("E", "no exclamation marks (acted voice)", "!" not in t, t.count("!")),
            ("E", "short sentences: 9 words on average, 16 at most", sum(n) / len(n) <= 9.5 and max(n) <= 16, f"{sum(n) / len(n):.1f}, longest {max(n)}"), ("E", "at least 3 turns, one of them 'but'", len(at) >= 3 and "but" in w, " ".join(w[i] for i in at)), ("G", "never more than 30 words without a turn (10 s)", gap <= 30, gap), ("O", "no 'and then'", "and then" not in t.lower(), ""),
            ("E", "spoken wording: at least 2 contractions", len(re.findall(r"\w[’'](?:s|t|re|ve|d|ll|m)\b", t)) >= 2, len(re.findall(r"\w[’'](?:s|t|re|ve|d|ll|m)\b", t))), ("E", "at most 3 numbers", num <= 3, num), ("E", "ends on the viewer or somebody they know", bool(re.search(r"\b(you|your|you're|you'd|someone|somebody|anyone)\b", end, re.I)), ""), ("G", "asks for one thing at the end", bool(re.search(ASK, end, re.I)), ""),
            ("G", "last lines pick up a word of the first", bool({stem(x) for x in key} & {stem(x.lower()) for x in W(end)}), ""), ("O", "no invented experience of the speaker", not re.search(ME, t, re.I), "")]
if __name__ == "__main__":
    for d in sys.argv[1:]:
        s = json.load(open(d if d.endswith(".json") else d + "/story.json", encoding="utf-8")); no = set(s.get("hooks", [])[1:]); R = rules([x["say"] for x in s["scenes"] if x["id"] not in no and x.get("say")]); print(f"{os.path.basename(os.path.abspath(d))}: {sum(r[2] for r in R)} of {len(R)}")
        for g, a, ok, v in R:
            if not ok or len(sys.argv) == 2: print(f"  {'ok  ' if ok else 'LOOK'} {g}  {a:62} {v}")

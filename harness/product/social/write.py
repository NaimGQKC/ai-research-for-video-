"""Topic to story, step 0.   write.py DIR "topic"  [--notes FACTS.txt] [--check]
Asks the Claude program that is already installed on this computer (it uses its owner's own plan; nothing else is sent than the topic and the notes) for three openings, one body and the shots, and writes DIR/story.json.
Every number and claim must come from the notes: the prompt says so, and any number in the script that is not in the notes stops the program.  --check only tests an existing DIR/draft.json (for a story written by hand or by another model).
Photos: put them into DIR/art first (photos.py); the writer then sees their names and titles from DIR/art/sources.json and uses them as full pictures, behind drawings and above the face in the opening.
Word positions are given as words, not as numbers, because models count badly; they are looked up here."""
import argparse, json, os, re, shutil, subprocess, sys
import sys as _s; _s.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import icons, shots, tv_paths
import story as TELL   # the story rules of doc 81; the first script written to them is the one the owner would post (v15)
ARTS = dict(date="month, day, note", number="to (a number), pre, post, note", list="title, items (2 to 4 texts of at most 26 letters), bad (true for mistakes)", versus="a [label, number], b [label, number], pre, post", words="lines (2 to 4 very short texts)", alarm="items (4 to 8 names of at most 12 letters that light up as warnings), note", page="head (2 very short lines of a headline), note (at most 20 letters)", ruling="top (who decides), lines (2 or 3 short lines), stamp (one word)", switch="name, from, to (a switch that is thrown)", tower="share (0 to 1: part of the windows that is lit), all (true: all lights go on), big (text such as 23%), note")
NEED = dict(number=1, page=1, versus=2, alarm=1, switch=1, tower=1)
RULES = """You write short vertical videos in which one real person talks to the camera. Return ONE JSON object and nothing else.

{"hooks": [{"say": "...", "headline": "at most 4 words", "kind": "claim|question|confession|challenge"}, two more, each of another kind],
 "body": [{"say": "one or two short sentences", "shots": [{"from": "first word of the shot", "show": "face"} or {"from": "...", "show": "art", "art": "number", ...}]}],
 "post": "two sentences for the text under the post, ending in a question"}

Who it is for, decided before anything else: ONE kind of person and what worries them right now ("people about to sell their first home, afraid to ask the wrong price"), not "everybody".
- Pick the story for that person: somebody in it makes the mistake, or finds the way out, that the viewer is facing. A nice story about a stranger is not enough.
- By the second sentence of the body at the latest the viewer hears that it is about them: "you" or "your", with their situation in it ("so if you're selling, don't copy him"). The end gives them one thing they can do this week.

Where the story comes from, best first (what people stop for is somebody doing something, not a topic):
1. A real moment of the speaker, told by themself: somebody said or did something at work, it went wrong, it made them angry, it surprised them.
2. Something that is happening in the speaker's own streets now: a new rule, works, a shop that closes, what things cost there.
3. Only if there is nothing else: a famous person or a story from far away.
Local: if the speaker serves people nearby (estate agent, dentist, bakery, hairdresser, plumber), name the neighbourhood, street or town in the opening or the first line of the body, and in the headline or the post. Not the country, not "your area". Put in one thing that only people from there know. Never a customer's name or exact address, or anything else by which neighbours would know who it was.

What makes it human and not a neat AI text:
- Something can be lost: money, time, pride, a person. - The speaker takes a side that somebody in the trade would argue with. - One odd, exact detail that nobody would make up. - Somebody speaks, in their own words. - No tidy moral: it may end a bit unsolved. - Blame a habit, never a named person and never the viewer.
Such a detail, quote or loss must come from the notes. If it is missing, ask for it; never make it up.

Script: ONE true story, told the way you tell it to a friend. Not a list of facts.
- Hook: 6 to 13 words, one sentence, spoken in under 4 seconds. The odd result at once, with one part missing. No greeting, no "let me tell you", no "did you know", no "in this video", no question that can be answered with no.
- All three hooks must lead into the same body.
- Body: 50 to 72 words in 4 or 5 lines. First what makes it real, then a turn, then a bigger turn, then the answer to the hook, late. Join the steps with "but", "so", "then", never with "and then"; at least one real turn with "but".
- Short sentences: 9 words on average, never more than 16. At most three numbers in the whole script. No exclamation marks at all.
- Last line: what it means for the viewer or somebody they know, with exactly one request ("tell your agent first", "send this to somebody who ...").
- "I" and "my client" only for what the speaker really lived and told themself. In every other story the speaker was not there: no "I sold", no "my client".
- Spoken English: contractions, short words, no lists of adjectives, no "game changer", "unlock", "dive in", "let that sink in", no dashes, no emojis. Numbers up to one hundred as words.
- Use ONLY facts, numbers and names from the notes. If the notes are thin, make the video about fewer things. Never invent an example, a client or a quote.

Shots
- Keep it calm: 3 or 4 drawings or photos in the whole body, each on screen for 7 to 12 spoken words (never under 5, never over 13). Everything else is the face.
- The face has about half of all spoken words, opening included, never more than 58 percent: every second of face costs half a minute of computing. It comes back at least three times in the body, says the main turn itself, and always has the last shot.
- Every drawing shows exactly what is being said at that moment. Do not use the same kind of drawing twice in a row.
- "from" is a word (or two words) of this line, exactly as written there; the first shot of a line starts at its first word.
- "mark" is a list of words of this line at which something in the drawing happens: for number the word on which it lands; for list one word per item; for versus one per bar; for words one per line of text.
- tone: blue, red, green, dark, paper or yellow; change it between drawings.
Kinds of drawing and their fields: """ + "; ".join(f"{k}: {v}" for k, v in ARTS.items())
clean = lambda w: re.sub(r"[^\w']", "", w).lower()


def photos(d):
    f = d + "/art/sources.json"; return {os.path.splitext(k)[0]: (k, v["title"]) for k, v in json.load(open(f, encoding="utf-8")).items() if os.path.exists(f"{d}/art/{k}")} if os.path.exists(f) else {}
def tell(P): return "" if not P else f"""

Photos you can use (name: title)
{chr(10).join(f"- {k}: {t}" for k, (_, t) in P.items())}
- A photo shot is {{"from": "...", "show": "pic", "file": name, "label": "at most 20 letters, or leave it out"}}. Use 1 to 3 of them, each only where the words say what the photo shows. The label must be true for that photo.
- "photo": name in a hook puts that photo above the face: take the most surprising one.
- "back": name in a drawing puts the photo, darkened, behind it."""


def where(line, q, start=0):   # number of the first word of q in the line
    W, q = [clean(w) for w in line.split()], [clean(w) for w in str(q).split()]
    for i in range(start, len(W) - len(q) + 1):
        if W[i:i + len(q)] == q: return i
    raise ValueError(f'"{" ".join(q)}" is not in the line "{line}"')


def story(d, notes, P={}, lang="en", sample="me_lively", own=False, openings=3):   # own: the person told the story about themself, so "I sold" is true
    err, used = [], {}; no = lambda x: x in err or err.append(x)   # every problem is collected, so that a draft is repaired in one go
    def pic(k):
        if k not in P: no(f"there is no photo called '{k}'"); return k
        used[k] = "art/" + P[k][0]; return k
    def word(l, name, q, start):
        try: return where(l, q, start)
        except ValueError: no(f'{name}: "{q}" is not a word of this line' + (" after the shot before it" if start else "") + f'; the line is "{l}"'); return start
    text = " ".join([h["say"] for h in d["hooks"]] + [b["say"] for b in d["body"]]); shown = text + " " + json.dumps(d["body"]); num = lambda t: re.findall(r"\d+", re.sub(r"(?<=\d)[,.](?=\d{3}\b)", "", t)); have = set(num(notes)) | {str(int(q[0])) for t in [notes.split()] for i in range(len(t)) for q in [shots.number(t[i:i + 2])] if q}   # "$29 million" in the facts allows 29,000,000 on a drawing
    for n in sorted({n for n in num(shown) if n not in have and int(n) > 10}): no(f"the number {n} is not in the facts: add the fact with its source, or leave the number out")
    for w in ("—", "–", "game changer", "unlock", "dive in", "did you know"): w in text.lower() and no(f'not wanted: "{w}"')
    if len(d["hooks"]) != openings: no(f"exactly {openings} hook{'s are' if openings > 1 else ' is'} needed")
    n = sum(len(b["say"].split()) for b in d["body"])
    if not 45 <= n <= 78: no(f"the body has {n} words, 50 to 72 are wanted")
    for h in d["hooks"]:
        for r in TELL.rules([h["say"]] + [b["say"] for b in d["body"]], lang):   # the guesses (G) are only printed by story.py
            if not r[2] and r[0] in "EO" and not (own and "experience" in r[1]): no("the script needs: " + r[1] + (f" (now {r[3]})" if r[3] != "" else ""))
    S, H = dict(scenes=[], hooks=[], shots=[], post=d["post"]), []
    for k, h in enumerate(d["hooks"]):
        i = "a" + ("" if not k else str(k + 1)); S["hooks"].append(i); S["scenes"].append(dict(id=i, say=h["say"]))
        if not 5 <= len(h["say"].split()) <= 17: no(f'hook {k + 1} has {len(h["say"].split())} words, 6 to 13 are wanted')
        S["shots"].append(dict(at=[i, 0], show="face", zoom=[1.0, 1.12], title=[h["headline"]], titlebig=0, titley=350, sfx=["thud"]) if not h.get("photo") else dict(at=[i, 0], show="split", files=[pic(h["photo"])], zoom=[1.0, 1.06], title=[h["headline"]], titlebig=0, titley=800, sfx=["thud"]))
    for k, b in enumerate(d["body"]):
        i = chr(98 + k); S["scenes"].append(dict(id=i, say=b["say"])); last = -1
        for j, s in enumerate(b["shots"]):
            me = f"body line {k + 1}, shot {j + 1}"; p = 0 if not j else word(b["say"], me, s["from"], last + 1); last = p; h = dict(at=[i, p], show=s["show"])
            if s["show"] == "face": z = 1.0 + .1 * (len(H) % 3); h["zoom"] = [round(z, 2), round(z + .07, 2)]
            elif s["show"] == "pic":
                pic(s.get("file")); q = len(H) % 2; h.update(files=[s.get("file")], cam=[[.5, .5, 1.0 + .3 * q], [.5, .5, 1.3 - .3 * q]], **({"label": s["label"]} if s.get("label") else {}))
            elif s["show"] == "art":
                if s.get("art") not in ARTS: no(f'{me}: unknown drawing "{s.get("art")}", known are {", ".join(ARTS)}'); H.append(h); continue
                h.update({q: v for q, v in s.items() if q not in ("from", "show", "mark")}); m = s.get("mark") or []; m = [m] if isinstance(m, str) else m; h["mark"], c = [], p; s.get("back") and pic(s["back"])
                for q in m: c = word(b["say"], me + ", mark", q, c); h["mark"].append([i, c])
                if s.get("icon") and s["art"] == "words":   # an illustration above the words; without internet the card stays as it is
                    f = icons.fetch(str(s["icon"]), tv_paths.WORK + "emoji/svg") if re.fullmatch(r"assets/[A-Za-z0-9 -]+/Color/[a-z0-9_-]+_color\.svg", str(s["icon"])) else None
                    if f: h["icon"] = "icon_" + os.path.basename(f)[:-10]; used[h["icon"]] = f
                    else: h.pop("icon")
                need = {**NEED, "list": len(s.get("items", [])), "words": len(s.get("lines", [])), "ruling": len(s.get("lines", [])) + 1}.get(s["art"], 0)
                if len(h["mark"]) != need: no(f'{me}: the drawing {s["art"]} needs {need} marks (words of the line at which its parts appear), not {len(h["mark"])}')
                v = [s.get("to")] if s["art"] == "number" else [(s.get(x) or ["", None])[-1] for x in "ab"] if s["art"] == "versus" else []
                if any(isinstance(x, bool) or not isinstance(x, (int, float)) for x in v): no(f'{me}: {"to" if s["art"] == "number" else "a and b"} must be {"a number" if s["art"] == "number" else "[label, number]"}, without quotes')
            else: no(f'{me}: unknown shot "{s["show"]}"')
            H.append(h)
    if H[-1]["show"] != "face": no("the last shot must be the face")
    if not 5 <= len(H) <= 11: no(f"{len(H)} shots in the body, 6 to 10 are wanted")
    calm = [h for h in H if h["show"] != "face"]; L = {x["id"]: len(x["say"].split()) for x in S["scenes"]}
    long = [L[h["at"][0]] - h["at"][1] if nx["at"][0] != h["at"][0] else nx["at"][1] - h["at"][1] for h, nx in zip(H, H[1:] + [dict(at=[""])])]; first = len(d["hooks"][0]["say"].split()); face = (first + sum(w for h, w in zip(H, long) if h["show"] == "face")) / (first + sum(long))
    if not .4 <= face <= .58: no(f"the face speaks {face:.0%} of the words, about half is wanted, at most 58%: let a drawing or photo {'start earlier, last longer or be added' if face > .5 else 'be shorter'}")   # owner, 29 December: less face, less computing
    if any(w > 13 and h["show"] != "face" for h, w in zip(H, long)): no("a drawing or photo stands for more than 13 words; let the face take over earlier")
    if not 2 <= len(calm) <= 4: no(f"{len(calm)} drawings and photos in the body, 2 to 4 are wanted")
    for h, nx in zip(H, H[1:]):
        w = (nx["at"][1] if nx["at"][0] == h["at"][0] else L[h["at"][0]]) - h["at"][1]
        if h["show"] != "face" and w < 5: no(f"body line {ord(h['at'][0]) - 97}: the drawing or photo that starts at word {h['at'][1] + 1} is over after {w} words; let it start earlier or last longer, at least 5 words")
    if sum(h["show"] == "face" and (not i or H[i - 1]["show"] != "face") for i, h in enumerate(H)) < 3: no("the face must come back at least three separate times in the body, with drawings or photos between")
    if err: raise ValueError("; ".join(err) if len(err) == 1 else f"{len(err)} problems: " + "; ".join(f"({k}) {x}" for k, x in enumerate(err, 1)))
    S["shots"] += H; S["images"] = used; S["sample"] = sample; S.update({"lang": lang} if lang != "en" else {})
    if len(S["hooks"]) == 1: del S["hooks"]   # one opening is one video
    return S


if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("dir"); a.add_argument("topic", nargs="?", default=""); a.add_argument("--notes"); a.add_argument("--check", action="store_true"); a = a.parse_args(); os.makedirs(a.dir, exist_ok=True)
    notes = open(a.notes, encoding="utf-8").read() if a.notes else ""; f = a.dir + "/draft.json"; P = photos(a.dir); say = f"{RULES}{tell(P)}\n\nTopic: {a.topic}\n\nNotes (the only facts you may use):\n{notes or '(none: use no numbers and no claims that need a source)'}"
    for go in range(1 if a.check else 3):
        if not a.check:
            e = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDE")}; r = subprocess.run([shutil.which("claude"), "-p", "--output-format", "text", "--disallowedTools", "*"], input=say, capture_output=True, text=True, encoding="utf-8", timeout=300, env=e, cwd=a.dir)
            m = re.search(r"\{.*\}", r.stdout, re.S)
            if not m: sys.exit("no answer from the writer: " + (r.stdout + r.stderr)[-500:])
            open(f, "w", encoding="utf-8").write(m[0])
        try: S = story(json.load(open(f, encoding="utf-8")), notes + " " + a.topic + " " + " ".join(t for _, t in P.values()), P); break
        except (ValueError, KeyError, TypeError) as x: print("draft", go + 1, "sent back:", x, flush=True); say += f"\n\nYour last answer was refused: {x}. Send the whole corrected JSON object."
    else: sys.exit("no usable draft")
    json.dump(S, open(a.dir + "/story.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    for s in S["scenes"]: print(s["id"], "|", s["say"])
    for h in S["shots"]: print("  ", h["at"], h["show"], h.get("art", ""), h.get("title", ""))

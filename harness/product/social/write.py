"""Topic to story, step 0.   write.py DIR "topic"  [--notes FACTS.txt] [--check]
Asks the Claude program that is already installed on this computer (it uses its owner's own plan; nothing else is sent than the topic and the notes) for three openings, one body and the shots, and writes DIR/story.json.
Every number and claim must come from the notes: the prompt says so, and any number in the script that is not in the notes stops the program.  --check only tests an existing DIR/draft.json (for a story written by hand or by another model).
Photos: put them into DIR/art first (photos.py); the writer then sees their names and titles from DIR/art/sources.json and uses them as full pictures, behind drawings and above the face in the opening.
Word positions are given as words, not as numbers, because models count badly; they are looked up here."""
import argparse, json, os, re, shutil, subprocess, sys
ARTS = dict(date="month, day, note", number="to (a number), pre, post, note", list="title, items (2 to 4 texts of at most 26 letters), bad (true for mistakes)", versus="a [label, number], b [label, number], pre, post", words="lines (2 to 4 very short texts)", alarm="items (4 to 8 names of at most 12 letters that light up as warnings), note", switch="name, from, to (a switch that is thrown)", tower="share (0 to 1: part of the windows that is lit), all (true: all lights go on), big (text such as 23%), note")
NEED = dict(number=1, versus=2, alarm=1, switch=1, tower=1)
RULES = """You write short vertical videos in which one real person talks to the camera. Return ONE JSON object and nothing else.

{"hooks": [{"say": "...", "headline": "at most 4 words", "kind": "claim|question|confession|challenge"}, two more, each of another kind],
 "body": [{"say": "one or two short sentences", "shots": [{"from": "first word of the shot", "show": "face"} or {"from": "...", "show": "art", "art": "number", ...}]}],
 "post": "two sentences for the text under the post, ending in a question"}

Script
- Hook: 8 to 14 words, spoken in under 4 seconds. Say the surprising thing at once, concretely, without giving away the end. No greeting, no "did you know", no "in this video".
- All three hooks must lead into the same body.
- Body: 40 to 52 words in 3 to 5 lines. One idea. Every line makes the viewer want the next one. The answer to the hook comes before the last line.
- Last line: exactly one request to the viewer. Prefer "send this to somebody who ..." or a question that is easy to answer in the comments. It should lead back into the hook.
- Spoken English: contractions, short words, no lists of adjectives, no "game changer", "unlock", "dive in", "let that sink in", no dashes, no emojis. Numbers up to one hundred as words.
- Use ONLY facts, numbers and names from the notes. If the notes are thin, make the video about fewer things. Never invent an example, a client or a quote.

Shots
- 4 to 7 shots in the body together; the hook is always the face with the headline.
- The face has 40 to 60 percent of all time and always the last shot.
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
- A photo shot is {{"from": "...", "show": "pic", "file": name, "label": "at most 20 letters, or leave it out"}}. Use 2 to 4 of them, each only where the words say what the photo shows. The label must be true for that photo.
- "photo": name in a hook puts that photo above the face: take the most surprising one.
- "back": name in a drawing puts the photo, darkened, behind it."""


def where(line, q, start=0):   # number of the first word of q in the line
    W, q = [clean(w) for w in line.split()], [clean(w) for w in str(q).split()]
    for i in range(start, len(W) - len(q) + 1):
        if W[i:i + len(q)] == q: return i
    raise ValueError(f'"{" ".join(q)}" is not in the line "{line}"')


def story(d, notes, P={}):
    def pic(k):
        if k not in P: raise ValueError(f"there is no photo called {k}")
        used[k] = "art/" + P[k][0]; return k
    used = {}
    text = " ".join([h["say"] for h in d["hooks"]] + [b["say"] for b in d["body"]]); shown = text + " " + json.dumps(d["body"]); have = set(re.findall(r"\d+", re.sub(r"(?<=\d),(?=\d)", "", notes)))
    new = sorted({n for n in re.findall(r"\d+", re.sub(r"(?<=\d),(?=\d)", "", shown)) if n not in have and int(n) > 10}); bad = [w for w in ("—", "–", "game changer", "unlock", "dive in", "did you know") if w in text.lower()]
    if new: raise ValueError(f"numbers that are not in the notes: {', '.join(new)}")
    if bad: raise ValueError(f"not wanted: {', '.join(bad)}")
    if len(d["hooks"]) != 3: raise ValueError("three hooks are needed")
    n = sum(len(b["say"].split()) for b in d["body"])
    if not 34 <= n <= 60: raise ValueError(f"the body has {n} words, 40 to 52 are wanted")
    S, H = dict(scenes=[], hooks=[], shots=[], post=d["post"]), []
    for k, h in enumerate(d["hooks"]):
        i = "a" + ("" if not k else str(k + 1)); S["hooks"].append(i); S["scenes"].append(dict(id=i, say=h["say"]))
        if not 5 <= len(h["say"].split()) <= 17: raise ValueError(f'hook {k + 1} has {len(h["say"].split())} words')
        S["shots"].append(dict(at=[i, 0], show="face", zoom=[1.0, 1.12], title=[h["headline"]], titlebig=0, titley=350, sfx=["thud"]) if not h.get("photo") else dict(at=[i, 0], show="split", files=[pic(h["photo"])], zoom=[1.0, 1.06], title=[h["headline"]], titlebig=0, titley=370, sfx=["thud"]))
    for k, b in enumerate(d["body"]):
        i = chr(98 + k); S["scenes"].append(dict(id=i, say=b["say"])); last = -1
        for j, s in enumerate(b["shots"]):
            p = 0 if not j else where(b["say"], s["from"], last + 1); last = p; h = dict(at=[i, p], show=s["show"])
            if s["show"] == "face": z = 1.0 + .1 * (len(H) % 3); h["zoom"] = [round(z, 2), round(z + .07, 2)]
            elif s["show"] == "pic":
                pic(s["file"]); q = len(H) % 2; h.update(files=[s["file"]], cam=[[.5, .5, 1.0 + .3 * q], [.5, .5, 1.3 - .3 * q]], **({"label": s["label"]} if s.get("label") else {}))
            elif s["show"] == "art":
                if s.get("art") not in ARTS: raise ValueError(f'unknown drawing {s.get("art")}')
                h.update({q: v for q, v in s.items() if q not in ("from", "show", "mark")}); m = s.get("mark") or []; m = [m] if isinstance(m, str) else m; h["mark"], c = [], p; s.get("back") and pic(s["back"])
                for q in m: c = where(b["say"], q, c); h["mark"].append([i, c])
                need = {**NEED, "list": len(s.get("items", [])), "words": len(s.get("lines", []))}.get(s["art"], 0)
                if len(h["mark"]) != need: raise ValueError(f'{s["art"]} needs {need} marks, not {len(h["mark"])}')
                if s["art"] in ("number", "versus") and any(isinstance(v, str) for v in ([s["to"]] if s["art"] == "number" else [s["a"][1], s["b"][1]])): raise ValueError("a number must be a number, without quotes")
            else: raise ValueError(f'unknown shot {s["show"]}')
            H.append(h)
    if H[-1]["show"] != "face": raise ValueError("the last shot must be the face")
    if not 4 <= len(H) <= 8: raise ValueError(f"{len(H)} shots in the body, 4 to 7 are wanted")
    S["shots"] += H; S["images"] = used; return S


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

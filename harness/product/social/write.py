"""Topic to story, step 0.   write.py DIR "topic"  [--notes FACTS.txt] [--check]
Asks the Claude program that is already installed on this computer (it uses its owner's own plan; nothing else is sent than the topic and the notes) for three openings, one body and the shots, and writes DIR/story.json.
Every number and claim must come from the notes: the prompt says so, and any number in the script that is not in the notes stops the program.  --check only tests an existing DIR/draft.json (for a story written by hand or by another model).
Photos: put them into DIR/art first (photos.py); the writer then sees their names and titles from DIR/art/sources.json and uses them as full pictures, behind drawings and above the face in the opening.
Word positions are given as words, not as numbers, because models count badly; they are looked up here."""
import argparse, json, os, re, shutil, subprocess, sys
import sys as _s; _s.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import act, icons, shots, tv_paths
import story as TELL   # the story rules of doc 81; the first script written to them is the one the owner would post (v15)
ARTS = dict(date="month, day, note", number="to (a number), pre, post, note", list="title, items (2 to 4 texts of at most 26 letters), bad (true for mistakes)", versus="a [label, number], b [label, number], pre, post", words="lines (2 to 4 very short texts)", alarm="items (4 to 8 names of at most 12 letters that light up as warnings), note", page="head (2 very short lines of a headline), note (at most 20 letters)", ruling="top (who decides), lines (2 or 3 short lines), stamp (one word)", switch="name, from, to (a switch that is thrown)", tower="share (0 to 1: part of the windows that is lit), all (true: all lights go on), big (text such as 23%), note")
NEED = dict(number=1, page=1, versus=2, alarm=1, switch=1, tower=1)
RULES = """You write short vertical videos in which one real person talks to the camera. Return ONE JSON object and nothing else.

{"hooks": [{"say": "...", "headline": "at most 4 words", "kind": "claim|question|confession|challenge"}, two more, each of another kind],
 "body": [{"say": "one or two short sentences", "shots": [{"from": "first word of the shot", "show": "face"} or {"from": "...", "show": "art", "art": "number", ...}]}],
 "post": "two sentences for the text under the post, ending in a question"}

Who it is for, decided before anything else: ONE kind of person and what worries them right now ("people about to sell their first home, afraid to ask the wrong price"), not "everybody".
- By the second sentence of the body at the latest the viewer hears that it is about them: "you" or "your", with their situation in it ("so if you're selling, don't copy him"). The end gives them one thing they can do this week.

@KIND@

What makes it human and not a neat AI text:
- One thing in it that only insiders of this subject know (fans, colleagues, neighbours, people with the same hobby). - The speaker takes a side that somebody who knows the subject would argue with. - One odd, exact detail that nobody would make up. - Somebody speaks, in their own words. - No tidy moral: it may end a bit unsolved. - Blame a habit, never a named person and never the viewer.
If such a detail, quote or loss is missing, ask for it. If you made one up, say so to the user; it is their choice.

Script
- Hook: 6 to 13 words, one sentence, spoken in under 4 seconds, straight into it. No greeting, no "let me tell you", no "did you know", no "in this video", no question that can be answered with no.
- All three hooks must lead into the same body.
- Body: 3 to 5 lines, with the number of words that its kind asks for. Join the steps with "but", "so", "then", never with "and then".
- Short sentences: 9 words on average, never more than 16. At most three numbers in the whole script. No exclamation marks at all.
- Last line: what it means for the viewer or somebody they know, with exactly one request ("tell your agent first", "send this to somebody who ...").
- "I" and "my client" only if the speaker told it or asked for it that way. An opinion must be the speaker's own: take it from them, never make one up.
- Spoken English: contractions, short words, no lists of adjectives, no "game changer", "unlock", "dive in", "let that sink in", no dashes, no emojis. Numbers up to one hundred as words.
- Use ONLY facts, numbers and names from the notes. If the notes are thin, make the video about fewer things, or ask. Something made up belongs in the notes too, marked as made up, so that the user knows it before they post.

Shots
- Keep it calm: 3 or 4 drawings or photos in the whole body, each on screen for 7 to 12 spoken words (never under 5, never over 13). Everything else is the face.
- The face has about half of all spoken words, opening included, never more than 58 percent: every second of face costs half a minute of computing. It comes back at least three times in the body, says the main turn itself, and always has the last shot.
- Every drawing shows exactly what is being said at that moment. Do not use the same kind of drawing twice in a row.
- "from" is a word (or two words) of this line, exactly as written there; the first shot of a line starts at its first word.
- "mark" is a list of words of this line at which something in the drawing happens: for number the word on which it lands; for list one word per item; for versus one per bar; for words one per line of text.
- tone: blue, red, green, dark, paper or yellow; change it between drawings.
Kinds of drawing and their fields: """ + "; ".join(f"{k}: {v}" for k, v in ARTS.items())
KINDS = {   # what somebody can post.  Any subject.  The settings are proposals of doc 100d; only the story has been seen and liked by the owner
 "story": ("something happened, to them or to somebody else", "What happened, who was there, and what did they say?", "ONE story, told the way you tell it to a friend, not a list of facts. True or made up, as the user wants; what counts is that it is exciting. A real moment of the speaker is often the best one. Open with the odd result, one part missing. First what makes it real, then a turn, then a bigger turn, then the answer to the opening, late; at least one real turn with \"but\". Something can be lost: money, time, pride, a person. Somebody in it makes the mistake, or finds the way out, that the viewer is facing. Body 50 to 72 words."),
 "hype": ("somebody or something they admire", "Who, and which moment of them?", "ONE moment told as a story, not a list of records; at least one real turn with \"but\". Open with the part that is hardest to believe. Real pictures belong here. Body 50 to 72 words."),
 "opinion": ("a view, a rant, a verdict", "What do most people get wrong about it, and what would they answer you?", "Open with the claim itself, no run-up. Then why, with one concrete example; one fair line for the other side; end by standing by it, or by asking to be told that you are wrong. Sure, not shouting. Attack a habit or an idea, not a person. Body 35 to 72 words."),
 "explain": ("teach one thing, a tip, a how-to", "What can people do after this that they can't do now?", "Open with the result, or with the mistake most people make. ONE thing only, in the order in which it is done, one short sentence per step. The drawings show the steps. End with the one step to try today. Body 50 to 72 words."),
 "news": ("react to something that just came out", "Paste it. What do you think of it?", "Open with what changed. Then what it means for the viewer, then the speaker's own view; without a view of their own it is not worth making. Say what is not known yet. The post names the source. Not for a disaster that is still going on. Body 35 to 72 words."),
 "answer": ("answer a comment or a question", "Paste the comment. What is your answer?", "Open with the question, in the words it was asked. The answer comes in the very next sentence, then why, then when it is different. Never the name of the person who asked. Body 35 to 72 words."),
 "area": ("something in their own streets", "What is going on there, and what do people outside not know?", "Name the neighbourhood, street or town in the opening, the headline or the first line. Not the country, not \"your area\". Put in one thing that only people from there know. Never a customer's name or exact address, or anything else by which neighbours would know who it was. Body 50 to 72 words."),
 "announce": ("something new: a date, a launch, a change", "What does it change for people, and what nearly stopped it?", "Open with what changes for the viewer, never with \"proud to announce\". Then what, when and for whom, with the date on a drawing; one honest detail about how it came about. Body 28 to 55 words."),
}
def guide(kind=None):   # one kind for the writer, all of them for an AI that still has to choose
    if kind: return RULES.replace("@KIND@", f"What it is: {KINDS[kind][0]}.\n{KINDS[kind][2]}")
    return RULES.replace("@KIND@", "Kinds of post. Any subject is fine. Choose the kind that fits what the user wants to say, without asking them which; ask its question only if they have not answered it already:\n" + "\n".join(f"- {k} ({a}). Ask: \"{q}\" {t}" for k, (a, q, t) in KINDS.items()))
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


TURN = ("but", "then", "now", "so", "until", "pero", "entonces", "ahora", "hasta", "así")
def punches(S):   # the face comes a step closer on the word that turns the story: in the opening, once in the middle, on the last sentence; never more than three times
    say = {x["id"]: x["say"].split() for x in S["scenes"]}; hooks = S.get("hooks") or [S["scenes"][0]["id"]]; F = []
    for h, nx in zip(S["shots"], S["shots"][1:] + [None]):
        l, a = h["at"]; w = say[l]; e = nx["at"][1] if nx and nx["at"][0] == l else len(w)
        if h["show"] != "face" or e - a < 5: continue
        ends = [k + 1 for k in range(a + 1, e - 2) if re.search(r"[.,;:?!]$", w[k])]; turn = [k for k in range(a + 2, e - 1) if w[k].lower().strip("¿¡") in TURN]
        k = (ends[-1] if ends else e - 3) if l in hooks else (turn or [q for q in ends if re.search(r"[.?!]$", w[q - 1])] or [None])[0]
        if k: F.append((h, l, k))
    first = [f for f in F if f[1] in hooks]; rest = [f for f in F if f[1] not in hooks]
    for h, l, k in first + (rest if len(rest) < 3 else [rest[len(rest) // 2 - (len(rest) % 2 == 0)], rest[-1]]): h["punch"] = [l, k]; h["zoom"] = [1.0, 1.05]
def story(d, notes, P={}, lang="en", sample="me_lively", own=False, openings=3, kind="story"):   # own: the person told the story about themself, so "I sold" is true
    err, used = [], {}; no = lambda x: x in err or err.append(x)   # every problem is collected, so that a draft is repaired in one go
    def pic(k):
        if k not in P: no(f"there is no photo called '{k}'"); return k
        used[k] = "art/" + P[k][0]; return k
    def word(l, name, q, start):
        try: return where(l, q, start)
        except ValueError: no(f'{name}: "{q}" is not a word of this line' + (" after the shot before it" if start else "") + f'; the line is "{l}"'); return start
    text = " ".join([h["say"] for h in d["hooks"]] + [b["say"] for b in d["body"]]); shown = text + " " + json.dumps([{k: v for k, v in s.items() if k not in ("mark", "k0", "n", "ring", "span", "clock")} for b in d["body"] for s in b["shots"]]); num = lambda t: re.findall(r"\d+", re.sub(r"(?<=\d)[,.](?=\d{3}\b)", "", t)); have = set(num(notes)) | {str(int(q[0])) for t in [notes.split()] for i in range(len(t)) for q in [shots.number(t[i:i + 2])] if q}   # "$29 million" in the facts allows 29,000,000 on a drawing
    free = kind == "own"; few = kind not in ("story", "hype")   # few: fewer pictures and returns of the face are fine
    for n in [] if free else sorted({n for n in num(shown) if n not in have and int(n) > 10}): no(f"the number {n} is not in the facts: add the fact with its source, or leave the number out")
    for w in ("—", "–", "game changer", "unlock", "dive in", "did you know"): not free and w in text.lower() and no(f'not wanted: "{w}"')
    if len(d["hooks"]) != openings: no(f"exactly {openings} hook{'s are' if openings > 1 else ' is'} needed")
    n = sum(len(b["say"].split()) for b in d["body"])
    lo, hi = TELL.SHORT.get(kind, (45, 78))
    if not free and not lo <= n <= hi: no(f"the body has {n} words, {lo + 5} to {hi - 6} are wanted")
    for h in d["hooks"]:
        for r in TELL.rules([h["say"]] + [b["say"] for b in d["body"]], lang, kind):   # the guesses (G) are only printed by story.py
            if not r[2] and r[0] in "EO" and not (own and "experience" in r[1]): no("the script needs: " + r[1] + (f" (now {r[3]})" if r[3] != "" else ""))
    S, H = dict(scenes=[], hooks=[], shots=[], post=d["post"]), []
    for k, h in enumerate(d["hooks"]):
        i = "a" + ("" if not k else str(k + 1)); S["hooks"].append(i); S["scenes"].append(dict(id=i, say=h["say"]))
        if not free and not 5 <= len(h["say"].split()) <= 17: no(f'hook {k + 1} has {len(h["say"].split())} words, 6 to 13 are wanted')
        S["shots"].append(dict(at=[i, 0], show="face", zoom=[1.0, 1.12], sfx=["thud"], **(dict(title=[h["headline"]], titlebig=0, titley=350) if h["headline"] else {})) if not h.get("photo") else dict(at=[i, 0], show="split", files=[pic(h["photo"])], zoom=[1.0, 1.06], sfx=["thud"], **(dict(title=[h["headline"]], titlebig=0, titley=800) if h["headline"] else {})))
    for k, b in enumerate(d["body"]):
        i = chr(98 + k); S["scenes"].append(dict(id=i, say=b["say"])); last = -1
        for j, s in enumerate(b["shots"]):
            me = f"body line {k + 1}, shot {j + 1}"; p = 0 if not j else s["k0"] if isinstance(s.get("k0"), int) else word(b["say"], me, s["from"], last + 1); last = p; h = dict(at=[i, p], show=s["show"])
            if s["show"] == "face": z = 1.0 + .1 * (len(H) % 3); h["zoom"] = [round(z, 2), round(z + .07, 2)]
            elif s["show"] == "pic":
                pic(s.get("file")); q = len(H) % 2; h.update(files=[s.get("file")], cam=[[.5, .5, 1.0 + .3 * q], [.5, .5, 1.3 - .3 * q]], **({"label": s["label"]} if s.get("label") else {}))
            elif s["show"] == "art":
                if s.get("art") not in ARTS and s.get("art") not in act.KINDS: no(f'{me}: unknown drawing "{s.get("art")}", known are {", ".join(ARTS)}'); H.append(h); continue
                h.update({q: v for q, v in s.items() if q not in ("from", "show", "mark", "k0")}); m = s.get("mark") or []; m = [m] if isinstance(m, str) else m; h["mark"], c = [], p; s.get("back") and pic(s["back"])
                for q in m: c = q if isinstance(q, int) else word(b["say"], me + ", mark", q, c); h["mark"].append([i, c])
                if s.get("icon") and s["art"] in ("words", "number"):   # an illustration above the words; without internet the card stays as it is
                    f = icons.fetch(str(s["icon"]), tv_paths.WORK + "emoji/svg") if re.fullmatch(r"assets/[A-Za-z0-9 -]+/Color/[a-z0-9_-]+_color\.svg", str(s["icon"])) else None
                    if f: h["icon"] = "icon_" + os.path.basename(f)[:-10]; used[h["icon"]] = f
                    else: h.pop("icon")
                if s["art"] in act.KINDS: s.get("back") and s["art"] in act.PLAIN and h.pop("back"); H.append(h); continue   # planned by the tool, with its own marks
                need = {**NEED, "list": len(s.get("items", [])), "words": len(s.get("lines", [])), "ruling": len(s.get("lines", [])) + 1}.get(s["art"], 0)
                if len(h["mark"]) != need: no(f'{me}: the drawing {s["art"]} needs {need} marks (words of the line at which its parts appear), not {len(h["mark"])}')
                v = [s.get("to")] if s["art"] == "number" else [(s.get(x) or ["", None])[-1] for x in "ab"] if s["art"] == "versus" else []
                if any(isinstance(x, bool) or not isinstance(x, (int, float)) for x in v): no(f'{me}: {"to" if s["art"] == "number" else "a and b"} must be {"a number" if s["art"] == "number" else "[label, number]"}, without quotes')
            else: no(f'{me}: unknown shot "{s["show"]}"')
            H.append(h)
    if H[-1]["show"] != "face": no("the last shot must be the face")
    if not free and not (3 if few else 5) <= len(H) <= 12: no(f"{len(H)} shots in the body, {4 if few else 6} to 10 are wanted")
    calm = [h for h in H if h["show"] != "face"]; L = {x["id"]: len(x["say"].split()) for x in S["scenes"]}
    long = [L[h["at"][0]] - h["at"][1] if nx["at"][0] != h["at"][0] else nx["at"][1] - h["at"][1] for h, nx in zip(H, H[1:] + [dict(at=[""])])]; first = len(d["hooks"][0]["say"].split()); face = (first + sum(w for h, w in zip(H, long) if h["show"] == "face")) / (first + sum(long))
    if not free and not .24 <= face <= .58 and not (few and .58 < face <= .75 and face * (first + sum(long)) <= 42): no(f"the face speaks {face:.0%} of the words, a third to a half is wanted, at most 58%: let a drawing or photo {'start earlier, last longer or be added' if face > .4 else 'be shorter'}")   # owner, 29 December: less face, less computing
    if any(w > 13 and h["show"] != "face" for h, w in zip(H, long)): no("a drawing or photo stands for more than 13 words; let the face take over earlier")
    if not free and not 2 <= len(calm) <= 7: no(f"{len(calm)} drawings and photos in the body, 2 to 5 are wanted")
    for h, nx in zip(H, H[1:]):
        w = (nx["at"][1] if nx["at"][0] == h["at"][0] else L[h["at"][0]]) - h["at"][1]
        if h["show"] != "face" and w < (4 if h.get("art") in act.KINDS else 5): no(f"body line {ord(h['at'][0]) - 97}: the drawing or photo that starts at word {h['at'][1] + 1} is over after {w} words; let it start earlier or last longer, at least 5 words")
    if not free and sum(h["show"] == "face" and (not i or H[i - 1]["show"] != "face") for i, h in enumerate(H)) < (1 if few else 2): no(f"the face must come back at least {'once' if few else 'two separate times'} in the body, with drawings or photos between")
    if err: raise ValueError("; ".join(err) if len(err) == 1 else f"{len(err)} problems: " + "; ".join(f"({k}) {x}" for k, x in enumerate(err, 1)))
    S["shots"] += H; punches(S); S["images"] = used; S["sample"] = sample; S.update({"lang": lang} if lang != "en" else {}); S.update({"kind": kind} if kind != "story" else {})
    if len(S["hooks"]) == 1: del S["hooks"]   # one opening is one video
    return S


if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("dir"); a.add_argument("topic", nargs="?", default=""); a.add_argument("--notes"); a.add_argument("--kind", choices=KINDS, default="story"); a.add_argument("--check", action="store_true"); a.add_argument("--face", type=float, help="seconds of face, at least 5 (default: about half the video); later: facetime.py"); a = a.parse_args(); os.makedirs(a.dir, exist_ok=True)
    notes = open(a.notes, encoding="utf-8").read() if a.notes else ""; f = a.dir + "/draft.json"; P = photos(a.dir); say = f"{guide(a.kind)}{tell(P)}\n\nTopic: {a.topic}\n\nNotes (the only facts you may use):\n{notes or '(none: use no numbers and no claims that need a source)'}"
    for go in range(1 if a.check else 3):
        if not a.check:
            e = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDE")}; r = subprocess.run([shutil.which("claude"), "-p", "--output-format", "text", "--disallowedTools", "*"], input=say, capture_output=True, text=True, encoding="utf-8", timeout=300, env=e, cwd=a.dir)
            m = re.search(r"\{.*\}", r.stdout, re.S)
            if not m: sys.exit("no answer from the writer: " + (r.stdout + r.stderr)[-500:])
            open(f, "w", encoding="utf-8").write(m[0])
        try: S = story(json.load(open(f, encoding="utf-8")), notes + " " + a.topic + " " + " ".join(t for _, t in P.values()), P, kind=a.kind); break
        except (ValueError, KeyError, TypeError) as x: print("draft", go + 1, "sent back:", x, flush=True); say += f"\n\nYour last answer was refused: {x}. Send the whole corrected JSON object."
    else: sys.exit("no usable draft")
    if a.face: S["face_seconds"] = max(5, a.face)
    json.dump(S, open(a.dir + "/story.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    for s in S["scenes"]: print(s["id"], "|", s["say"])
    for h in S["shots"]: print("  ", h["at"], h["show"], h.get("art", ""), h.get("title", ""))

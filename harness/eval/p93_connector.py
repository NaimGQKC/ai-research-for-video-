"""Test of the connector as an AI program sees it (stdin/stdout, official client).  C:/Python314/python.exe p93_connector.py      dry: videos are checked and queued, not made"""
import asyncio, copy, json, os, sys
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); S = R + "/product/connector/server.py"; T = "C:/Users/anaim/ai-video-work/connector_test.json"
F = [{"source": "https://en.wikipedia.org/wiki/Stambovsky_v._Ackley", "fact": "In 1991 a New York appeals court (Stambovsky v. Ackley) let a buyer try to get his 32,500 dollar deposit back. The seller had told Reader's Digest that the house was haunted but did not tell the buyer. The first court had said no."}]
G = {"hooks": [{"say": "There's a house in New York that's legally haunted.", "headline": "Legally haunted"}], "body": [
  {"say": "A buyer put down his deposit, but nobody told him about the ghosts.", "shots": [{"from": "A", "show": "face"}, {"from": "deposit", "show": "art", "art": "words", "lines": ["Nobody told him"], "tone": "dark", "mark": ["ghosts"]}]},
  {"say": "The seller had already told a magazine. So he went to court, and he lost.", "shots": [{"from": "The", "show": "face"}, {"from": "So", "show": "art", "art": "ruling", "top": "First court", "lines": ["No money", "back"], "stamp": "Lost", "mark": ["court", "he", "lost"]}]},
  {"say": "Then he tried again. But this time the judges said, you told everyone it's haunted.", "shots": [{"from": "Then", "show": "face"}, {"from": "judges", "show": "art", "art": "words", "lines": ["You told everyone", "It's haunted"], "tone": "paper", "mark": ["told", "haunted"]}]},
  {"say": "So by law, it's haunted. He got another shot at his money.", "shots": [{"from": "So", "show": "art", "art": "words", "lines": ["Haunted", "by law"], "tone": "dark", "mark": ["law", "haunted"]}, {"from": "He", "show": "face"}]},
  {"say": "If your house has a story, tell your agent first.", "shots": [{"from": "If", "show": "face"}]}], "post": "A court once treated a house as haunted. Would you want to know?"}
ok = 0; bad = []
def check(n, c, v=""):
    global ok
    if c: ok += 1
    else: bad.append(n)
    print("ok  " if c else "FAIL", n, "|", str(v).replace("\n", " ")[:210])
async def main():
    async with stdio_client(StdioServerParameters(command=sys.executable, args=[S], env=dict(os.environ, TALKING_VIDEO_CONFIG=T))) as (r, w):
        async with ClientSession(r, w) as s:
            i = await s.initialize(); check("says how to work", "Never show the user the draft format" in i.instructions); L = (await s.list_tools()).tools; check("five actions", len(L) == 5, [t.name for t in L]); print("     size of all descriptions:", sum(len(t.description) + len(json.dumps(t.inputSchema)) for t in L), "letters")
            async def go(t, **k): a = await s.call_tool(t, k); return a.isError, "\n".join(getattr(c, "text", "<picture>") for c in a.content)
            e, t = await go("script_guide"); check("guide", not e and "ONE true story" in t and "me (en/es)" in t); e, t = await go("script_guide", language="es", like_this=True); check("guide in Spanish, like this one", "SPANISH FROM SPAIN" in t and "never what it says" in t)
            base = dict(topic="legally haunted house", facts=F, draft=G); e, good = await go("check_script", **base); check("a good draft is kept", not e and "script_id" in good and "legally haunted" in good, good); k = good.split("script_id: ")[1].split(".")[0]
            def ch(f): d = copy.deepcopy(G); f(d); return d
            for n, d, want in (("a number without a source", ch(lambda d: d["body"][4].update(say="If your house has a story, tell 45 agents first.")), "45"), ("exclamation mark", ch(lambda d: d["hooks"][0].update(say="There's a house in New York that's legally haunted!")), "exclamation"), ("photo that was not chosen", ch(lambda d: d["hooks"][0].update(photo="ghost")), "ghost"), ("too long", ch(lambda d: d["body"].insert(3, dict(say="But this went on and on. " * 5, shots=[{"from": "But", "show": "face"}]))), "words")):
                e, t = await go("check_script", **dict(base, draft=d)); check("refused: " + n, e and want in t, t)
            for n, d in (("only words, no pictures planned", ch(lambda d: [b.pop("shots") for b in d["body"]])), ("too much face", ch(lambda d: d["body"][0]["shots"].pop())), ("unknown drawing", ch(lambda d: d["body"][1]["shots"][1].update(art="hologram"))), ("last shot is not the face", ch(lambda d: d["body"][4]["shots"][0].update(show="art", art="words", lines=["Tell"], mark=["tell"])))):
                e, t = await go("check_script", **dict(base, draft=d)); j = "" if e else t.split("script_id: ")[1].split(".")[0]; J = {} if e else json.load(open(f"C:/Users/anaim/ai-video-work/videos_test/scripts/{j}.json", encoding="utf-8"))["story"]; check("repaired by the tool: " + n, not e and J["shots"][-1]["show"] == "face" and sum(h["show"] == "art" for h in J["shots"]) >= 2, t if e else [h.get("lines") or h["show"] for h in J["shots"]])
            e, t = await go("check_script", **dict(base, like_this_text="So he bought it. But this time the judges said, no way.")); check("refused: copied words", e and "Too close" in t, t); e, t = await go("check_script", **dict(base, who="somebody-else")); check("refused: unknown person", e and "No clip" in t, t)
            e, t = await go("check_script", **dict(base, photos={"../x": "a.jpg"})); check("refused: strange photo name", e, t); e, t = await go("video_status", id="../../secret"); check("refused: a path instead of an id", e and "no video" in t, t); own = ch(lambda d: d["body"][4].update(say="I sold a house like that. So tell your agent first.")); e, t = await go("check_script", **dict(base, draft=own)); check("refused: invented experience", e, t); e, t = await go("check_script", **dict(base, draft=own, own_story=True)); check("allowed when it is their own story", not e, t)
            e, t = await go("check_script", **dict(base, facts=[dict(F[0], source="general knowledge")])); check("a fact without a source is shown to the user", not e and "ask if it is true" in t, t[-160:])
            e, t = await go("check_script", **dict(base, draft=ch(lambda d: (d["body"][4].update(say="If your house has a story, tell 45 agents first."), d["body"][1]["shots"][1].update(art="hologram"), d["hooks"][0].update(photo="ghost"))))); check("faults come back together", e and all(x in t for x in ("45", "ghost", "problems")), t)
            for q in os.listdir(V := "C:/Users/anaim/ai-video-work/videos_test"): q.startswith(k) and __import__("shutil").rmtree(f"{V}/{q}")
            e, t = await go("make_video", script_id=k); check("starts", not e and "Started" in t, t); v = k; e, t = await go("make_video", script_id=k); check("the same script twice makes one video", not e and "already" in t, t); e, t = await go("make_video", script_id="never-seen-00000"); check("refused: unknown script", e and "check_script" in t, t); e, t = await go("make_video", script_id="../../connector"); check("refused: a path as script", e, t)
            e, t = await go("video_status", id=v); check("status", not e and "Waiting" in t, t); e, t = await go("video_status"); check("list", v in t, t); J = json.load(open(f"C:/Users/anaim/ai-video-work/videos_test/{v}/story.json", encoding="utf-8")); check("story for the maker", J["person"] == "me45f" and "hooks" not in J and J["sample"] == "me_lively" and J["shots"][0]["title"] == ["Legally haunted"], list(J))
    print(f"{ok} right, {len(bad)} wrong", bad)
asyncio.run(main())

"""Test of the connector as an AI program sees it (stdin/stdout, official client).  C:/Python314/python.exe p93_connector.py      dry: videos are checked and queued, not made"""
import asyncio, copy, json, os, sys
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); S = R + "/product/connector/server.py"; T = "C:/Users/anaim/ai-video-work/connector_test.json"
F = "In 1991 a New York appeals court (Stambovsky v. Ackley) let a buyer try to get his 32,500 dollar deposit back. The seller had told Reader's Digest that the house was haunted but did not tell the buyer. The first court had said no."
G = {"hooks": [{"say": "There's a house in New York that's legally haunted.", "headline": "Legally haunted"}], "body": [
  {"say": "A buyer put down his deposit, but nobody told him about the ghosts.", "shots": [{"from": "A", "show": "face"}]},
  {"say": "The seller had already told a magazine. So he went to court, and he lost.", "shots": [{"from": "The", "show": "art", "art": "words", "lines": ["Told a magazine", "Not the buyer"], "tone": "paper", "mark": ["seller", "magazine"]}, {"from": "So", "show": "face"}]},
  {"say": "Then he tried again. But this time the judges said, you told everyone it's haunted.", "shots": [{"from": "Then", "show": "face"}]},
  {"say": "So by law, it's haunted. He got another shot at his money.", "shots": [{"from": "So", "show": "art", "art": "words", "lines": ["By law", "It's haunted"], "tone": "dark", "mark": ["law", "haunted"]}, {"from": "He", "show": "face"}]},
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
            i = await s.initialize(); check("says how to work", "Never show the user the draft format" in i.instructions); L = (await s.list_tools()).tools; check("four actions", len(L) == 4, [t.name for t in L]); print("     size of all descriptions:", sum(len(t.description) + len(json.dumps(t.inputSchema)) for t in L), "letters")
            async def go(t, **k): a = await s.call_tool(t, k); return a.isError, "\n".join(getattr(c, "text", "<picture>") for c in a.content)
            e, t = await go("script_guide"); check("guide", not e and "ONE true story" in t and "me (en/es)" in t); e, t = await go("script_guide", language="es", like_this=True); check("guide in Spanish, like this one", "SPANISH FROM SPAIN" in t and "never what it says" in t)
            base = dict(topic="legally haunted house", facts=F, draft=G); e, good = await go("make_video", **base); check("a good draft starts", not e, good)
            def ch(f): d = copy.deepcopy(G); f(d); return d
            for n, d, want in (("a number without a source", ch(lambda d: d["body"][4].update(say="If your house has a story, tell 45 agents first.")), "45"), ("exclamation mark", ch(lambda d: d["hooks"][0].update(say="There's a house in New York that's legally haunted!")), "exclamation"), ("wrong word for a shot", ch(lambda d: d["body"][1]["shots"][1].update({"from": "Suddenly"})), "suddenly"), ("unknown drawing", ch(lambda d: d["body"][1]["shots"][0].update(art="hologram")), "hologram"), ("a mark is missing", ch(lambda d: d["body"][1]["shots"][0].update(mark=["seller"])), "marks"), ("last shot is not the face", ch(lambda d: d["body"][4]["shots"][0].update(show="art", art="words", lines=["Tell"], mark=["tell"])), "last shot"), ("photo that was not chosen", ch(lambda d: d["hooks"][0].update(photo="ghost")), "ghost"), ("too long", ch(lambda d: d["body"].insert(3, dict(say="But this went on and on. " * 5, shots=[{"from": "But", "show": "face"}]))), "words")):
                e, t = await go("make_video", **dict(base, draft=d)); check("refused: " + n, e and want in t, t)
            e, t = await go("make_video", **dict(base, like_this_text="So he bought it. But this time the judges said, no way.")); check("refused: copied words", e and "Too close" in t, t); e, t = await go("make_video", **dict(base, who="somebody-else")); check("refused: unknown person", e and "No clip" in t, t)
            e, t = await go("make_video", **dict(base, photos={"../x": "a.jpg"})); check("refused: strange photo name", e, t); e, t = await go("video_status", id="../../secret"); check("refused: a path instead of an id", e and "no video" in t, t); own = ch(lambda d: d["body"][4].update(say="I sold a house like that. So tell your agent first.")); e, t = await go("make_video", **dict(base, draft=own)); check("refused: invented experience", e, t); e, t = await go("make_video", **dict(base, draft=own, own_story=True)); check("allowed when it is their own story", not e, t)
            v = good.split("id: ")[1].split(".")[0]; e, t = await go("video_status", id=v); check("status", not e and "Waiting" in t, t); e, t = await go("video_status"); check("list", v in t, t); J = json.load(open(f"C:/Users/anaim/ai-video-work/videos_test/{v}/story.json", encoding="utf-8")); check("story for the maker", J["person"] == "me45f" and "hooks" not in J and J["sample"] == "me_lively" and J["shots"][0]["title"] == ["Legally haunted"], list(J))
    print(f"{ok} right, {len(bad)} wrong", bad)
asyncio.run(main())

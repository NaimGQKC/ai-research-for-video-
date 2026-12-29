"""Use the connector without an AI, for tests.   C:/Python314/python.exe call.py TOOL ARGS.json|{}   (TALKING_VIDEO_CONFIG picks the settings)"""
import asyncio, json, os, sys
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
async def main():
    a = sys.argv[2]; a = json.loads(a) if a.startswith("{") else json.load(open(a, encoding="utf-8"))
    async with stdio_client(StdioServerParameters(command=sys.executable, args=[os.path.dirname(os.path.abspath(__file__)) + "/server.py"], env=dict(os.environ))) as (r, w):
        async with ClientSession(r, w) as s:
            await s.initialize(); x = await s.call_tool(sys.argv[1], a); print("PROBLEM" if x.isError else "OK", *(getattr(c, "text", "<picture>") for c in x.content), sep="\n")
asyncio.run(main())

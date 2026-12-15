# Make the 10 test-sentence audio files with edge-tts (free). Only the public test sentences leave the machine.
# Usage: python make_audio.py OUT_DIR   (needs: pip install edge-tts)
import asyncio, csv, sys, pathlib, edge_tts
out = pathlib.Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
rows = list(csv.DictReader(open(pathlib.Path(__file__).with_name("sentences.tsv"), encoding="utf-8"), delimiter="\t"))
async def main():
    for r in rows:
        await edge_tts.Communicate(r["text"], r["voice"]).save(str(out / f"s{r['id']}_{r['lang']}.mp3"))
        print("ok", r["id"])
asyncio.run(main())

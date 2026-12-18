# Physio-style sentences -> mp3 -> 16 kHz wav, plus a face clip of the same length as each audio (face.mp4 looped).
# Only these public test sentences leave the machine (to the free edge-tts service).
# Usage: python make_physio_audio.py OUT_DIR FACE.mp4 FFMPEG
import asyncio, csv, pathlib, subprocess, sys
import edge_tts
out = pathlib.Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
face, ff = sys.argv[2], sys.argv[3]
rows = list(csv.DictReader(open(pathlib.Path(__file__).with_name("physio_sentences.tsv"), encoding="utf-8"), delimiter="\t"))
async def main():
    for r in rows:
        mp3, wav = out / f"{r['id']}_{r['lang']}.mp3", out / f"{r['id']}_{r['lang']}.wav"
        await edge_tts.Communicate(r["text"], r["voice"], rate=r["rate"]).save(str(mp3))
        subprocess.run([ff, "-y", "-loglevel", "error", "-i", str(mp3), "-ar", "16000", "-ac", "1", str(wav)], check=True)
        sec = float(subprocess.check_output([ff.replace("ffmpeg", "ffprobe"), "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(wav)]))
        subprocess.run([ff, "-y", "-loglevel", "error", "-stream_loop", "-1", "-i", face, "-t", f"{sec:.2f}", "-an",
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16", str(out / f"{r['id']}_{r['lang']}_face.mp4")], check=True)
        print("ok", r["id"], round(sec, 1), "s", flush=True)
asyncio.run(main())

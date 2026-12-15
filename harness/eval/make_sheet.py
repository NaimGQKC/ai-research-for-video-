"""Build a blind rating sheet (offline HTML + clips folder) for raters.
Usage: python make_sheet.py OUT_DIR ffmpeg_path label=video.mp4 [label=video.mp4 ...] [--anchors N]
 - Clips are shuffled and renamed (c01.mp4 ...). The secret mapping goes to OUT_DIR/KEY_private.csv (do NOT give to raters).
 - --anchors N adds N deliberately BAD clips (video of one sentence + audio of a different one) to check raters are paying attention.
Send raters the folder OUT_DIR/sheet (index.html + clips). Each rater clicks 'Download my answers' and sends back the CSV."""
import csv, json, pathlib, random, shutil, subprocess, sys
out = pathlib.Path(sys.argv[1]); ff = sys.argv[2]; args = sys.argv[3:]
n_anchor = 0
if "--anchors" in args:
    i = args.index("--anchors"); n_anchor = int(args[i+1]); del args[i:i+2]
items = [tuple(a.split("=", 1)) for a in args]            # (label, path)
sheet = out / "sheet"; clips = sheet / "clips"; clips.mkdir(parents=True, exist_ok=True)
paths = [pathlib.Path(p) for _, p in items]
entries = [(l, p) for (l, _), p in zip(items, paths)]
for k in range(n_anchor):                                  # mismatched audio anchors
    a, b = paths[k % len(paths)], paths[(k + 3) % len(paths)]
    tmp = out / f"anchor{k}.mp4"
    subprocess.run([ff, "-loglevel", "error", "-y", "-i", str(a), "-i", str(b), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-shortest", str(tmp)], check=True)
    entries.append((f"ANCHOR_bad_audio_{k}", tmp))
random.Random(7).shuffle(entries)
key = []
for i, (label, p) in enumerate(entries, 1):
    shutil.copy(p, clips / f"c{i:02d}.mp4"); key.append([f"c{i:02d}", label, str(p)])
with open(out / "KEY_private.csv", "w", newline="") as f:
    csv.writer(f).writerows([["clip", "label", "source"]] + key)
ids = [k[0] for k in key]
html = """<!doctype html><meta charset=utf-8><title>Video rating</title>
<style>body{font:16px system-ui;max-width:760px;margin:2em auto;padding:0 1em}video{width:100%%;border-radius:8px;background:#000}
.card{border:1px solid #ccc;border-radius:10px;padding:1em;margin:1.5em 0}label{margin-right:1em;white-space:nowrap}button{font-size:1.1em;padding:.6em 1.2em}</style>
<h1>Rate these short videos</h1>
<p>Each clip is an AI-made talking head. Watch with sound, then answer. Be honest: there are no right answers, and you are not judging the voice.</p>
<p><b>Your name or initials:</b> <input id=rater></p><div id=list></div>
<button onclick="dl()">Download my answers</button> <small>(then send me the downloaded file)</small>
<script>
const ids=%s, flags=[["lips_dont_close","Lips don't close on p/b/m"],["mouth_mushy","Mouth looks mushy/blurry"],["face_drifts","Face drifts or flickers"],["sounds_wrong","Mouth shapes don't match the sounds"]];
const L=document.getElementById('list');
ids.forEach((id,i)=>{L.insertAdjacentHTML('beforeend',`<div class=card><b>Clip ${i+1} of ${ids.length}</b><video controls preload=metadata src="clips/${id}.mp4"></video>
<p>Would you post this on your real-estate page? <br>`+[1,2,3,4,5].map(n=>`<label><input type=radio name=s_${id} value=${n}> ${n}</label>`).join('')+` <small>(1 = never, 5 = definitely)</small></p>
<p>Problems you notice:<br>`+flags.map(f=>`<label><input type=checkbox name=f_${id}_${f[0]}> ${f[1]}</label>`).join('<br>')+`</p></div>`)});
function dl(){const r=document.getElementById('rater').value.trim()||'anon';let rows=[['rater','clip','would_post_1to5',...flags.map(f=>f[0])]];
ids.forEach(id=>{const s=document.querySelector(`input[name=s_${id}]:checked`);rows.push([r,id,s?s.value:'',...flags.map(f=>document.querySelector(`input[name=f_${id}_${f[0]}]`).checked?1:0)])});
const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([rows.map(x=>x.join(',')).join('\\n')],{type:'text/csv'}));a.download='ratings_'+r+'.csv';a.click()}
</script>""" % json.dumps(ids)
(sheet / "index.html").write_text(html, encoding="utf-8")
print(f"sheet: {sheet}  clips: {len(ids)} (anchors: {n_anchor})  key: {out/'KEY_private.csv'}")

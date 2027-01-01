"""A person's face, voice and videos in cloud storage, so they do not live on one computer.
store.py keep ID     send this person and their videos
store.py fetch ID    bring them to this computer (what is here already and has the same size is left alone)
store.py forget ID   delete everything stored about them in the cloud
store.py drop ID VIDEO   delete one of their videos there
store.py list        who is stored, and how big
Where: TV_STORE = a folder, or s3://BUCKET for Cloudflare R2 and others that speak S3 (TV_STORE_URL = its address; the keys
AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY come from the environment and are never written down or printed here)."""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "product")); import tv_paths
import contextlib, glob, json, re, shutil, time

W = tv_paths.WORK
SETTINGS = os.environ.get("TALKING_VIDEO_CONFIG") or W + "connector.json"


def check(i):
    """An empty or odd name must never reach a delete: it would cover everybody."""
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,60}", i or ""): raise SystemExit("not a person's name: " + repr(i))
    return i


@contextlib.contextmanager
def alone(i):
    """One thing at a time for one person: a save that is still running must not put back what a delete has just removed.  (One server; more would need this in the store itself.)"""
    os.makedirs(W + "store_locks", exist_ok=True)
    with open(W + "store_locks/" + i, "a+") as f:
        for _ in range(3600):
            try: tv_paths.lock(f); break
            except OSError: time.sleep(.5)
        else: raise SystemExit("still busy with " + i)
        try: yield
        finally: tv_paths.unlock(f)


def forgotten(i): return W + "store_locks/" + i + ".forgotten"   # names are never used twice, so this stays for good


class Folder:
    def __init__(s, d): s.d = os.path.abspath(d).replace("\\", "/") + "/"
    def sizes(s, prefix):
        root = s.d + prefix
        return {os.path.join(a, f).replace("\\", "/")[len(s.d):]: os.path.getsize(os.path.join(a, f)) for a, _, F in os.walk(root) for f in F if not f.endswith(".part")}
    def put(s, f, key): os.makedirs(os.path.dirname(s.d + key), exist_ok=True); shutil.copyfile(f, s.d + key + ".part"); os.replace(s.d + key + ".part", s.d + key)
    def get(s, key, f): shutil.copyfile(s.d + key, f)
    def delete(s, keys):
        for k in keys: os.remove(s.d + k)
        for a, _, _ in sorted(os.walk(s.d), key=lambda x: -len(x[0])):
            if os.path.abspath(a) != os.path.abspath(s.d) and not os.listdir(a): os.rmdir(a)


class S3:
    def __init__(s, bucket):
        import boto3
        s.b = bucket; s.c = boto3.client("s3", endpoint_url=os.environ.get("TV_STORE_URL") or None, region_name=os.environ.get("TV_STORE_REGION", "auto"))
    def sizes(s, prefix):
        return {o["Key"]: o["Size"] for page in s.c.get_paginator("list_objects_v2").paginate(Bucket=s.b, Prefix=prefix) for o in page.get("Contents", [])}
    def put(s, f, key): s.c.upload_file(f, s.b, key)
    def get(s, key, f): s.c.download_file(s.b, key, f)
    def delete(s, keys):
        for k in range(0, len(keys), 1000):
            r = s.c.delete_objects(Bucket=s.b, Delete={"Objects": [{"Key": x} for x in keys[k:k + 1000]]})
            if r.get("Errors"): raise SystemExit(f"{len(r['Errors'])} files could not be deleted")


def where():
    t = os.environ.get("TV_STORE")
    if not t: raise SystemExit("set TV_STORE to a folder or to s3://BUCKET")
    return S3(t[5:].strip("/")) if t.startswith("s3://") else Folder(t)


def settings():
    with open(SETTINGS, encoding="utf-8") as f: return json.load(f)


def videos_dir(): return (settings().get("videos") or W + "videos").replace("\\", "/").rstrip("/") + "/"


def local_files(i, p):
    """Everything on this computer that belongs to one person, as name -> path.  Names are relative to the work folder, or videos/NAME/FILE."""
    names = {i, p.get("clip", i)}; samples = {*p.get("samples", {}).values(), *p.get("opening", {}).values()}
    F = [f for n in names for f in glob.glob(f"{W}store/{n}[._]*") + glob.glob(f"{W}seam/dump/{n}.npz")]
    F += [f for x in samples for f in glob.glob(f"{W}voice/ref/{x}.*") + glob.glob(f"{W}voice/ref/{x}_*")]
    out = {f.replace("\\", "/")[len(W):]: f for f in F}
    V = videos_dir()
    if os.path.exists(V + f"people/{i}.jpg"): out[f"videos/people/{i}.jpg"] = V + f"people/{i}.jpg"
    for story in glob.glob(V + "*/story.json"):
        d = os.path.dirname(story).replace("\\", "/"); name = os.path.basename(d)
        try:
            with open(story, encoding="utf-8") as f: whose = json.load(f).get("person")
        except (OSError, ValueError): continue
        if whose in names:
            for f in (f"{d}/{name}.mp4", story, f"{d}/state.json"):   # state.json: without it "My videos" does not list it
                if os.path.exists(f): out[f"videos/{name}/{os.path.basename(f)}"] = f
    return out


def local_path(name):
    if ".." in name.split("/") or name.startswith("/") or ":" in name: raise SystemExit("a stored name that points outside: " + name)
    return videos_dir() + name[7:] if name.startswith("videos/") else W + name


def keep(i):
    s = where()
    with alone(check(i)): return keep_now(s, i)


def keep_now(s, i):
    if os.path.exists(forgotten(i)): raise SystemExit(i + " was forgotten: not saved again")
    P = settings().get("people", {})
    if i not in P: raise SystemExit("nobody by that name here")
    p = dict(P[i]); base = f"people/{i}/"; have = s.sizes(base)
    if p.get("film"): p["film"] = p["film"].replace("\\", "/").replace(W, "{W}")
    sent = 0
    for name, f in local_files(i, P[i]).items():
        if have.get(base + "files/" + name) != os.path.getsize(f): s.put(f, base + "files/" + name); sent += os.path.getsize(f)
    t = W + f"store_{i}.tmp"
    with open(t, "w", encoding="utf-8") as o: json.dump(p, o, ensure_ascii=False)
    s.put(t, base + "person.json"); os.remove(t)   # last: a person counts as stored only when their files are there
    return sent


def repoint(f):
    """The face points name their film by its full address, which is another one on this computer."""
    import numpy as np
    with np.load(f) as z: d = dict(z)
    old = str(d.get("video", "")).replace("\\", "/")
    if "/store/" not in old or old == W + "store/" + old.rsplit("/store/", 1)[1]: return
    d["video"] = W + "store/" + old.rsplit("/store/", 1)[1]; np.savez(f + ".part.npz", **d); os.replace(f + ".part.npz", f)


def fetch(i):
    s = where(); base = f"people/{check(i)}/"; have = s.sizes(base)
    if base + "person.json" not in have: raise SystemExit("nobody by that name is stored")
    got = 0
    for key, size in have.items():
        if not key.startswith(base + "files/"): continue
        name = key[len(base) + 6:]; f = local_path(name)
        if not (os.path.exists(f) and os.path.getsize(f) == size):
            os.makedirs(os.path.dirname(f), exist_ok=True); s.get(key, f + ".part"); os.replace(f + ".part", f); got += size
        if name.startswith("seam/dump/"): repoint(f)
    t = W + f"store_{i}.tmp"; s.get(base + "person.json", t)
    with open(t, encoding="utf-8") as f: p = json.load(f)
    os.remove(t)
    if p.get("film"): p["film"] = p["film"].replace("{W}", W)
    J = settings() if os.path.exists(SETTINGS) else {}; J.setdefault("people", {})[i] = p
    with open(SETTINGS + ".part", "w", encoding="utf-8") as o: json.dump(J, o, ensure_ascii=False, indent=1)
    os.replace(SETTINGS + ".part", SETTINGS)
    return got


def forget(i):
    s = where()
    with alone(check(i)):
        open(forgotten(i), "w").close()   # first: whatever happens next, nothing saves them again
        keys = list(s.sizes(f"people/{i}/")); s.delete(keys); return len(keys)


def drop(i, video):
    """One video deleted by the person."""
    s = where()
    with alone(check(i)):
        keys = list(s.sizes(f"people/{i}/files/videos/{check_video(video)}/")); s.delete(keys); return len(keys)


def check_video(v):
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,90}", v or ""): raise SystemExit("not a video's name: " + repr(v))
    return v


def listing():
    out = {}
    for key, size in where().sizes("people/").items():
        i = key.split("/")[1]; n, b = out.get(i, (0, 0)); out[i] = (n + 1, b + size)
    return out


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["list"]:
        for i, (n, b) in sorted(listing().items()): print(f"{i:20} {n:4} files {b / 1e6:8.1f} MB")
    elif len(a) == 3 and a[0] == "drop": print(f"drop {a[2]}: {drop(a[1], a[2])} files deleted")
    elif len(a) == 2 and a[0] in ("keep", "fetch", "forget"):
        r = dict(keep=keep, fetch=fetch, forget=forget)[a[0]](a[1])
        print(f"{a[0]} {a[1]}: " + (f"{r} files deleted" if a[0] == "forget" else f"{r / 1e6:.1f} MB"))
    else: print(__doc__); sys.exit(2)

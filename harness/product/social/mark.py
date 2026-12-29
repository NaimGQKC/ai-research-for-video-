"""An invisible mark in the finished file: partly made with AI.   mark.py FILE.mp4 [read]
XMP packet with the IPTC term "compositeWithTrainedAlgorithmicMedia" (real recording, parts drawn by a model), in the uuid box that the XMP standard gives for MP4.  Picture and sound are not touched.
It is a statement, not a proof: apps that copy a video usually throw it away, and anybody can remove it.  A signed mark (C2PA) needs a certificate; not done."""
import struct, sys, uuid
ID = uuid.UUID("be7acfcb-97a9-42e8-9c71-999491e3afac").bytes; TYPE = "http://cv.iptc.org/newscodes/digitalsourcetype/compositeWithTrainedAlgorithmicMedia"
XMP = f"""<?xpacket begin="\ufeff" id="W5M0MpCehiHzreSzNTczkc9d"?><x:xmpmeta xmlns:x="adobe:ns:meta/"><rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#"><rdf:Description rdf:about="" xmlns:Iptc4xmpExt="http://iptc.org/std/Iptc4xmpExt/2008-02-29/" xmlns:dc="http://purl.org/dc/elements/1.1/"><Iptc4xmpExt:DigitalSourceType>{TYPE}</Iptc4xmpExt:DigitalSourceType><dc:description><rdf:Alt><rdf:li xml:lang="x-default">Voice and lip movements made with AI from the person's own recording.</rdf:li></rdf:Alt></dc:description></rdf:Description></rdf:RDF></x:xmpmeta><?xpacket end="w"?>""".encode()
def boxes(f):   # (kind, place, size) of the outer boxes; an error if the file does not add up
    f.seek(0, 2); end = f.tell(); p = 0
    while p < end:
        f.seek(p); n, k = struct.unpack(">I4s", f.read(8)); n = struct.unpack(">Q", f.read(8))[0] if n == 1 else end - p if n == 0 else n; f.seek(p + 8)
        if n < 8 or p + n > end: raise ValueError("not a whole mp4 file")
        yield k, p, n; p += n
def marked(path):
    with open(path, "rb") as f:
        for k, p, n in list(boxes(f)):
            if k == b"uuid": f.seek(p + 8); x = f.read(n - 8); return x[:16] == ID and TYPE.encode() in x
    return False
def mark(path):
    if marked(path): return
    with open(path, "r+b") as f:
        last = list(boxes(f))[-1]; f.seek(last[1])
        if struct.unpack(">I", f.read(4))[0] == 0: raise ValueError("the last box has no size")
        f.seek(0, 2); f.write(struct.pack(">I4s", 24 + len(XMP), b"uuid") + ID + XMP)
if __name__ == "__main__":
    if len(sys.argv) < 3: mark(sys.argv[1])
    print("marked as partly AI" if marked(sys.argv[1]) else "no mark")

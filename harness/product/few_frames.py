"""The mouth step holds a few pictures at a time instead of the whole clip (30 December: 17 s of face without a graphics card took 9.8 GB of memory, and every second of face more).
Only one small copy of each face stays (512 px, 8 bits, 0.8 MB a frame).  Film frames are read one by one, prepared pictures are made when they are asked for, finished ones are turned into 8 bits at once.  Same sums in the same order, so the result is the same to the bit.
Used by harness/eval/profile_latentsync.py; LS_LEAN=0 gives the old way back, for comparison."""
import os
import numpy as np, torch

def on(): return os.environ.get("LS_LEAN", "1") != "0"


class Film:
    """A video file that is read frame by frame; at most `most` frames."""
    def __init__(s, path): s.path, s.most = path, None
    def __iter__(s):
        import cv2; cap = cv2.VideoCapture(s.path); k = 0
        try:
            while s.most is None or k < s.most:
                ok, f = cap.read()
                if not ok: break
                yield cv2.cvtColor(f, cv2.COLOR_BGR2RGB); k += 1
        finally: cap.release()


def film_bgr(path, n):
    """The first n pictures of a video as cv2 gives them, one by one."""
    import cv2; c = cv2.VideoCapture(path)
    for k in range(n): ok, f = c.read(); assert ok, (path, k, n); yield f
    c.release()


def faces(self, film):   # stands in for LipsyncPipeline.affine_transform_video
    F, B, M = None, [], []
    for f in film:
        a, b, m = self.image_processor.affine_transform(f)
        if F is None: F = torch.empty((film.most, *a.shape), dtype=a.dtype)
        F[len(B)] = a; B.append(b); M.append(m)
    return F[:len(B)], B, M


def loop(self, chunks, film):   # stands in for LipsyncPipeline.loop_video: sound longer than the film runs the film back and forth
    n = film.most = len(chunks); F, B, M = self.affine_transform_video(film); m = len(B)
    if n > m: q = [k % (2 * m) for k in range(n)]; q = [k if k < m else 2 * m - 1 - k for k in q]; F, B, M = F[q], [B[k] for k in q], [M[k] for k in q]
    return np.zeros((n, 2, 2, 3), np.uint8), F, B, M   # the film itself is not needed any more: the product pastes the faces later, from the file


class Part:
    """One of the three things ImageProcessor.prepare_masks_and_masked_images gives (picture, picture with the mouth hidden, mask), made when asked for."""
    def __init__(s, prep, images, which, flip=False): s.prep, s.images, s.which, s.flip = prep, images, which, flip
    def __len__(s): return len(s.images)
    def __getitem__(s, q): r = s.prep(s.images[q])[s.which].half().cpu(); return 1 - r if s.flip else r
    def __rsub__(s, one): assert one == 1; return Part(s.prep, s.images, s.which, not s.flip)


class Pictures:
    """Finished pictures that come in pieces, once and in order."""
    def __init__(s, pieces, n): s.pieces, s.n = pieces, n
    def __len__(s): return s.n
    def __iter__(s):
        k = 0
        for p in s.pieces:
            for q in p: k += 1; yield q
        assert k == s.n, (k, s.n)
    @classmethod
    def __torch_function__(cls, f, types, args=(), kw=None):   # the pipeline joins its one piece with itself
        if f is torch.cat and len(args[0]) == 1: return args[0][0]
        return NotImplemented


def blended(psp, dec, pix, masks, device, dt):   # the real picture around the redrawn area
    def g():
        a = 0
        for d in dec.pieces: b = a + len(d); yield psp(d.to(device), pix[a:b], masks[a:b], device, dt).cpu(); a = b
    return Pictures(g(), len(dec))


def stacked(raw):   # list of (face, matrix) -> one block, the list is emptied on the way
    out = np.empty((len(raw), *raw[0][0].shape), np.uint8)
    for k in range(len(raw)):
        f = raw[k][0]
        if f.shape[:2] != out.shape[1:3]: import cv2; f = cv2.resize(f, out.shape[2:0:-1])
        out[k] = f; raw[k] = (None, raw[k][1])
    return out

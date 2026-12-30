"""Whatever is in front of the face (microphone, hair, hand, cup) stays as filmed.  The drawing model is shown the mouth from another moment (ref_map), so it does not know
about objects in front of this one and rubs them out.  Google's MediaPipe selfie_multiclass model (Apache-2.0) finds hair and "other things"; each found patch then
grows over neighbouring pixels of the same colour, because the model often marks only part of an object.  A patch that lies wholly inside the lips' outline is ignored (teeth or
tongue mistaken for an object must never bring the filmed mouth back).  Nothing is specific to a person.

python occluders.py FILMED.mp4 RAW.npz N OUT.npy    (latentsync16 python: it has mediapipe) writes the masks of the first N pictures, lined up like the drawn faces."""
import sys, cv2, numpy as np
import tv_paths

MODEL = tv_paths.WORK + "small/seg/selfie_multiclass_256x256.tflite"


def found(faces, reach=.07, alike=16.0, last=lambda m: m):
    """faces: the filmed pictures lined up like the drawn ones (n, H, W, 3), BGR.  They may come one by one.  Returns one soft mask (0..1) per picture, each passed through `last`."""
    import mediapipe as mp
    from mediapipe.tasks import python as T
    from mediapipe.tasks.python import vision
    S = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(base_options=T.BaseOptions(model_asset_buffer=open(MODEL, "rb").read()), output_category_mask=True))
    raw = []
    for f in faces:
        H, W = f.shape[:2]; k = S.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(f[..., ::-1]))).category_mask.numpy_view()
        seed = ((k == 1) | (k == 5)).astype(np.uint8); out = seed.copy(); lab = cv2.cvtColor(np.ascontiguousarray(f), cv2.COLOR_BGR2LAB).astype(np.float32)
        r = max(3, int(reach * W)) | 1; n, comp, stats, _ = cv2.connectedComponentsWithStats(seed)
        for c in range(1, n):
            if stats[c, cv2.CC_STAT_AREA] < W * H * .0004: continue
            me = (comp == c).astype(np.uint8); near = cv2.dilate(me, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (r, r))) > 0
            like = (np.linalg.norm(lab - np.median(lab[me > 0], axis=0), axis=2) < alike) & near
            _, grown = cv2.connectedComponents((like | (me > 0)).astype(np.uint8)); out[np.isin(grown, np.unique(grown[me > 0]))] = 1
        raw.append(out)
    n = len(raw); soft = lambda m: cv2.GaussianBlur(cv2.dilate(m, np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), 1.5)
    return [last(soft(np.max(raw[max(i - 1, 0):i + 2], axis=0))) for i in range(n)]   # one picture each way, so the edge does not blink


def put_back(made, filmed, mats, masks, mouths=None):
    """made, filmed: whole pictures.  mats: picture to lined-up face.  masks: from found().  mouths: the filmed lips' outline points per picture (picture coordinates)."""
    out = []
    for i, (v, f, M, m) in enumerate(zip(made, filmed, mats, masks)):
        a = cv2.warpAffine(np.asarray(m, np.float32) / (255 if m.dtype == np.uint8 else 1), M, (f.shape[1], f.shape[0]), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)
        if mouths is not None and a.any():
            lips = np.zeros(a.shape, np.uint8); cv2.fillPoly(lips, [np.round(mouths[i]).astype(np.int32)], 1); n, comp = cv2.connectedComponents((a > .05).astype(np.uint8))
            for c in range(1, n):
                if lips[comp == c].all(): a[comp == c] = 0
        a = a[..., None]; out.append((v * (1 - a) + f * a + .5).astype(np.uint8))
    return out


def keep(made, filmed, mats, size, mouths=None):
    """The two steps in one, where mediapipe is at hand.  size: (W, H) of the lined-up face."""
    al = np.stack([cv2.warpAffine(f, M, size, flags=cv2.INTER_CUBIC) for f, M in zip(filmed, mats)]); return put_back(made, filmed, mats, found(al), mouths)


if __name__ == "__main__":
    video, raw, n, out = sys.argv[1], np.load(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; H, W = raw["faces"].shape[1:3]; import few_frames
    np.save(out, np.stack(found((cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_CUBIC) for f, M in zip(few_frames.film_bgr(video, n), raw["mats"][:n])), last=lambda m: (m * 255 + .5).astype(np.uint8))))

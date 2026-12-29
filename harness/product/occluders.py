"""Whatever is in front of the face (microphone, hair, hand, cup) stays as filmed.  The drawing model is shown the mouth from another moment (ref_map), so it does not know
about objects in front of this one and rubs them out.  Google's MediaPipe selfie_multiclass model (Apache-2.0) finds hair and "other things"; each found patch then
grows over neighbouring pixels of the same colour, because the model often marks only part of an object.  Nothing is specific to a person.  Not yet in the app."""
import cv2, numpy as np, mediapipe as mp
from mediapipe.tasks import python as T
from mediapipe.tasks.python import vision

MODEL = "C:/Users/anaim/ai-video-work/small/seg/selfie_multiclass_256x256.tflite"


def found(faces, reach=.07, alike=16.0):
    """faces: the filmed pictures lined up like the drawn ones (n, H, W, 3), BGR.  Returns one soft mask (0..1) per picture."""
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
    n = len(raw); both = [np.max(raw[max(i - 1, 0):i + 2], axis=0) for i in range(n)]   # one picture each way, so the edge does not blink
    return [cv2.GaussianBlur(cv2.dilate(m, np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), 1.5) for m in both]


def keep(made, filmed, mats, size):
    """made, filmed: whole pictures.  mats: picture to lined-up face.  size: (W, H) of the lined-up face.  Returns `made` with the objects put back."""
    al = [cv2.warpAffine(f, M, size, flags=cv2.INTER_CUBIC) for f, M in zip(filmed, mats)]; out = []
    for v, f, M, m in zip(made, filmed, mats, found(np.stack(al))):
        a = cv2.warpAffine(m, M, (f.shape[1], f.shape[0]), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)[..., None]; out.append((v * (1 - a) + f * a + .5).astype(np.uint8))
    return out

"""68-point face landmarks (iBUG order, like DWPose keypoints[23:91]) and MuseTalk's face box, from MediaPipe.

Meant to replace DWPose (+ mmpose) and S3FD, whose weights rest on non-commercial data
(docs/research/lit/I1_commercial_licence_audit.md). Uses only the models inside the installed mediapipe
package (mp.solutions.face_mesh / face_detection); nothing is downloaded. Needs mediapipe, cv2, numpy.
Measured against DWPose in docs/research/lit/J1_mediapipe_landmarks.md. NOT wired into any pipeline.

    from landmarks_mp import LandmarksMP, face_box, COORD_PLACEHOLDER
    with LandmarksMP() as det:                 # tracking mode: consecutive frames of ONE video
        lm = det(frame_bgr)                    # (68, 2) float, full-frame pixels, or None
        box = face_box(lm, frame_bgr.shape)    # (x1, y1, x2, y2) ints, or COORD_PLACEHOLDER
    # still images or generated crops: LandmarksMP(static=True)

As with MuseTalk 1.5, the caller still adds the 10 px lower margin: y2 = min(y2 + 10, height).
Do not import musetalk.utils.preprocessing next to this: importing it loads DWPose and S3FD.
"""
import cv2
import numpy as np
import mediapipe as mp

# MediaPipe mesh index for each of the 68 iBUG points. "Right/left" = the SUBJECT's side (right = image left).
# Hand-set correspondence: MediaPipe has no official 68-point subset, so these points are close, not identical.
JAW = [162, 234, 93, 58, 172, 136, 149, 148, 152, 377, 378, 365, 397, 288, 323, 454, 389]  # 0-16, chin = 8
BROWS = [71, 63, 105, 66, 107, 336, 296, 334, 293, 301]                                    # 17-26
NOSE = [168, 197, 5, 4, 75, 97, 2, 326, 305]                                               # 27-30 bridge, 31-35 base
EYES = [33, 160, 158, 133, 153, 144, 362, 385, 387, 263, 373, 380]                         # 36-47
OUTER_LIPS = [61, 39, 37, 0, 267, 269, 291, 405, 314, 17, 84, 181]                         # 48-59
INNER_LIPS = [78, 82, 13, 312, 308, 317, 14, 87]                                           # 60-67
MP68 = JAW + BROWS + NOSE + EYES + OUTER_LIPS + INNER_LIPS
assert len(MP68) == 68

COORD_PLACEHOLDER = (0.0, 0.0, 0.0, 0.0)  # same "no face" marker as musetalk.utils.preprocessing


class LandmarksMP:
    """BGR frame -> (68, 2) float64 landmarks, or None if no face is found.

    static=False tracks from frame to frame (one instance per video; call reset() between videos).
    static=True runs face detection on every image (for unrelated images or crops).
    refine=True uses the attention mesh (closer mouth hull, more consistent on crops, same speed here; see J1).
    pad: replicate border added before detection, as a fraction of the image size (not needed on the crops tested).
    fallback=True: if the mesh finds nothing, find the face with the full-range detector (small or far faces),
    then run the mesh on an enlarged crop of it. n_fallback counts how often that succeeded.
    """

    def __init__(self, static=False, refine=True, pad=0.0, fallback=True, min_confidence=0.5):
        self.static, self.refine, self.pad, self.fallback, self.min_confidence = static, refine, pad, fallback, min_confidence
        self.n_fallback = 0
        self._mesh = self._new_mesh(static)
        self._crop_mesh = self._detector = None  # built only if the fallback is needed

    def _new_mesh(self, static):
        return mp.solutions.face_mesh.FaceMesh(static_image_mode=static, max_num_faces=1, refine_landmarks=self.refine,
                                               min_detection_confidence=self.min_confidence,
                                               min_tracking_confidence=self.min_confidence)

    @staticmethod
    def _run(mesh, bgr):
        res = mesh.process(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB))
        if not res.multi_face_landmarks:
            return None
        pts = res.multi_face_landmarks[0].landmark
        h, w = bgr.shape[:2]
        return np.array([(pts[i].x * w, pts[i].y * h) for i in MP68], np.float64)

    def __call__(self, frame_bgr):
        img, px, py = frame_bgr, 0, 0
        if self.pad:
            px, py = int(round(img.shape[1] * self.pad)), int(round(img.shape[0] * self.pad))
            img = cv2.copyMakeBorder(img, py, py, px, px, cv2.BORDER_REPLICATE)
        lm = self._run(self._mesh, img)
        if lm is None and self.fallback:
            lm = self._from_detector(img)
        return None if lm is None else lm - (px, py)

    def _from_detector(self, img):
        if self._detector is None:
            self._detector = mp.solutions.face_detection.FaceDetection(model_selection=1,
                                                                       min_detection_confidence=self.min_confidence)
            self._crop_mesh = self._new_mesh(True)
        res = self._detector.process(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
        if not res.detections:
            return None
        h, w = img.shape[:2]
        b = max((d.location_data.relative_bounding_box for d in res.detections), key=lambda r: r.width * r.height)
        cx, cy, side = (b.xmin + b.width / 2) * w, (b.ymin + b.height / 2) * h, 2.0 * max(b.width * w, b.height * h)
        x1, y1 = max(0, int(cx - side / 2)), max(0, int(cy - side / 2))
        x2, y2 = min(w, int(cx + side / 2)), min(h, int(cy + side / 2))
        if x2 - x1 < 2 or y2 - y1 < 2:
            return None
        lm = self._run(self._crop_mesh, img[y1:y2, x1:x2])
        if lm is None:
            return None
        self.n_fallback += 1
        return lm + (x1, y1)

    def reset(self):
        """Forget the tracked face (call between videos)."""
        self._mesh.reset()

    def close(self):
        for g in (self._mesh, self._crop_mesh, self._detector):
            if g is not None:
                g.close()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()


def face_box(lm68, shape=None):
    """MuseTalk's crop rule (get_landmark_and_bbox with bbox_shift 0) applied to 68 points.

    Left/right = min/max x, bottom = max y, top = as far above point 29 (nose bridge) as the bottom is below it,
    on int-truncated points. Returns COORD_PLACEHOLDER for no face or an empty box. MuseTalk falls back to the
    S3FD box when the left edge is negative; here the box is clipped instead (shape = frame.shape).
    """
    if lm68 is None:
        return COORD_PLACEHOLDER
    lm = np.asarray(lm68).astype(np.int32)
    half_y = int(lm[29, 1])
    bottom = int(lm[:, 1].max())
    x1, y1, x2, y2 = int(lm[:, 0].min()), max(0, 2 * half_y - bottom), int(lm[:, 0].max()), bottom
    x1 = max(0, x1)
    if shape is not None:
        x2, y2 = min(x2, shape[1]), min(y2, shape[0])
    if x2 - x1 <= 0 or y2 - y1 <= 0:
        return COORD_PLACEHOLDER
    return (x1, y1, x2, y2)

"""Face crop that does not depend on the chin or mouth.

MuseTalk v1.5 cuts the face down to the chin, so an open mouth makes a taller crop and tells the model the answer.
Here the crop is sized from the distance between the eyes and placed from the nose, which speech does not move.
The multipliers copy MuseTalk's typical crop size on the fine-tune video, so faces look the same size to the model.
"""
import numpy as np

def eyes_and_nose(pts):
    left, right = pts[36:42].mean(0), pts[42:48].mean(0)
    centre = (left + right) / 2
    return np.linalg.norm(right - left), centre[0], pts[29][1]


def fit_multipliers(landmarks, boxes):
    """boxes are MuseTalk crops including the 10 px bottom margin."""
    rows = []
    for pts, (x1, y1, x2, y2) in zip(landmarks, boxes):
        s, _, nose = eyes_and_nose(pts)
        rows.append(((x2 - x1) / 2 / s, (nose - y1) / s, (y2 - nose) / s))
    return tuple(float(v) for v in np.median(np.array(rows), axis=0))


def box(pts, multipliers, frame_w, frame_h):
    half_w, above, below = multipliers
    s, cx, nose = eyes_and_nose(pts)
    return (max(0, int(round(cx - half_w * s))), max(0, int(round(nose - above * s))),
            min(frame_w, int(round(cx + half_w * s))), min(frame_h, int(round(nose + below * s))))

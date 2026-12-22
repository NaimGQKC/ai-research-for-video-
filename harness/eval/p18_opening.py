"""P18 rule part 2: 90th percentile of inner-lip gap / mouth width per arm (mediapipe mesh), plus strict closed-frame share."""
import cv2, glob, json, numpy as np, mediapipe as mp
res = {}
for w in ("1.0", "1.5", "2.0"):
    vals = []
    for f in sorted(glob.glob(f"C:/Users/anaim/ai-video-work/p18/w{w}/m7_*.mp4")):
        cap = cv2.VideoCapture(f)
        with mp.solutions.face_mesh.FaceMesh(static_image_mode=False, max_num_faces=1) as fm:
            while True:
                ok, fr = cap.read()
                if not ok: break
                r = fm.process(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB))
                if not r.multi_face_landmarks: continue
                p = r.multi_face_landmarks[0].landmark; h, wd = fr.shape[:2]; P = lambda i: np.array([p[i].x * wd, p[i].y * h])
                vals.append(np.linalg.norm(P(13) - P(14)) / np.linalg.norm(P(61) - P(291)))
    v = np.array(vals); res["w" + w] = {"frames": len(v), "p90_opening": round(float(np.percentile(v, 90)), 3), "closed_share_below_0.05": round(float((v < 0.05).mean()), 3)}
json.dump(res, open("results/round3/p18_opening.json", "w"), indent=1); print(res)

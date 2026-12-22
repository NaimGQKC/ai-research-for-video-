import sys, numpy as np, cv2
cv2.setNumThreads(1); sys.path.append("C:/Users/anaim/ai-research-for-video-/harness/product"); sys.dont_write_bytecode=True
from landmarks_mp import LandmarksMP, face_box
d=np.load(sys.argv[1]+"/j1_en_driver.npz"); cap=cv2.VideoCapture("C:/Users/anaim/ai-video-work/ft/clips/en_driver.mp4"); n=0; mx=0
with LandmarksMP() as det:
    for i in range(20):
        ok,f=cap.read(); lm=det(f); mx=max(mx,np.abs(lm-d["refine"][i]).max()); n+=1
    print("refine default",det.refine,"frames",n,"max diff vs measured run px",mx,"box",face_box(lm,f.shape),"dw box",d["coords"][19].tolist())

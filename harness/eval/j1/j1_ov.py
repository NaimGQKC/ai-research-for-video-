import os, sys, numpy as np, cv2
cv2.setNumThreads(1)
S=sys.argv[1]; tiles=[]
for nm in ("es_jesus","es_jordi"):
    d=np.load(S+f"/j1_{nm}.npz"); cap=cv2.VideoCapture(f"C:/Users/anaim/ai-video-work/faces_proc/{nm}.mp4"); ok,f=cap.read(); cap.release()
    c=d["coords"][0]; 
    for x in d["dw"][0]: cv2.circle(f,(int(x[0]),int(x[1])),3,(0,0,255),-1)
    for x in d["refine"][0]: cv2.circle(f,(int(x[0]),int(x[1])),3,(0,255,0),-1)
    x1,y1,x2,y2=c.astype(int); w=x2-x1
    t=f[max(0,y1-w//4):y2+w//4, max(0,x1-w//4):x2+w//4]; tiles.append(cv2.resize(t,(500,int(t.shape[0]*500/t.shape[1]))))
H=max(t.shape[0] for t in tiles); cv2.imwrite(S+"/j1_overlay.png",np.hstack([np.pad(t,((0,H-t.shape[0]),(0,0),(0,0))) for t in tiles]))

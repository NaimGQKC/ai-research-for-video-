import sys, glob, os, numpy as np, cv2
cv2.setNumThreads(1); sys.path.append("C:/Users/anaim/ai-research-for-video-/harness/product"); sys.dont_write_bytecode=True
from landmarks_mp import face_box, MP68
S=sys.argv[1]; V={os.path.basename(p)[3:-4]:dict(np.load(p)) for p in sorted(glob.glob(S+"/j1_*.npz"))}
o=["### Per video (default setting: tracking, refine=True)","","| video | frames | face width px | mean diff all / mouth / jaw 4-12 (% face width) | box IoU mean | top edge / bottom edge shift (% box height, + = lower) | crop height ratio | mouth hull IoU mean | mouth-opening correlation | chin-motion correlation |","|---|---|---|---|---|---|---|---|---|---|"]
for n,d in V.items():
    c=d["coords"]; w=c[:,2]-c[:,0]; h=c[:,3]-c[:,1]; a=np.trunc(d["refine"]); dw=d["dw"]
    D=np.linalg.norm(a-dw,axis=2)/w[:,None]*100
    b=np.array([face_box(x,(1080,1920) if d["shape"][0]==0 else d["shape"]) for x in d["refine"]],float)
    inter=np.maximum(0,np.minimum(b[:,2],c[:,2])-np.maximum(b[:,0],c[:,0]))*np.maximum(0,np.minimum(b[:,3],c[:,3])-np.maximum(b[:,1],c[:,1]))
    iou=inter/((b[:,2]-b[:,0])*(b[:,3]-b[:,1])+w*h-inter)
    hi=[]
    for k in range(0,int(d["n"]),5):
        grow=max(3,int(7*w[k]/256)|1); p=dw[k,48:68]; q=a[k,48:68]; org=np.minimum(p.min(0),q.min(0)).astype(int)-grow; sz=np.maximum(p.max(0),q.max(0)).astype(int)-org+grow
        def m(x): z=np.zeros((sz[1],sz[0]),np.uint8); cv2.fillConvexPoly(z,cv2.convexHull((x-org).astype(np.int32)),1); return cv2.dilate(z,np.ones((grow,grow),np.uint8))>0
        x=m(p); y=m(q); hi.append((x&y).sum()/(x|y).sum())
    op=lambda x:(x[:,[65,66,67],1].mean(1)-x[:,[61,62,63],1].mean(1))/w
    ch=lambda x:(x[:,8,1]-x[:,27:36,1].mean(1))/w
    o.append(f"| {n} | {int(d['n'])} | {int(np.median(w))} | {D.mean():.1f} / {D[:,48:68].mean():.1f} / {D[:,4:13].mean():.1f} | {iou.mean():.3f} | {((b[:,1]-c[:,1])/h).mean()*100:+.1f} / {((b[:,3]-c[:,3])/h).mean()*100:+.1f} | {((b[:,3]-b[:,1])/h).mean():.3f} | {np.mean(hi):.2f} | {np.corrcoef(op(dw),op(a))[0,1]:.2f} | {np.corrcoef(ch(dw),ch(a))[0,1]:.2f} |")
A=np.load(S+"/j1_pp_refine.npy"); T=np.load(S+"/j1_pp_track.npy")
o+=["","### Per point (tracking, all 4797 frames; % is of DWPose box width on that frame)","","`dx, dy` = mean offset MediaPipe minus DWPose (+ = right / down). `resid` = mean distance left after removing each video's mean offset for that point (the frame-varying part).","","| iBUG | MP index | refine=True mean % | p95 % | mean px | p95 px | dx % | dy % | resid % | refine=False mean % | p95 % |","|---|---|---|---|---|---|---|---|---|---|---|"]
for i in range(68):
    r=A[i];t=T[i]
    o.append(f"| {i} | {MP68[i]} | {r[0]:.1f} | {r[1]:.1f} | {r[2]:.0f} | {r[3]:.0f} | {r[4]:+.1f} | {r[5]:+.1f} | {r[6]:.1f} | {t[0]:.1f} | {t[1]:.1f} |")
open(S+"/j1_tables.md","w",encoding="utf-8").write("\n".join(o)+"\n")
print("\n".join(o[:18]))

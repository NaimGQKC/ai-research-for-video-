import os, sys, glob, csv, ctypes
os.environ["OMP_NUM_THREADS"]="1"
k32=ctypes.windll.kernel32; k32.GetCurrentProcess.restype=ctypes.c_void_p
k32.SetPriorityClass.argtypes=[ctypes.c_void_p,ctypes.c_uint32]; k32.SetProcessAffinityMask.argtypes=[ctypes.c_void_p,ctypes.c_size_t]
h=k32.GetCurrentProcess(); k32.SetPriorityClass(h,0x4000); k32.SetProcessAffinityMask(h,0b11<<14)
import cv2, numpy as np
cv2.setNumThreads(1)
sys.path.append("C:/Users/anaim/ai-research-for-video-/harness/product"); sys.dont_write_bytecode=True
from landmarks_mp import LandmarksMP, face_box, COORD_PLACEHOLDER
S=sys.argv[1]; R="C:/Users/anaim/ai-video-work"
V={os.path.basename(p)[3:-4]:dict(np.load(p)) for p in sorted(glob.glob(S+"/j1_*.npz"))}
spk={n:n.replace("_driver","").replace("_real","") for n in V}
# 1) exploratory: offsets learned on OTHER speakers, applied to the held-out one (not in the module)
def box(x,d): return np.array(face_box(x,(1080,1920) if d["shape"][0]==0 else d["shape"]),float)
for var in ("track","refine"):
    P={}; E={}
    for n,d in V.items():
        w=(d["coords"][:,2]-d["coords"][:,0])[:,None,None]; P[n]=(np.trunc(d[var])-d["dw"])/w
        c=d["coords"]; s=np.stack([c[:,2]-c[:,0],c[:,3]-c[:,1]]*2,1); E[n]=(np.array([box(x,d) for x in d[var]])-c)/s
    D=[];I=[];EE=[];per=[]
    for n,d in V.items():
        others=[m for m in V if spk[m]!=spk[n]]
        off=np.mean([P[m].mean(0) for m in others],0); boff=np.mean([E[m].mean(0) for m in others],0)
        D.append(np.linalg.norm(P[n]-off,axis=2)*100)
        c=d["coords"]; s=np.stack([c[:,2]-c[:,0],c[:,3]-c[:,1]]*2,1); b=c+(E[n]-boff)*s; EE.append((b-c)/s*100)
        iw=np.maximum(0,np.minimum(b[:,2],c[:,2])-np.maximum(b[:,0],c[:,0])); ih=np.maximum(0,np.minimum(b[:,3],c[:,3])-np.maximum(b[:,1],c[:,1]))
        inter=iw*ih; I.append(inter/((b[:,2]-b[:,0])*(b[:,3]-b[:,1])+(c[:,2]-c[:,0])*(c[:,3]-c[:,1])-inter))
    D=np.concatenate(D);I=np.concatenate(I);EE=np.concatenate(EE)
    print("LOSO",var,"all68",D.mean().round(2),np.percentile(D,95).round(2),"mouth",D[:,48:68].mean().round(2),np.percentile(D[:,48:68],95).round(2),"jaw4-12",D[:,4:13].mean().round(2),
      "| box p95abs",np.percentile(np.abs(EE),95,0).round(2).tolist(),"IoU",I.mean().round(4),np.percentile(I,5).round(4))
# 2) robustness: small faces on a 1920x1080 canvas, and no-face images
cap=cv2.VideoCapture(R+"/ft/clips/en_driver.mp4"); fr=[]
for i in range(200):
    ok,f=cap.read()
    if i%20==0: fr.append(f)
cap.release()
fw=367
for target in (300,150,110,90,75,60,45,30):
    res={}
    for name,fb in (("mesh only",False),("with fallback",True)):
        det=LandmarksMP(static=True,fallback=fb); hit=0; err=[]
        for k,f in enumerate(fr):
            sm=cv2.resize(f,None,fx=target/fw,fy=target/fw,interpolation=cv2.INTER_AREA); can=np.full((1080,1920,3),127,np.uint8)
            hh=min(sm.shape[0],880); ww=min(sm.shape[1],1620); can[200:200+hh,300:300+ww]=sm[:hh,:ww]; lm=det(can)
            if lm is not None:
                hit+=1; ref=(V["en_driver"]["dw"][k*20])*target/fw+[300,200]; err.append(np.linalg.norm(lm-ref,axis=1).mean()/target*100)
        res[name]=(hit,len(fr),round(float(np.median(err)),1) if err else None); det.close()
    print("face width",target,"px:",res)
det=LandmarksMP(); rng=np.random.default_rng(0)
for nm,img in (("black",np.zeros((720,1280,3),np.uint8)),("noise",rng.integers(0,255,(256,256,3),np.uint8))):
    lm=det(img); print(nm,"->",lm,face_box(lm)==COORD_PLACEHOLDER)
det.close()
# 3) generated mouths: crops cut from existing pipeline outputs (640-wide H.264, so a proxy for the raw 256 crop)
keys={}
faces="en_kendra en_omar en_sudha en_william es_gema es_jesus es_jordi es_marta".split()
det=LandmarksMP(static=True,refine=True); det2=LandmarksMP(static=True,refine=True,pad=0.25)
for arm in ("official","m7"):
    tot=0;hit=0;agree=[];miss={}
    for f in faces:
        d=V[f]
        for row in csv.DictReader(open(f"{R}/p23/items_matched_{f}.tsv",encoding="utf-8"),delimiter="\t"):
            path=f"{R}/p23/matched/{f}/{arm}_{row['id']}.mp4"
            if not os.path.exists(path): continue
            cap=cv2.VideoCapture(path); i=0; S0=int(row["start"])
            while True:
                ok,o=cap.read()
                if not ok: break
                if i%5==0:
                    sc=o.shape[1]/float(d["shape"][1]); x1,y1,x2,y2=d["coords"][S0+i]; y2=min(y2+10,d["shape"][0])
                    c=cv2.resize(o[int(y1*sc):int(round(y2*sc)),int(x1*sc):int(round(x2*sc))],(256,256),interpolation=cv2.INTER_LANCZOS4)
                    a=det(c); tot+=1
                    if a is None: miss[f]=miss.get(f,0)+1
                    else:
                        hit+=1; b=det2(c)
                        if b is not None: agree.append(np.linalg.norm(a[48:68]-b[48:68],axis=1).mean()/256*100)
                i+=1
            cap.release()
    print("generated crops",arm,f"found {hit}/{tot}",miss,"| mouth pad0 vs pad25 mean/p95 % crop",np.mean(agree).round(2),np.percentile(agree,95).round(2))
det.close();det2.close()

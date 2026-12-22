# runs MediaPipe over the cached videos, saves raw landmarks only (no frames) to scratchpad
import os, sys, glob, hashlib, time, ctypes
os.environ["OMP_NUM_THREADS"]="1"
k32=ctypes.windll.kernel32; k32.GetCurrentProcess.restype=ctypes.c_void_p
k32.SetPriorityClass.argtypes=[ctypes.c_void_p,ctypes.c_uint32]; k32.SetProcessAffinityMask.argtypes=[ctypes.c_void_p,ctypes.c_size_t]
h=k32.GetCurrentProcess(); print("prio",k32.SetPriorityClass(h,0x4000),"affinity 2 logical cpus",k32.SetProcessAffinityMask(h,0b11<<14))
import cv2, numpy as np, torch
torch.set_num_threads(1); cv2.setNumThreads(1)
sys.path.append("C:/Users/anaim/ai-research-for-video-/harness/product"); sys.dont_write_bytecode=True
from landmarks_mp import LandmarksMP, face_box
root="C:/Users/anaim/ai-video-work"; out=sys.argv[1]
names="ft/clips/en_driver ft/clips/en_real ft/clips/es_driver ft/clips/es_real v10_stock faces_proc/en_kendra faces_proc/en_omar faces_proc/en_sudha faces_proc/en_william faces_proc/es_gema faces_proc/es_jesus faces_proc/es_jordi faces_proc/es_marta".split()
T0=time.time()
for nm in names:
    v=os.path.join(root,nm+".mp4").replace("/","\\"); st=os.stat(v)
    cands=[hashlib.md5(f"{os.path.abspath(v)}|{st.st_size}|{int(st.st_mtime)}".encode()).hexdigest()[:12]]
    cp=f"{root}/product_work/w_batch/cache_{cands[0]}.pt"
    C=torch.load(cp,map_location="cpu",weights_only=False)
    dw=np.stack(C["real_lm"]).astype(np.float64); coords=np.array(C["coords"],dtype=np.float64); N=len(dw)
    track=LandmarksMP(); ref=LandmarksMP(refine=True); stat=LandmarksMP(static=True); srf=LandmarksMP(static=True,refine=True)
    R={k:np.full((N,68,2),np.nan) for k in ("track","refine","static","static_refine")}; tm={k:[] for k in R}; crops={}
    cap=cv2.VideoCapture(v); i=0
    while i<N:
        ok,fr=cap.read()
        if not ok: break
        jobs=[("track",track),("refine",ref)]
        if i<100 or i%10==0: jobs+=[("static",stat),("static_refine",srf)]   # contiguous 100 for jitter + spread
        for k,det in jobs:
            t=time.perf_counter(); lm=det(fr); tm[k].append(time.perf_counter()-t)
            if lm is not None: R[k][i]=lm
        if i%10==0:   # the crop exactly as tight_batch would feed it (box + 10 px, resized to 256)
            x1,y1,x2,y2=coords[i].astype(int); y2=min(y2+10,fr.shape[0])
            crops[i]=(cv2.resize(fr[y1:y2,x1:x2],(256,256),interpolation=cv2.INTER_LANCZOS4),(x1,y1,x2,y2))
        i+=1
    cap.release(); save=dict(dw=dw,coords=coords,shape=np.array(fr.shape[:2] if ok else (0,0)),n=i)
    for k in R: save[k]=R[k]; save["t_"+k]=np.array(tm[k])
    save["fallback"]=np.array([track.n_fallback,ref.n_fallback,stat.n_fallback,srf.n_fallback])
    for pad in (0.0,0.25,0.5):
        for rf in (False,True):
            det=LandmarksMP(static=True,refine=rf,pad=pad,fallback=False)
            A=np.full((len(crops),68,2),np.nan)
            for j,(idx,(c,(x1,y1,x2,y2))) in enumerate(sorted(crops.items())):
                lm=det(c)
                if lm is not None: A[j]=lm*[(x2-x1)/256.0,(y2-y1)/256.0]+[x1,y1]
            save[f"crop_{int(pad*100)}_{int(rf)}"]=A; det.close()
    save["crop_idx"]=np.array(sorted(crops))
    for d in (track,ref,stat,srf): d.close()
    np.savez_compressed(os.path.join(out,"j1_"+os.path.basename(nm)+".npz"),**save)
    print(nm,"frames",i,"of",N,"miss",{k:int(np.isnan(R[k][:i,0,0]).sum()-(0 if k in("track","refine") else 0)) for k in ("track","refine")},"fallback",save["fallback"].tolist(),"elapsed",round(time.time()-T0,1),flush=True)

import os, sys, glob, hashlib, time
import cv2, numpy as np, torch
torch.set_num_threads(1); cv2.setNumThreads(1)
root="C:/Users/anaim/ai-video-work"
caches={os.path.basename(p)[6:-3]:p for p in glob.glob(root+"/product_work/w_batch/cache_*.pt")}
vids={}
for base,dirs,files in os.walk(root):
    dirs[:]=[d for d in dirs if d not in (".git","envs","models","MuseTalk","LatentSync16","LatentSync","node_modules")]
    for f in files:
        if f.lower().endswith((".mp4",".mov",".webm",".mkv")):
            v=os.path.join(base,f); st=os.stat(v)
            # tight_batch hashes os.path.abspath(video) as typed: try both slash styles
            for name in {os.path.abspath(v), v.replace("\\","/"), v.replace("/","\\")}:
                k=hashlib.md5(f"{os.path.abspath(name)}|{st.st_size}|{int(st.st_mtime)}".encode()).hexdigest()[:12]
                if k in caches: vids[k]=v
for k,p in sorted(caches.items()):
    v=vids.get(k); C=torch.load(p,map_location="cpu",weights_only=False)
    n=len(C["real_lm"]); info=""
    if v:
        c=cv2.VideoCapture(v); info=f"{int(c.get(3))}x{int(c.get(4))} frames={int(c.get(7))} fps={c.get(5):.2f}"; c.release()
    bw=np.median([b[2]-b[0] for b in C["coords"]])
    print(k,v,n,info,"boxw",bw)

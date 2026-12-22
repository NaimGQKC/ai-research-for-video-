import os, sys, glob, ctypes
os.environ["OMP_NUM_THREADS"]="1"
import cv2, numpy as np
cv2.setNumThreads(1)
sys.path.append("C:/Users/anaim/ai-research-for-video-/harness/product"); sys.dont_write_bytecode=True
from landmarks_mp import face_box, MP68
S=sys.argv[1]
V={os.path.basename(p)[3:-4]:dict(np.load(p)) for p in sorted(glob.glob(S+"/j1_*.npz"))}
VAR=["track","refine","static","static_refine"]
REG={"jaw 0-16":range(0,17),"paste jaw 4-12":range(4,13),"brows 17-26":range(17,27),"nose 27-35":range(27,36),"eyes 36-47":range(36,48),
 "outer lip 48-59":range(48,60),"inner lip 60-67":range(60,68),"mouth 48-67":range(48,68),"low lip 55-59":range(55,60),"all 68":range(68)}
def bw(d): return (d["coords"][:,2]-d["coords"][:,0])
def valid(a): return ~np.isnan(a[:,0,0])
def diffs(d,var):  # per-frame per-point vector difference as % of face width, int-truncated like both pipelines
    m=valid(d[var]); w=bw(d)[m,None,None]; return (np.trunc(d[var][m])-d["dw"][m])/w*100, (np.trunc(d[var][m])-d["dw"][m])
print("videos",len(V),"frames",sum(int(d["n"]) for d in V.values()))
for var in VAR: print(var,"evaluated",sum(int(valid(d[var]).sum()) for d in V.values()))
# fallback boxes in cache (S3FD used instead of rule)
for n,d in V.items():
    c=d["coords"]; r=np.array([face_box(x,(int(d["shape"][0]) or 1080,int(d["shape"][1]) or 1920)) for x in d["dw"]])
    bad=int((np.abs(r-c).max(1)>0).sum()); print(n,"facew med",int(np.median(bw(d))),"cached boxes != rule",bad, "shape",d["shape"].tolist())
print("\n== region diff: mean / p95 as % face width (pooled), and px")
for var in VAR:
    P=np.concatenate([diffs(d,var)[0] for d in V.values()]); Q=np.concatenate([diffs(d,var)[1] for d in V.values()])
    D=np.linalg.norm(P,axis=2); Dp=np.linalg.norm(Q,axis=2)
    print("--",var)
    for r,i in REG.items():
        i=list(i); print(f"{r:16s} {D[:,i].mean():5.2f} {np.percentile(D[:,i],95):5.2f} | px {Dp[:,i].mean():5.1f} {np.percentile(Dp[:,i],95):5.1f}")
# per point, refine & track: mean, p95, bias vector, residual after removing per-video bias
for var in ("track","refine"):
    P=np.concatenate([diffs(d,var)[0] for d in V.values()]); Q=np.concatenate([diffs(d,var)[1] for d in V.values()]); D=np.linalg.norm(P,axis=2); Dp=np.linalg.norm(Q,axis=2)
    res=[]
    for d in V.values():
        p=diffs(d,var)[0]; res.append(p-p.mean(0))
    R=np.linalg.norm(np.concatenate(res),axis=2)
    np.save(S+f"/j1_pp_{var}.npy",np.stack([D.mean(0),np.percentile(D,95,axis=0),Dp.mean(0),np.percentile(Dp,95,axis=0),P.mean(0)[:,0],P.mean(0)[:,1],R.mean(0)],1))
    print("\n== per point",var,"i mp mean% p95% meanpx p95px biasx% biasy% resid%")
    for i,row in enumerate(np.load(S+f"/j1_pp_{var}.npy")): print(i,MP68[i]," ".join(f"{x:.2f}" for x in row))
    print("residual after per-video bias, by region:",{r:round(float(R[:,list(i)].mean()),2) for r,i in REG.items()})
print("\n== per video (refine / track): mean% all68, mouth, jaw4-12, pt29 dy%")
for n,d in V.items():
    out=[]
    for var in ("track","refine"):
        p=diffs(d,var)[0]; D=np.linalg.norm(p,axis=2); out.append(f"{D.mean():.2f} {D[:,48:68].mean():.2f} {D[:,4:13].mean():.2f} {p[:,29,1].mean():+.2f}")
    print(n," | ".join(out))
# jaw point-to-contour
def p2poly(pts,poly):
    a=poly[:-1][None]; b=poly[1:][None]; p=pts[:,None]; ab=b-a; t=np.clip(((p-a)*ab).sum(-1)/np.maximum((ab*ab).sum(-1),1e-9),0,1); return np.linalg.norm(p-(a+t[...,None]*ab),axis=-1).min(1)
for var in ("track","refine"):
    A=[];B=[]
    for d in V.values():
        for k in np.where(valid(d[var]))[0]:
            x=p2poly(d["dw"][k,0:17],np.trunc(d[var][k,0:17]))/bw(d)[k]*100; A.append(x[4:13]); B.append(x)
    print("jaw point-to-contour",var,"4-12 mean/p95",np.mean(A).round(2),np.percentile(A,95).round(2),"0-16",np.mean(B).round(2),np.percentile(B,95).round(2))
# boxes
print("\n== box vs cached coords (signed mean, p95 abs; % of cached box w for x, h for y)")
for var in VAR:
    E=[];I=[];WR=[];HR=[];E256=[]
    for n,d in V.items():
        for k in np.where(valid(d[var]))[0]:
            c=d["coords"][k]; b=np.array(face_box(d[var][k],(1080,1920) if d["shape"][0]==0 else d["shape"]),float)
            w=c[2]-c[0]; h=c[3]-c[1]; e=(b-c)/[w,h,w,h]*100; E.append(e)
            bh10=h+10; E256.append((b-c)*256/np.array([w,bh10,w,bh10]))
            ix=max(0,min(b[2],c[2])-max(b[0],c[0]))*max(0,min(b[3],c[3])-max(b[1],c[1])); I.append(ix/((b[2]-b[0])*(b[3]-b[1])+w*h-ix))
            WR.append((b[2]-b[0])/w); HR.append((b[3]-b[1])/h)
    E=np.array(E); E256=np.array(E256)
    print(var,"x1 y1 x2 y2 mean",E.mean(0).round(2).tolist(),"p95abs",np.percentile(np.abs(E),95,0).round(2).tolist())
    print("   in 256-crop px mean",E256.mean(0).round(1).tolist(),"p95abs",np.percentile(np.abs(E256),95,0).round(1).tolist())
    print("   IoU mean",np.mean(I).round(4),"p5",np.percentile(I,5).round(4),"width ratio",np.mean(WR).round(4),"height ratio",np.mean(HR).round(4),"p5/p95",np.percentile(HR,5).round(3),np.percentile(HR,95).round(3))
print("per video refine box: y1 dy%, y2 dy%, height ratio")
for n,d in V.items():
    b=np.array([face_box(x,(1080,1920) if d["shape"][0]==0 else d["shape"]) for x in d["refine"]],float); c=d["coords"]; h=c[:,3]-c[:,1]
    print(n,((b[:,1]-c[:,1])/h*100).mean().round(2),((b[:,3]-c[:,3])/h*100).mean().round(2),((b[:,3]-b[:,1])/h).mean().round(3))
# jitter on first 100 contiguous frames (all variants) and all frames (track/refine)
def jit(a,w,order): x=np.diff(np.trunc(a),order,axis=0); return np.linalg.norm(x,axis=2)/w[order//1:len(a)-order+order//1 if False else len(a)][:len(x),None]*100
def jitter(variants,nf):
    for var in ["dw"]+variants:
        J1=[];J2=[];BX=[]
        for n,d in V.items():
            a=d[var][:nf] if nf else d[var]; w=bw(d)[:len(a)]
            assert not np.isnan(a).any()
            J1.append(jit(a,w,1)); J2.append(jit(a,w,2))
            if var=="dw": bx=d["coords"][:len(a)]
            else: bx=np.array([face_box(x,(1080,1920) if d["shape"][0]==0 else d["shape"]) for x in a],float)
            BX.append(np.abs(np.diff(bx,2,axis=0))/w[:len(bx)-2,None]*100)
        J1=np.concatenate(J1);J2=np.concatenate(J2);BX=np.concatenate(BX)
        print(f"{var:14s}"," ".join(f"{r}: {J1[:,list(i)].mean():.2f}/{J2[:,list(i)].mean():.2f}/{np.percentile(J2[:,list(i)],95):.2f};" for r,i in [("mouth",range(48,68)),("jaw4-12",range(4,13)),("nose",range(27,36)),("pt29",[29]),("all",range(68))]),"box2nd x1 y1 x2 y2",BX.mean(0).round(3).tolist(),"p95",np.percentile(BX,95,0).round(2).tolist())
print("\n== jitter first 100 frames per video: 1st diff mean / 2nd diff mean / 2nd p95 (% face w)"); jitter(VAR,100)
print("\n== jitter all frames"); jitter(["track","refine"],0)
# mouth opening / width tracking
print("\n== mouth signal correlation with DWPose (per video, all frames): opening, width, jaw chin y relative nose")
for var in ("track","refine"):
    rows=[]
    for n,d in V.items():
        def sig(a): a=np.trunc(a); w=bw(d); return [ (a[:,[65,66,67],1].mean(1)-a[:,[61,62,63],1].mean(1))/w, np.linalg.norm(a[:,54]-a[:,48],axis=1)/w, (a[:,8,1]-a[:,27:36,1].mean(1))/w ]
        s0=sig(d["dw"]); s1=sig(d[var]); rows.append([np.corrcoef(x,y)[0,1] for x,y in zip(s0,s1)]+[np.mean(s1[0]-s0[0])*100])
    R=np.array(rows); print(var,"corr mean",R[:,:3].mean(0).round(3).tolist(),"min",R[:,:3].min(0).round(3).tolist(),"opening bias %w",R[:,3].mean().round(2))
# mouth paste hull, margin 7, as in tight()
print("\n== mouth hull (dilated as tight(), margin 7), every 5th frame: IoU mean/p5, area ratio MP/DW, share of DW mask covered")
for var in ("track","refine"):
    I=[];A=[];C=[]
    for n,d in V.items():
        for k in range(0,int(d["n"]),5):
            w=bw(d)[k]; grow=max(3,int(7*w/256)|1); a=d["dw"][k,48:68]; b=np.trunc(d[var][k,48:68]); o=np.minimum(a.min(0),b.min(0)).astype(int)-grow
            sz=(np.maximum(a.max(0),b.max(0)).astype(int)-o+grow)
            def m(p): z=np.zeros((sz[1],sz[0]),np.uint8); cv2.fillConvexPoly(z,cv2.convexHull((p-o).astype(np.int32)),1); return cv2.dilate(z,np.ones((grow,grow),np.uint8))>0
            x=m(a); y=m(b); I.append((x&y).sum()/(x|y).sum()); A.append(y.sum()/x.sum()); C.append((x&y).sum()/x.sum())
    print(var,np.mean(I).round(3),np.percentile(I,5).round(3),"area",np.mean(A).round(3),"covered",np.mean(C).round(3),np.percentile(C,5).round(3))
print("\n== speed ms/frame (median, p95) by video size")
for var in VAR:
    t=np.concatenate([d["t_"+var] for d in V.values()])*1000; print(var,len(t),np.median(t).round(1),np.percentile(t,95).round(1),"mean",t.mean().round(1))
    for n,d in V.items():
        if n in("en_william","en_sudha","en_driver"): print("    ",n,d["shape"].tolist(),np.median(d["t_"+var]*1000).round(1))
print("\n== crops (box+10 -> 256x256), every 10th frame")
for pad in (0,25,50):
    for rf in (0,1):
        key=f"crop_{pad}_{rf}"; full="static_refine" if rf else "static"; tot=0;hit=0;A=[];B=[];per={}
        for n,d in V.items():
            a=d[key]; m=valid(a); tot+=len(a); hit+=int(m.sum()); per[n]=len(a)-int(m.sum())
            ref_=d["refine" if rf else "track"][d["crop_idx"]]; w=bw(d)[d["crop_idx"]]
            A.append((np.linalg.norm(a-ref_,axis=2)/w[:,None]*100)[m]); B.append((np.linalg.norm(a-d["dw"][d["crop_idx"]],axis=2)/w[:,None]*100)[m])
        A=np.concatenate(A);B=np.concatenate(B)
        print(f"pad {pad}% refine {rf}: found {hit}/{tot}",{k:v for k,v in per.items() if v},"| mouth vs MP full-frame",A[:,48:68].mean().round(2),np.percentile(A[:,48:68],95).round(2),"all",A.mean().round(2),"| mouth vs DW",B[:,48:68].mean().round(2),np.percentile(B[:,48:68],95).round(2))

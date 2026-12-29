"""Exploratory check for doc 100a, part 3: MIXING SUBJECTS. RULES WRITTEN BEFORE THE FIRST RUN (29 Dec 2026). Data tt1m as p100a_places.py (non-commercial, to learn only).
Post level: 'fit' = share of a post's unusual words and tags (in <30 % of the account's posts, >=4 letters, at least 3 of them) that occur in the account's
 previous 20 posts. Lowest third inside the account = off its usual subject, highest third = on it. Near-copies (fit >.8) left out.
 Compared inside account and month; held constant: number of unusual words, number of hashtags. Small accounts 1k-100k, >=40 usable posts.
 'Counts' = views differ >=10 %, same sign in both random halves of accounts, p < .05/4 (4 outcomes).
Account level (between strangers, weak): mean fit of an account in its first half of posts against growth ln(median views second half / first half);
 rank correlation with 95 % range, no pass rule, reported only."""
import re,numpy as np,pandas as pd,pyarrow.parquet as pq
from scipy import stats
D="C:/Users/anaim/ai-video-work/social/data/tt1m/"
v=pq.read_table(D+"videos.parquet",columns=["video_id","author_id","create_time","create_date","is_english","desc","sticker_text","is_ads"]).to_pandas()
e=pq.read_table(D+"engagement_daily.parquet",columns=["video_id","days_since_post","play_count","share_count","comment_count","collect_count"],filters=[("days_since_post","=",7)]).to_pandas().groupby("video_id")[["play_count","share_count","comment_count","collect_count"]].max(); e.columns=["v7","s7","c7","k7"]
f=pq.read_table(D+"creator_daily.parquet",columns=["author_id","follower_count"]).to_pandas().groupby("author_id").follower_count.median().rename("fol")
d=v[(v.is_english==1)&~v.is_ads.fillna("0").astype(str).str.lower().isin(["1","true","1.0"])].join(e,on="video_id",how="inner").join(f,on="author_id",how="inner").dropna(subset=["v7"])
d=d[d.fol.between(1e3,1e5)].sort_values(["author_id","create_time"]); tok=re.compile(r"[a-z']{4,}"); O=[]; AC=[]
for a,q in d.groupby("author_id",sort=False):
    n=len(q)
    if n<60: continue
    low=[(c or "").lower()+" "+(s or "").lower() for c,s in zip(q.desc,q.sticker_text)]; W=[set(tok.findall(l)) for l in low]; df={}
    for w in W:
        for u in w: df[u]=df.get(u,0)+1
    U=[{w for w in x if df[w]<.3*n} for x in W]; fit=np.full(n,np.nan)
    for i in range(20,n):
        if len(U[i])>=3: fit[i]=len(U[i]&set().union(*U[i-20:i]))/len(U[i])
    fit[fit>.8]=np.nan; ok=~np.isnan(fit)
    if ok.sum()<40: continue
    lo,hi=np.quantile(fit[ok],[1/3,2/3]); V=q.v7.to_numpy(); hf=n//2
    AC.append((a,np.nanmean(fit[:hf]) if np.isfinite(fit[:hf]).any() else np.nan,np.log((np.median(V[hf:])+1)/(np.median(V[:hf])+1))))
    t=q[ok].copy(); t["fit"]=fit[ok]; t["nu"]=[len(U[i]) for i in np.where(ok)[0]]; t["nt"]=[low[i].count("#") for i in np.where(ok)[0]]; t["off"]=(t.fit<=lo).astype(float); t["mid"]=((t.fit>lo)&(t.fit<hi)).astype(float); O.append(t)
x=pd.concat(O); k=pd.factorize(x.author_id+x.create_date.str[:7])[0]; a=pd.factorize(x.author_id)[0]; h=np.random.default_rng(1).permutation(np.arange(a.max()+1)%2)[a]
dm=lambda A:A-pd.DataFrame(A).groupby(k).transform("mean").to_numpy()
def ols(X,y,c):
    K=np.linalg.pinv(X.T@X); b=K@X.T@y; u=(y-X@b)[:,None]*X; c=pd.factorize(c)[0]; S=np.stack([np.bincount(c,u[:,j]) for j in range(X.shape[1])],1); G=c.max()+1; se=np.sqrt(np.diag(K@(S.T@S)@K)*G/(G-1)); return b[0],se[0],2*stats.norm.sf(abs(b[0]/se[0]))
pc=lambda b:100*(np.exp(b)-1); X=dm(np.column_stack([x.off,x.mid,np.log(x.nu),np.log1p(x.nt)]))
print(f"{len(x)} posts, {a.max()+1} accounts; mean fit off {x.fit[x.off==1].mean():.2f}, on {x.fit[(x.off==0)&(x.mid==0)].mean():.2f}")
for o,y in dict(views=np.log(x.v7+1),shares=np.log((x.s7+1)/(x.v7+100)),comments=np.log((x.c7+1)/(x.v7+100)),saves=np.log((x.k7.fillna(0)+1)/(x.v7+100))).items():
    y=dm(y.to_numpy()[:,None])[:,0]; b,s,p=ols(X,y,a); H=[ols(X[h==j],y[h==j],a[h==j])[0] for j in (0,1)]
    print(f"off-subject against on-subject, {o}: {pc(b):+.0f}% ({pc(b-1.96*s):+.0f} {pc(b+1.96*s):+.0f}) halves {pc(H[0]):+.0f}/{pc(H[1]):+.0f} p={p:.4f} {'COUNTS' if p<.05/4 and H[0]*H[1]>0 and abs(pc(b))>=10 else '-'}")
A=pd.DataFrame(AC,columns=["a","fit","gr"]).dropna(); r=stats.spearmanr(A.fit,A.gr)[0]; z=np.arctanh(r); w=1.96/np.sqrt(len(A)-3); print(f"accounts {len(A)}: steadiness against growth, rank correlation {r:+.2f} ({np.tanh(z-w):+.2f} {np.tanh(z+w):+.2f})")

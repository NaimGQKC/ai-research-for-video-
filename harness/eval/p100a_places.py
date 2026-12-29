"""Exploratory check for doc 100a. RULES WRITTEN BEFORE THE FIRST RUN (29 Dec 2026). Data tt1m (doc 69): public TikTok posts, no viewer location.
So this shows only HOW MANY saw a post, never WHERE they live.   Run: python p100a_places.py   (needs pandas, pyarrow, scipy)
Part 1 PLACE. English, not ads, day-7 views, inside the same account and month. Groups: S = 1k-100k followers, >=30 posts; B = our trades
(tag in >=10 % and >=5 posts), >=15 posts, <300k; E = the estate agents in B.
 Features: place named in the words (caption without hashtags, or on-screen text) / place only in hashtags. Held constant: number of hashtags.
 Outcomes: views; shares, comments, saves per view. 'Counts' = effect >=10 %, same sign in both random halves of accounts, p < .05/8.
Part 2 OFF-TOPIC HIT. Hit = >=5x the median of the account's previous 10 posts and >=5,000 views, account >=30 posts. On-topic share = share of the
 hit's unusual words and tags (in <30 % of the account's posts) that also appear in its previous 20 posts; lowest third = off-topic, highest = on-topic.
 Measure: ln(median views of posts 3-12 after the hit / median of the 10 before). 'Harm' = off-topic lower than on-topic by >=10 %, in both halves,
 p < .05, with hit size, followers and pre-hit level held constant (errors clustered by account)."""
import re,numpy as np,pandas as pd,pyarrow.parquet as pq,sys
from scipy import stats
D="C:/Users/anaim/ai-video-work/social/data/tt1m/"
US="alabama alaska arizona arkansas california colorado connecticut delaware florida hawaii idaho illinois indiana iowa kansas kentucky louisiana maryland massachusetts michigan minnesota mississippi missouri montana nebraska nevada oklahoma oregon pennsylvania tennessee texas utah vermont wisconsin wyoming".split()+["new york","new jersey","new mexico","new hampshire","north carolina","south carolina","north dakota","south dakota","rhode island","west virginia"]
CI="houston|dallas|austin|san antonio|fort worth|el paso|chicago|los angeles|san diego|san francisco|sacramento|fresno|oakland|san jose|las vegas|phoenix|scottsdale|tucson|denver|seattle|portland|atlanta|miami|orlando|tampa|jacksonville|fort lauderdale|sarasota|nashville|memphis|knoxville|charlotte|raleigh|charleston|savannah|boston|philadelphia|pittsburgh|baltimore|detroit|cleveland|cincinnati|columbus|indianapolis|milwaukee|minneapolis|st louis|kansas city|omaha|oklahoma city|tulsa|new orleans|baton rouge|salt lake city|boise|albuquerque|brooklyn|manhattan|queens ny|staten island|long island|the bronx|harlem|birmingham|louisville|toronto|vancouver|calgary|edmonton|ottawa|montreal|ontario|alberta|london|manchester|liverpool|leeds|glasgow|edinburgh|bristol|cardiff|belfast|nottingham|sheffield|newcastle|essex|yorkshire|dublin|sydney|melbourne|brisbane|perth|adelaide|gold coast|auckland".split("|")
P=sorted(set(US+CI),key=len,reverse=True)
RW=re.compile(r"\b(?:"+"|".join(P)+r"|near me|near you|my town|our town|this town|in town|neighbou?rhood)\b"); RT=re.compile("|".join(p.replace(" ","") for p in P if len(p.replace(" ",""))>=6)+r"|dfw|nyc|nearme|smalltown|local(?:business|realtor)")
TR="realtor|real ?estate|homesforsale|firsttimehomebuyer|dentist|dental|orthodont|personaltrainer|fitnesscoach|onlinecoach|gymowner|lawyer|attorney|accountant|taxtips|bakery|restaurantowner|foodtruck|cafeowner|coffeeshop|hairstylist|hairdresser|barber|esthetician|nailtech|salonowner|plumber|plumbing|electrician|contractor|hvac|carpenter|roofing|handyman|businesscoach|lifecoach|salescoach|cardealer|carsales|carsalesman|dealership|mechanic|smallbusiness"
v=pq.read_table(D+"videos.parquet",columns=["video_id","author_id","create_time","create_date","is_english","desc","sticker_text","is_ads"]).to_pandas()
e=pq.read_table(D+"engagement_daily.parquet",columns=["video_id","days_since_post","play_count","share_count","comment_count","collect_count"],filters=[("days_since_post","=",7)]).to_pandas().groupby("video_id")[["play_count","share_count","comment_count","collect_count"]].max(); e.columns=["v7","s7","c7","k7"]
f=pq.read_table(D+"creator_daily.parquet",columns=["author_id","follower_count"]).to_pandas().groupby("author_id").follower_count.median().rename("fol")
v["low"]=v.desc.fillna("").str.lower().str.replace("\u2019","'"); z=v.low.str.contains(TR,regex=True); r=v.low.str.contains(r"realtor|real ?estate|homesforsale|firsttimehomebuyer",regex=True)
g=z.groupby(v.author_id); ge=r.groupby(v.author_id); biz=(g.mean()>=.1)&(g.sum()>=5); est=(ge.mean()>=.1)&(ge.sum()>=5)
d=v[(v.is_english==1)&~v.is_ads.fillna("0").astype(str).str.lower().isin(["1","true","1.0"])].join(e,on="video_id",how="inner").join(f,on="author_id",how="inner").dropna(subset=["v7"]).copy()
d["biz"]=d.author_id.map(biz); d["est"]=d.author_id.map(est); d["mon"]=d.create_date.str[:7]; d["n"]=d.groupby("author_id").v7.transform("size")
tags=d.low.str.findall(r"#(\S+)"); d["nt"]=tags.str.len(); words=d.low.str.replace(r"#\S+"," ",regex=True)+" \n "+d.sticker_text.fillna("").str.lower()
d["pw"]=words.map(lambda s:bool(RW.search(s))).astype(float); d["pt"]=(tags.map(lambda t:any(RT.search(x) for x in t)).astype(float))*(1-d.pw)
pc=lambda b:100*(np.exp(b)-1)
def dm(A,k): return A-pd.DataFrame(A).groupby(k).transform("mean").to_numpy()
def ols(X,y,c):
    K=np.linalg.pinv(X.T@X); b=K@X.T@y; u=(y-X@b)[:,None]*X; k=pd.factorize(c)[0]; S=np.stack([np.bincount(k,u[:,j]) for j in range(X.shape[1])],1); G=k.max()+1; se=np.sqrt(np.diag(K@(S.T@S)@K)*G/(G-1)); return b,se,2*stats.norm.sf(abs(b/se))
Y=dict(views=np.log(d.v7+1),shares=np.log((d.s7+1)/(d.v7+100)),comments=np.log((d.c7+1)/(d.v7+100)),saves=np.log((d.k7.fillna(0)+1)/(d.v7+100)))
def part1(m,t):
    x=d[m]; a=pd.factorize(x.author_id)[0]; k=pd.factorize(x.author_id+x.mon)[0]; h=np.random.default_rng(1).permutation(np.arange(a.max()+1)%2)[a]
    X=dm(np.stack([x.pw,x.pt,np.log1p(x.nt)],1),k); both=x.groupby("author_id").pw.agg(lambda s:0<s.mean()<1).sum()
    print(f"\n== {t}: {len(x)} posts, {a.max()+1} accounts ({both} name a place only sometimes); place in words {x.pw.mean():.1%}, only in tags {x.pt.mean():.1%}; median views {x.v7.median():.0f}")
    for i,nm in enumerate(["place in words","place only in hashtags"]):
        s=f"{nm:24s}"
        for o,y in Y.items():
            y=dm(y[m].to_numpy()[:,None],k)[:,0]; w=ols(X,y,a); p=ols(X[h==0],y[h==0],a[h==0])[0][i]; q=ols(X[h==1],y[h==1],a[h==1])[0][i]
            ok=w[2][i]<.05/8 and p*q>0 and abs(pc(w[0][i]))>=10; s+=f"| {o} {pc(w[0][i]):+.0f}% ({pc(w[0][i]-1.96*w[1][i]):+.0f} {pc(w[0][i]+1.96*w[1][i]):+.0f}) [{pc(p):+.0f}/{pc(q):+.0f}] {'YES' if ok else '-'} "
        print(s)
part1((d.fol.between(1e3,1e5)&(d.n>=30)).to_numpy(),"S all small"); B=(d.biz&(d.n>=15)&(d.fol<3e5)).to_numpy(); part1(B,"B our trades"); part1(B&d.est.to_numpy(),"E estate agents")
# part 2
x=d[(d.n>=30)&(d.fol<=1e6)].sort_values(["author_id","create_time"]); R=[]
tok=re.compile(r"[a-z']{4,}")
for a,q in x.groupby("author_id",sort=False):
    V=q.v7.to_numpy(); W=[set(tok.findall(l+" "+(s or "").lower())) for l,s in zip(q.low,q.sticker_text)]; n=len(V)
    df={}
    for w in W:
        for u in w: df[u]=df.get(u,0)+1
    last=-99
    for i in range(20,n-12):
        md=np.median(V[i-10:i])
        if md>0 and V[i]>=5*md and V[i]>=5000 and i-last>12:
            u={w for w in W[i] if df[w]<.3*n}
            if len(u)<3: continue
            prev=set().union(*W[i-20:i]); R.append((a,len(u&prev)/len(u),np.log(V[i]/md),np.log(md),np.log(q.fol.iloc[0]+1),np.log((np.median(V[i+3:i+13])+1)/(md+1)),bool(q.biz.iloc[0]))); last=i
h=pd.DataFrame(R,columns="a on size md fol y biz".split()); lo,hi=h.on.quantile([1/3,2/3]); print(f"\n== hits: {len(h)} from {h.a.nunique()} accounts; on-topic share cut at {lo:.2f}, {hi:.2f}")
def p2(z,t):
    z=z[(z.on<=lo)|(z.on>=hi)]; off=(z.on<=lo).astype(float); X=np.column_stack([off,np.ones(len(z)),z["size"],z.md,z.fol]); w=ols(X,z.y.to_numpy(),z.a); k=pd.factorize(z.a)[0]; s=np.random.default_rng(1).permutation(np.arange(k.max()+1)%2)[k]
    H=[pc(ols(X[s==j],z.y.to_numpy()[s==j],k[s==j])[0][0]) for j in (0,1)]
    print(f"{t}: after off-topic hit x{np.exp(z.y[off==1].median()):.2f} of old normal (n={int(off.sum())}), after on-topic x{np.exp(z.y[off==0].median()):.2f} (n={int((1-off).sum())}); off minus on {pc(w[0][0]):+.0f}% ({pc(w[0][0]-1.96*w[1][0]):+.0f} {pc(w[0][0]+1.96*w[1][0]):+.0f}) halves {H[0]:+.0f}/{H[1]:+.0f} p={w[2][0]:.3f}")
p2(h,"all"); p2(h[h.fol<np.log(1e5)],"under 100k followers"); p2(h[h.biz],"our trades")

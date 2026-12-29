"""Exploratory study for doc 99.   p99_accounts.py FOLDER first, then p99_formats.py FOLDER.   Corrected 29 Dec: 'customer said/did' had counted every she/he/they; now two rows. RULES WRITTEN BEFORE THE FIRST RUN (29 Dec 2026):
data = tt1m (see doc 69). text = caption without hashtags + on-screen text. English, not ads, day-7 views.
Compared only inside the same account and month. Outcomes: views; shares, comments, saves per view.
Group S = all accounts 1k-100k followers with >=30 posts (as P66). Group B = accounts of our trades (trade tag in >=10 % and >=5 posts), >=15 posts.
A format 'counts' only if |effect| on the outcome >=10 %, same sign in both random halves of accounts, p < .05/16 in the whole (cluster = account).
Also: B only, 'on trade' = the post itself carries a trade word/tag, against the same account's other posts."""
import duckdb,re,sys,numpy as np,pandas as pd
from scipy import stats
D="C:/Users/anaim/ai-video-work/social/data/tt1m"; HERE=sys.argv[1]
T=dict(realestate=r"realtor|real ?estate|homesforsale|homebuyer|housetour|listing|\bhome(?:s|buyer|owner)?\b|mortgage",dentist=r"dentist|dental|teeth|tooth|floss",fitness=r"trainer|fitness|workout|gym",law=r"lawyer|attorney|accountant|\btax|cpa\b|legal|law\b",food=r"baker|bakery|restaurant|food ?truck|cafe|cake|coffee|bread",hair=r"hair|barber|esthetic|nail|salon|fade|braid|wig|lash|skin",trades=r"plumb|electric|contractor|hvac|carpent|roof|handyman|sparky",coach=r"coach|sales|business|client|training|workout",cars=r"\bcars?\b|carguy|dealer|mechanic|truck|diesel|engine",smallbiz=r"small ?business|order|shop|handmade")
FM={ "warning/mistake":r"\b(?:mistakes?|avoid|never|stop|wrong|regret|red flags?|warning|beware|don'?t (?:buy|do|use|let|make|ever)|worst)\b",
"money/price":r"[$£€]\s?\d|\b(?:price[ds]?|costs?|worth|cheap(?:er|est)?|expensive|afford\w*|paid|budget)\b",
"secret/truth":r"\b(?:secrets?|nobody|no one|truth|honest(?:ly)?|they don'?t (?:want|tell)|won'?t tell|exposed?)\b",
"strong opinion":r"\b(?:unpopular opinion|hot take|controversial|overrated|underrated|i hate|change my mind|devil|ridiculous|i don'?t care|sick of|tired of|i will never|annoying)\b",
"customer in it":r"\b(?:clients?|customers?|patients?|buyers?|sellers?)\b",
"CUSTOMER said":r"\b(?:client|customer|patient|buyer|seller|guest)s? (?:said|asked|told|wanted|came|tried|thought|refused|called)\b",
"she/he/they said":r"\b(?:she|he|they) (?:said|asked|told|wanted|came|tried|thought|refused|called)\b",
"bad work before/repair":r"\b(?:ruined|botched|damaged?|previous (?:barber|stylist|owner|tech|plumber|contractor)|last (?:barber|stylist)|messed up|fix(?:ed|ing)?|rescue|save(?:d)? (?:her|his|this)|disaster|nightmare)\b",
"before/after":r"\b(?:before (?:and|&|vs) ?after|transformation|makeover|glow ?up)\b",
"answers a comment":r"replying to @",
"POV/when you":r"\bpov\b|\bwhen (?:you|your|the|a|i)\b",
"list/tips":r"\b\d+ (?:things|ways|tips|reasons|signs|steps|mistakes)\b|\btips?\b|\bhow to\b",
"inside the work":r"\b(?:day in (?:the|my) life|come with me|behind the scenes|watch me|pack an order|with me|process|real time)\b",
"feelings/confession":r"\b(?:cry(?:ing)?|cried|scared|terrified|heartbr\w+|embarrass\w+|nervous|proud|anxious|broke down|failed|quit|fired|i almost|i miss|lonely)\b",
"question":r"\?",
"advert talk":r"\b(?:contact me|call me|dm me|dm us|book (?:now|with|your|an)|link in (?:my )?bio|call (?:us|today)|reach out|schedule|for more info\w*|let'?s (?:chat|connect|talk))\b",
"good wishes/congrats":r"\b(?:congrat\w+|happy (?:monday|friday|birthday|holidays|new year|thanksgiving|easter|anniversary)|merry christmas|honou?r to|blessed|grateful|thankful)\b"}
q=duckdb.sql
tag="|".join(["realtor","real ?estate","homesforsale","firsttimehomebuyer","dentist","dental","orthodont","personaltrainer","fitnesscoach","onlinecoach","gymowner","lawyer","attorney","accountant","taxtips","bakery","restaurantowner","foodtruck","cafeowner","coffeeshop","hairstylist","hairdresser","barber","esthetician","nailtech","salonowner","plumber","plumbing","electrician","contractor","hvac","carpenter","roofing","handyman","businesscoach","lifecoach","salescoach","cardealer","carsales","carsalesman","dealership","mechanic","smallbusiness"])
d=q(f"""with f as (select author_id,median(follower_count) fol from '{D}/creator_daily.parquet' group by 1),
e as (select video_id,max(play_count) v7,max(share_count) s7,max(comment_count) c7,max(collect_count) k7 from '{D}/engagement_daily.parquet' where days_since_post=7 group by 1),
b as (select author_id,avg(case when regexp_matches(lower("desc"),'{tag}') then 1.0 else 0 end) p,sum(case when regexp_matches(lower("desc"),'{tag}') then 1 else 0 end) m from '{D}/videos.parquet' group by 1)
select v.author_id,v.video_id,substr(create_date,1,7) mon,create_time ct,"desc" cap,coalesce(sticker_text,'') st,v7,s7,c7,k7,fol,(p>=.1 and m>=5) biz from '{D}/videos.parquet' v join e using(video_id) join f using(author_id) join b using(author_id)
where is_english=1 and v7 is not null and lower(coalesce(is_ads,'0')) not in ('1','true','1.0')""").df()
full=(d.cap.fillna("")+" \n "+d.st).str.lower().str.replace("\u2019","'")
tx=(d.cap.fillna("").str.replace(r"#\S+"," ",regex=True)+" \n "+d.st).str.lower().str.replace("\u2019","'")
X=np.stack([tx.str.contains(p,regex=True).to_numpy(float) for p in FM.values()],1); N=list(FM)
tr=pd.read_parquet if 0 else None
bt=q(f"select distinct author_id,trade from '{HERE}/biz.parquet'").df().set_index("author_id").trade
d["trade"]=d.author_id.map(bt); d["on"]=False
for k,p in T.items():
    m=(d.trade==k).to_numpy(); d.loc[m,"on"]=full[m].str.contains(p,regex=True)
Y=dict(views=np.log(d.v7+1),shares=np.log((d.s7+1)/(d.v7+100)),comments=np.log((d.c7+1)/(d.v7+100)),saves=np.log((d.k7.fillna(0)+1)/(d.v7+100)))
def dm(A,g):
    A=A.reshape(len(A),-1); n=np.bincount(g); return A-np.stack([np.bincount(g,A[:,j])/np.maximum(n,1) for j in range(A.shape[1])],1)[g]
def ols(X,y,c):
    K=np.linalg.pinv(X.T@X); b=K@X.T@y; r=(y-X@b)[:,None]*X; k=pd.factorize(c)[0]; S=np.stack([np.bincount(k,r[:,j]) for j in range(X.shape[1])],1); G=k.max()+1
    se=np.sqrt(np.diag(K@(S.T@S)@K)*G/(G-1)); return b,se,2*stats.norm.sf(np.abs(b/se))
pc=lambda b:100*(np.exp(b)-1)
def run(m,Z,names,title):
    a=pd.factorize(d.author_id[m])[0]; g=pd.factorize(d.author_id[m]+d.mon[m])[0]; h=(np.random.default_rng(1).permutation(np.arange(a.max()+1)%2))[a]
    print(f"\n== {title}: {m.sum()} posts, {a.max()+1} accounts, median views {d.v7[m].median():.0f}")
    print(f"{'':24s} posts |"+"".join(f" {o:>26s} |" for o in Y))
    R={}
    for o,y in Y.items():
        y=y.to_numpy()[m]; W=Z[m]; f=lambda s:ols(dm(W[s],pd.factorize(g[s])[0]),dm(y[s],pd.factorize(g[s])[0])[:,0],a[s]); R[o]=(f(np.ones(len(a),bool)),f(h==0),f(h==1))
    for i,n in enumerate(names):
        s=f"{n:24s} {Z[m][:,i].mean():5.1%} |"
        for o in Y:
            w,p,r=R[o]; ok=w[2][i]<.05/len(names) and np.sign(p[0][i])==np.sign(r[0][i]) and abs(pc(w[0][i]))>=10
            s+=f" {pc(w[0][i]):+5.0f}% ({pc(w[0][i]-1.96*w[1][i]):+4.0f} {pc(w[0][i]+1.96*w[1][i]):+4.0f}) {'YES' if ok else ' - '} |"
        print(s)
n=d.groupby("author_id").v7.transform("size")
S=((d.fol.between(1e3,1e5))&(n>=30)).to_numpy(); B=(d.biz&(n>=15)&(d.fol<3e5)).to_numpy()
run(S,X,N,"S all small accounts"); run(B,X,N,"B our trades")
tm=(B&d.trade.notna()).to_numpy(); run(tm,d.on.to_numpy(float)[:,None],["on trade"],"B on trade against same account's other posts")
for k in T:
    m=tm&(d.trade==k).to_numpy()
    if d.author_id[m].nunique()>=4: run(m,d.on.to_numpy(float)[:,None],["on trade"],k)
# hits
d["t"]=pd.to_numeric(d.ct,errors="coerce"); d["t"]=d.t if d.t.notna().mean()>.5 else pd.to_datetime(d.ct,errors="coerce",utc=True).astype("int64"); d=d.assign(ix=np.arange(len(d))).sort_values(["author_id","t"])
md=d.groupby("author_id").v7.transform(lambda s:s.shift(1).rolling(10).median()); d["r"]=d.v7/md.clip(lower=1); h=d[d.ix.isin(np.where(tm)[0])&d.r.notna()]
hh=h[(h.r>=5)&(h.v7>=5000)]; print("\nB hits (5x own normal and 5000+ views):",len(hh),"of",len(h),"accounts",hh.author_id.nunique(),"| on trade among hits",f"{hh.on.mean():.0%}","among all",f"{h.on.mean():.0%}")
print(hh.groupby("trade").agg(hits=("on","size"),acc=("author_id","nunique"),on=("on","mean")).join(h.groupby("trade").on.mean().rename("on_all")))

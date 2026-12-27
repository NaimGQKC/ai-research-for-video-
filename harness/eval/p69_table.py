import csv,collections,os,re,json,unicodedata,difflib
T=json.load(open("C:/Users/anaim/ai-video-work/p69/out/texts.json",encoding="utf-8")); NUM={"12":"doce","5.000":"cinco mil","5000":"cinco mil","15":"quince","10":"diez","5":"cinco","2":"dos","11":"once","13":"trece","100":"cien","3":"tres","16":"dieciseis","60":"sesenta"}
def nm(t): t=re.sub(r"\d+(\.\d{3})?",lambda m:NUM.get(m[0],m[0]),t.lower()); t="".join(c for c in unicodedata.normalize("NFD",t) if unicodedata.category(c)!="Mn"); return re.sub(r"[^a-z0-9 ]"," ",t).split()
def bad(r): a,b=nm(r["heard"]),nm(T[r["name"].split("__")[1]]); return max(len(a),len(b))-sum(x.size for x in difflib.SequenceMatcher(None,a,b,False).get_matching_blocks())
for F in("ctrl","arms"):
    p=f"C:/Users/anaim/ai-video-work/p69/{F}.csv"; d=collections.OrderedDict()
    if not os.path.exists(p): continue
    for r in csv.DictReader(open(p,encoding="utf-8")): d.setdefault(r["name"].split("__")[0],[]).append(r)
    for a,R in d.items(): f=lambda k:sum(float(r[k]) for r in R); print(f"{a:18} n {len(R)} th {f('th'):.0f}/{f('places'):.0f} = {f('th')/f('places'):.2f} s {f('s'):.0f} right {sum(bad(r)==0 for r in R)}/{len(R)} wrong words {sum(bad(r) for r in R)} like {f('like')/len(R):.2f} sec {f('seconds')/len(R):.1f}")

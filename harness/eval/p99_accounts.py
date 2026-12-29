import duckdb,re,sys
D="C:/Users/anaim/ai-video-work/social/data"; q=duckdb.sql
T=dict(realestate=r"realtor|real ?estate|homesforsale|firsttimehomebuyer",dentist=r"dentist|dental|orthodont",fitness=r"personaltrainer|fitnesscoach|onlinecoach|gymowner",law=r"lawyer|attorney|accountant|taxtips|cpa\b",food=r"bakery|baker\b|restaurantowner|smallbakery|foodtruck|cafeowner|coffeeshop",hair=r"hairstylist|hairdresser|barber|esthetician|nailtech|salonowner",trades=r"plumber|plumbing|electrician|contractor|hvac|carpenter|roofing|handyman",coach=r"businesscoach|lifecoach|entrepreneurtips|coachingbusiness|coaching",cars=r"cardealer|carsales|carsalesman|dealership|mechanic",smallbiz=r"smallbusiness")
case=" ".join(f"when m_{k}>=5 and m_{k}>=0.1*n then '{k}'" for k in T)
sums=",".join(f"""sum(case when regexp_matches(lower("desc"),'{p}') then 1 else 0 end) m_{k}""" for k,p in T.items())
q(f"""create table biz as with a as (select author_id,count(*) n,{sums} from '{D}/tt1m/videos.parquet' group by 1) select author_id, case {case} end trade from a""")
q(f"""create table v as with f as (select author_id, median(follower_count) fol from '{D}/tt1m/creator_daily.parquet' group by 1),
 e as (select video_id,max(play_count) v7,max(share_count) s7,max(comment_count) c7,max(collect_count) k7 from '{D}/tt1m/engagement_daily.parquet' where days_since_post=7 group by 1)
 select v.video_id,v.author_id,trade,fol,create_time,duration,"desc" cap,coalesce(sticker_text,'') st,v7,s7,c7,k7,is_ads,created_by_ai from '{D}/tt1m/videos.parquet' v join biz using(author_id) join e using(video_id) join f using(author_id) where trade is not null and is_english=1 and v7 is not null""")
print(q("select trade,count(distinct author_id) acc,count(*) vids,median(fol) fol,median(v7) v7 from v group by 1").df())
q("""create table r as select *, median(v7) over (partition by author_id order by create_time rows between 10 preceding and 1 preceding) nrm, count(*) over (partition by author_id order by create_time rows between 10 preceding and 1 preceding) c from v""")
q(f"copy r to '{sys.argv[1]}/biz.parquet' (format parquet)")

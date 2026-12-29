# 100e. Where the tool can find topics by itself

**Decision, 29 December 2026: the tool does not read Madrid's data site by program.** Its robots.txt closes that address to automated readers, although its own page offers it to programs. Unclear means no, until the portal has been asked. No script in the tool uses it.

29 December 2026. Goes with 100a to 100d. First written for local topics only, then widened: the tool is for **any person and any subject**, and "area" is one of eight kinds of post.

**Rule for all of this: a fact is an offer, not a condition.** The tool may say "this happened in your street, want it?". The person can ignore it, change it, or post something of their own with no source at all.

**Words used.** *Tested* = I fetched it myself today, without key or account. *Read* = I only read about it. *Not checked* = from general knowledge.

---

## a) What to build first

1. **One question, no sources.** The person's own moment stays the best start (doc 99). Everything below is for the day they have no idea.
2. **"What changed in my street"**, by comparing two monthly copies of the city's shop register. This is the strongest thing I found: it gives fresh, odd, very local news that no newspaper has written. Works today for Madrid.
3. **For any other subject: three free sources.** The questions people ask (Stack Exchange), this day in history (Wikipedia), new studies (Europe PMC). All answered without a key.
4. **Ask "is this still true?" with one tap.** Registers run late. The person walks past the shop, we don't.

---

## b) The sources

### Best five for local topics

| Source | What, and how fine | How fresh | Form, key | Licence | Result today |
|---|---|---|---|---|---|
| **Madrid open data**: [shops and terraces](https://datos.madrid.es/dataset/200085-0-censo-locales), [monthly copies since 2014](https://datos.madrid.es/dataset/209548-0-censo-locales-historico), [licences](https://datos.madrid.es/dataset/640505-0-licencias-urbanisticas-otorgadas), [complaints](https://datos.madrid.es/dataset/212411-0-madrid-avisa) | Every shop door, licence and complaint, by street and number | Shops and complaints daily, licences monthly | Web address that returns JSON, no key | CC BY 4.0: business use fine, name the city | **Tested**, 0.3 to 4 s a call. See the warning under f) |
| **[INE](https://www.ine.es/dyngs/AYU/es/index.htm?cid=125)**, all of Spain | Rents by district in provincial capitals, by town above 10,000 people; tourist flats and income tables | Slow: rents stop at 2024 | JSON, no key | CC BY 4.0, business use fine, fixed wording for the credit | **Tested**, 1 s (one list took 14 s) |
| **[HM Land Registry, price paid](https://www.gov.uk/guidance/about-the-price-paid-data)**, England and Wales | Every sale, by street and house | Newest sale I got: 28 August 2026 | Query address, no key | Open Government Licence, business use allowed | **Tested**, 0.2 to 0.4 s |
| **New York and Chicago open data**: [NYC sales](https://data.cityofnewyork.us/resource/usep-8jbt.json), [Chicago permits](https://data.cityofchicago.org/resource/ydr8-5enu.json), [Chicago business licences](https://data.cityofchicago.org/resource/r5kz-chrr.json) | Single address | Very fresh: Chicago permit of 26 December, licence of 23 December; NYC sale of 25 November | JSON, no key for small use | City terms, not read | **Tested**, 0.6 to 1.5 s |
| **Wikipedia, Wikimedia Commons, OpenStreetMap**, worldwide | Places and photos around a point; OpenStreetMap also keeps some *old names* of shops | Uneven, made by volunteers | JSON, no key | Text CC BY-SA, map ODbL (credit needed), photos each their own | **Tested**, 0.4 to 5 s |

**This is the fallback for a town without open data:** Wikipedia, Commons and OpenStreetMap around the town centre, plus INE for the town. It gives history and places, not weekly news. For news, ask the person.

**Also worked:** [UK police](https://data.police.uk/about/) (crimes near a point, monthly, October 2026 was the newest), [UK food hygiene](https://api.ratings.food.gov.uk/help) (daily), [planning.data.gov.uk](https://www.planning.data.gov.uk/docs) (protected areas; **no** planning applications for Hackney), Madrid [road works](https://informo.madrid.es/informo/tmadrid/incid_aytomadrid.xml), [public works](https://geoportal.madrid.es/fsdescargas/IDEAM_WBGEOPORTAL/OBRAS/OBRA_PUBLICA/CSV/Obra_publica.csv) and [licensed tourist flats](https://datos.madrid.es/dataset/300694-0-viviendas-turisticas-geoportal), Zaragoza events, Valencia's catalogue (its m² prices are for the whole city), Catalan rents (by town), the state gazettes BOE and BORME, and the Catastro building map (19 s, building years).

**House prices by street in Spain: I found no free and allowed source.** The notaries' portal shows real prices, but its [terms](https://penotariado.com/inmobiliario/terminos-y-condiciones) forbid commercial use. Do not use it, nor Idealista or other portals. The agent can bring their own number.

### Best sources for any subject

| For | Source | What it gives | Result today |
|---|---|---|---|
| **Hobby, trade, teaching** | [Stack Exchange](https://api.stackexchange.com/docs) (many subject sites: bikes, cooking, parenting, money...) | Real questions, sorted by votes. Take the question, never the text (CC BY-SA) | **Tested**, 0.2 s, about 300 calls a day without key. Top bike questions: "How do I deal with a dog chasing me?", "How to clean up at work after a commute?" |
| **Any subject with a history** | [Wikipedia, this day](https://api.wikimedia.org/feed/v1/wikipedia/es/onthisday/selected/12/29) | Events and births per date, many languages | **Tested**, 0.2 to 3 s. Today: in 1711 Felipe V founded Spain's national library |
| **What people are curious about** | [Wikipedia, most read yesterday](https://api.wikimedia.org/feed/v1/wikipedia/es/featured/2026/12/28) | Top pages per language | **Tested**, 2.5 s. Mostly famous people and films |
| **Health, sport, food, teaching: new studies** | [Europe PMC](https://europepmc.org/RestfulWebService) | Fresh studies by word in the title | **Tested**, 2.8 s. Titles are dry, the AI must translate; careful with health claims |
| **News of the day** | [Google Trends feed](https://trends.google.com/trending/rss?geo=ES) | What a country searches now | **Tested**, 0.6 s. Raw words such as "salario"; terms not read |
| **Technology** | [Hacker News search](https://hn.algolia.com/api) | Most discussed links | **Tested**, 0.4 s |
| **Numbers on nearly anything** | [Our World in Data](https://ourworldindata.org) | Long series by country | **Tested**, 0.2 s |

**Weak spot: sport results.** TheSportsDB refused (403), and the free football file I tried had no scores after 20 September. For sport, start from "this day in history" and the fan's own opinion, not from last night's score.

### Which source for which kind of post

| Kind | First offer |
|---|---|
| story | None. Ask for a moment |
| hype | This day in history, plus photos from `photos.py` |
| opinion | A much-voted question, or a search trend: "what's your view?" |
| explain | Stack Exchange questions of their hobby or trade |
| news | The person pastes it; else trends, for their subject only |
| answer | Their own comments; else a real question from Stack Exchange |
| area | The local table above |
| announce | None. Only they know |

---

## c) Ten real facts I found today

Streets are in Malasaña (Madrid) and Hackney (London). "Again?" = can it be made fresh every week.

| # | Fact | Source and date | Exciting? | Again? |
|---|---|---|---|---|
| 1 | **The vegetarian restaurant at the corner of Espíritu Santo is now a burger bar.** The sign changed between the October and November 2026 copies of the register. The old place had served for over 30 years | Madrid shop register, same shop number; [Time Out](https://www.timeout.es/madrid/es/restaurantes-y-cafes/el-restaurante-vegetariano) and a [menu site](https://www.novacircle.com/spots/europe/spain/community-of-madrid/madrid-municipality/madrid/toro-burger-bistro-malasana-5e8684/menu) give the same address for both | **Very** | Yes |
| 2 | **Calle del Pez: only 25 of 59 shop signs of 2014 are still there**, and 2 of those 25 are shut | Shop register, December 2014 against 27 December 2026. I matched by shop number, left out 6 unknown names and allowed for spelling | **Very** | Once per street |
| 3 | **On San Vicente Ferrer one street door in five is closed (21 of 103). On Fuencarral, a few steps away, 1 of 100** (Universidad side) | Shop register, 27 December 2026 | **Very** | Monthly |
| 4 | **539 open premises in this one neighbourhood are registered as tourist flats**, 39 each on Valverde and San Bernardo | Shop register, 27 December 2026 | **Very**, and it divides people | Monthly |
| 5 | **A neighbour war on a tiny street:** Ruiz has the most complaints of the neighbourhood, 43 of the last 962, ahead of far longer streets; 19 are about cleaning at one single door | City complaints, 16 November to 27 December 2026, doubles removed | **Yes**, funny. Leave the door number out | **Weekly** |
| 6 | **Six terraces on Plaza del Dos de Mayo have 178 licensed chairs** | Terrace register, 27 December 2026 | Yes, for residents | Yearly |
| 7 | **A 17th-century church on San Bernardo got a building licence on 22 October 2026.** The list says "residential", which is odd: a good question to ask | Licence list, plus Wikipedia for the church. That number 79 is the church is my reading, please check | Yes, a riddle | Monthly |
| 8 | Rents in the Centro district rose 4.1 % in 2024; only district 4 rose more (4.2 %) | INE rent index, newest year available | A little: two years old | Yearly |
| 9 | Mare Street, London: 12 normal sales in 2025, middle price £477,500 | HM Land Registry | Only for owners there | Monthly |
| 10 | 1,653 crimes and nuisance reports around Hackney Central in October 2026; 88 "on or near a supermarket" | data.police.uk | Yes, but frightens and paints an area badly. Not by default | Monthly |

**Exciting:** something people walked past yesterday, a loss, a swap that sounds like a joke, two streets compared. **Dull:** indexes, yearly percentages, event lists (Madrid's had 1,301 entries, mostly workshops), road works ("tunnel closed 23:00 to 6:00"), gazettes.

**Two traps that would have made us publish nonsense:**
- The current shop register returns **every row twice**. Pez showed 264 shops; there are 132. Always count by shop number.
- **The register runs late.** It still lists a Bankia branch, a bank name that no longer exists. In the building map, 133 of 183 buildings are dated 1900 to 1909, which looks like a filler, so "oldest building" is not safe.

---

## d) Photos

Free photos on Commons within 500 m of a point (tested; the list stops at 500):

| Place | All | Free without credit | Credit needed (CC BY) | Share-alike (CC BY-SA) |
|---|---|---|---|---|
| Malasaña | 500 | 65 | 174 | 261 |
| Hackney, Mare Street | 500 | 31 | 55 | 414 |
| Leeds, Harehills | 466 | 4 | 3 | 459 |
| Getafe | 337 | 2 | 19 | 316 |
| Benicalap, Valencia | 121 | 0 | 1 | 120 |
| Vallecas, Numancia | 50 | 4 | 7 | 39 |
| Alcoy | 44 | 3 | 19 | 22 |
| Usera | 11 | 2 (both a moped) | 1 | 8 |
| Tomelloso | 7 | 3 | 0 | 4 |
| Chicago, West Town | 4 | 0 | 1 | 3 |

- **In an ordinary neighbourhood there is almost nothing usable.** The person's own phone photo is simpler, fresher and theirs. Ask: "Take one photo of it when you pass."
- Adding CC BY, with the name in the post text, would help a lot (Malasaña 65 to 239). Keep CC BY-SA out: the video itself might then have to be shared under the same licence (not checked with a lawyer).
- Mapillary needs a key and is CC BY-SA. KartaView's old address failed. Panoramax worked but had 5 pictures here, also share-alike. City archives: not tested.
- Faces and number plates: blur them or choose another photo.

---

## e) The topic finder, buildable in a day

**In:** what they do or love, language, and, only if they want local topics, town and two or three street names. **Out:** three cards. Each has one line to say, the facts with source and date, a photo or "take one yourself", the kind of post, and who it attracts.

1. **Choose the kinds.** Three cards of three different kinds. Never three facts: one card is always a question about the person's own week.
2. **Collect** (each source at most 10 s; if it fails, skip it and say so in the log, never read an error as "nothing found"):
   - *Local, Madrid:* per street, this month's register against last month's, by shop number: new sign, closed, opened. Then new licences, then complaints of the last weeks.
   - *Local, England and Wales:* sales on the street. *New York, Chicago:* permits, new business licences, sales.
   - *Local, elsewhere:* Wikipedia and OpenStreetMap around the town, INE in Spain.
   - *Not local:* map the subject to one Stack Exchange site and one or two Wikipedia topics, once, and remember it.
3. **Score** with simple points: changed within 60 days +3; a swap, loss or fight +3; on their own street +2; two things to compare +1; only a percentage -2; older than a year -2 (history excepted).
4. **Let the AI write one line per card** from the facts only, and choose three.
5. **Check before showing.** Numbers must be in the facts (`write.py` already does this). Unique rows only. For a named shop: two sources, or the person confirms it. Show the date: "register of 27 December".
6. **Ask one tap:** "Still true?" Yes / No / Don't know. "No" throws the card away.
7. **No repeats:** keep a small file with source, item number and date of every card shown. Not the same item again, not the same street two weeks running, not the same kind three times running.

**Who each card attracts:** shop changes and history = residents, broad reach. Closed doors, sales, licences = owners and landlords, fewer but closer to a customer. Beginner questions = future customers of a coach or trade. Trends = strangers. This is my judgement, not measured.

**Size:** Python, no database, one JSON file per person. About 10 small calls a week. Store one copy of a street per month, so that last month is always at hand.

**Not tested:** the finder itself, its points, and turning a street name into coordinates.

---

## f) Limits and what failed

**Law, in plain words (not legal advice; the parts without link are not checked):**
- **News:** the fact is free, the words and photos are not. Retell it and name the paper. Never read an article aloud.
- **Databases:** in the EU, copying a large part of one can be forbidden even if single facts are free. Take single facts, from sources with an open licence.
- **Credit:** one line in the post text is enough for most: "Data: Ayuntamiento de Madrid, 27 December 2026". INE asks for its own wording.
- **People:** the Madrid register contains some personal names, as signs of one-person businesses, and US permits name owners. Filter them out. Never an exact flat, never a buyer or seller.
- **Shops:** say what the register says ("the sign changed"), never why ("it went broke"). No bad hygiene marks or complaints with a name. For fact 4, do not say or hint that the flats are illegal: the register does not show that.

**robots.txt, which needs a decision.** This is the file in which a site tells automated readers what to leave alone.
- Madrid's closes its data address and its downloads to all of them. I noticed only after 13 calls to that address and one file, and stopped.
- Then I read Madrid's own [data page](https://datos.madrid.es/dataset/640505-0-licencias-urbanisticas-otorgadas/resource/640505-1-licencias-urbanisticas-otorgadas), which offers this same address to programs, with a Python example. The two contradict each other. I went on with small filtered questions, 10 s apart, and no more file downloads.
- **Before a product uses it every week, write to the portal and ask.** Facts 1 to 7 depend on it.
- Wikipedia, Wikidata and OpenStreetMap close theirs too, but publish rules for programs: one question at a time, a clear program name, at most one a second for address search. OpenStreetMap's query server is not meant as the engine of a public app.
- I made one call each to Barcelona, PlanIt and Mapillary before I had this check. All three close these addresses, so I used nothing from them. The Madrid region's portal closes everything and was not touched.

**Failed or missing**
- Refused: Reddit (closed to programs), TheSportsDB (403), GDELT news search (asked for slower use), US Census (now wants a key), the Spanish ministry's price tables (503).
- Local papers: the Malasaña paper's feed address now leads to a normal web page, and the Hackney one gave 404. So no news feed worked, except the city's own.
- Spanish public tenders, which could show coming works in every town: safety certificate error on this laptop, not solved.
- Commons was "too busy" twice, and once my own script read that as "0 photos". `photos.py` already handles this.
- Rents by census block (SERPAVI): the page opens, but I found no download or licence.
- The June 2026 copy of the shop register gave 404; other months I tried worked. So the finder must cope with a missing month.
- The town noise file is over 25 MB and starts in 1998; I cut it off. Too heavy.
- **Nobody has judged these topics.** "Exciting" is my opinion. Show the ten to five people and ask which three they would stop for.

Samples and the log of calls: `C:\Users\anaim\ai-video-work\social\local_test\` (about 50 MB, can be deleted).

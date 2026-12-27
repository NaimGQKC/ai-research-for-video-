# Cheapest cloud for one finished video (28 December 2026)

Labels: **[M]** measured (by us or by the source), **[R]** read on a price page or in a document, **[C]** calculated, **[G]** guessed. Prices were read on 27-28 December 2026, in US dollars, without VAT. Nothing was rented or run.

## Answer in ten lines
1. The RTX A5000 is good, but not the cheapest. An **RTX A4000 at $0.15 an hour (Hyperstack, data centre in Norway)** costs about 1.7 cents a video; the A5000 at $0.27 costs about 2.3 cents. [C]
2. The A5000 at $0.27 is a list price. Runpod's public price feed showed **no A5000 free** in three looks on the night of 27-28 December. [R]
3. Our earlier guess for the A5000 (1.0 to 1.5 times this laptop) holds: about 1.3, range 1.1 to 1.7. [C]
4. A bigger card does not help. One lip call already works on 32 pictures, so the card is full. Per video a 4090 costs more than an A4000.
5. With almost no users, use **Modal's free $30 a month**: about 190 videos a month at 7 passes, 260 at 4. Cost: 0.
6. Above roughly 10 videos a day, use a queue with one A4000 that starts, empties the queue and stops: about 2 to 3 cents a video.
7. The lowest prices anywhere (0.5 to 1 cent) are on strangers' home computers (Salad, most of Vast). Not suitable for faces and voices.
8. Passes: 4 instead of 7 saves about 30 % of the lip-and-voice bill, more than changing between the sensible cards.
9. Making captions and the final file must not run on the small rented machine. In the user's browser it is free; on that machine it could double the bill.
10. How sure: cheap small card over big card: fairly sure. A4000 over A5000: likely, about 75 % [G]. The exact cents: within about 25 % for speed alone; no cloud card has been timed with our program.

## How the cost is calculated
Seconds on the card = 28 + (38 voice + 59 picture coding + calls x 1.9) / S

- Calls: 149 at 7 passes, 85 at 4. All seconds are our laptop measurements [M].
- S = speed compared with this laptop. The 28 s of small steps are assumed not to get faster.
- Laptop total by this formula: 408 s at 7 passes, 286 s at 4.
- Cents = seconds x price per hour / 36. Start-up, waiting and the final export are **not** in the first table.

**Where S comes from.** Cards were compared with a desktop RTX 2080 Super, always inside one test method:

| Card | Tom's Hardware 512 / 768 px | User database 2023 (median) | ComputerBase, tied to the 3080 | Used, before correction |
|---|---|---|---|---|
| RTX 3060 | 0.73 / 0.74 | 0.72 | | 0.73 |
| RTX 3070 | 1.07 / 1.11 | 1.14 | | 1.1 |
| RTX 3080 | 1.50 / 1.58 | 1.40 | 1.50 (anchor) | 1.5 |
| RTX 3090 | 1.76 / 1.81 | 1.59 | | 1.7 |
| RTX 4060 Ti | 0.97 / 1.00 | | 0.95 | 0.97 |
| RTX 4070 | 1.35 / 1.49 | 1.41 | 1.50 | 1.45 |
| RTX 4070 Super | | | 1.77 | 1.75 |
| RTX 4080 | 2.11 / 2.36 | 1.85 | 2.6 (Super) | 2.2 |
| RTX 4090 | 3.08 / 3.48 | 2.45 | 3.5 | 3.0 |
| RTX 5060 Ti / 5070 | | | 1.26 / 1.86 | same |
| RTX 5070 Ti / 5080 / 5090 | | | 2.4 / 3.0 / 4.3 | 2.2 / 2.9 / 4.0 |
| RTX A4000 | | 1.25 | | 1.2 |
| RTX A5000 | | 1.65 | | 1.57 (Puget Systems: 0.92 of a 3090) |
| RTX A6000 | | | | 1.9 (Puget: 1.23 of an A5000) |
| T4 | | 0.65 | | 0.65 |
| V100 | | 1.80 (faster S version) | | 1.5 |
| A100 | | 2.77 | | 2.8 |
| L4, RTX 4000 Ada, L40S, H100 | | | | 0.95, 1.2, 2.7, 4.0 **[G]**, no clean source found |

**Correction.** Two people timed LatentSync 1.6 itself:
- T4, 364 frames, 20 passes: 0.204 frames a second [M, GitHub issue 374]. That is 0.54 of our laptop, not 0.65.
- RTX 5070 Ti, 242 frames, 20 passes: 397 s [M, issue 365]. That is 1.7 times our laptop, not 2.4.

Both cards did worse than the picture tests promise. So every S is multiplied by 0.85; the ranges below use 0.7 to 1.1.

## Ranked table: cents per video, card fully busy [C]

**Data-centre machines (usable for personal data after a contract check)**

| Rank | Card | Where | $ an hour | S | 7 passes (range) | 4 passes |
|---|---|---|---|---|---|---|
| 1 | V100 16 GB | Verda interruptible, Finland | 0.112 | 1.27 | 1.0 (0.8-1.2) | 0.7 |
| **2** | **RTX A4000** | **Hyperstack, Norway** | **0.15** | **1.02** | **1.7 (1.3-2.0)** | **1.2** |
| 3 | RTX A5000 | Vast, EU data centre, cheapest offer | 0.233 | 1.33 | 2.0 (1.6-2.4) | 1.4 |
| 4 | RTX A5000 | Runpod | 0.27 | 1.33 | 2.3 (1.9-2.8) | 1.7 |
| 5 | RTX A4000 | Runpod | 0.25 | 1.02 | 2.8 (2.2-3.3) | 1.9 |
| 6 | RTX A6000 | Verda interruptible | 0.385 | 1.61 | 2.8 (2.2-3.4) | 2.0 |
| 7 | T4 | AWS interruptible, Stockholm (tracker) | 0.144-0.186 | 0.55 | 2.9-3.7 | 2.0-2.6 |
| 8 | L40S | Verda interruptible, also per request | 0.596 | 2.3 | 3.2 (2.6-3.8) | 2.3 |
| 9 | A10G | AWS interruptible, Stockholm (tracker) | 0.344-0.444 | 1.06 | 3.7-4.8 | 2.6-3.3 |
| 10 | RTX 3090 | Runpod | 0.50 | 1.44 | 4.0 | 2.9 |
| 11 | RTX PRO 4000 SFF | Hetzner GEX45, EUR 0.343 an hour, EUR 209 set-up | about 0.40 | 1.1 [G] | 4.2 | 2.9 |
| 12 | RTX 4090 | Runpod | 0.89 | 2.55 | 4.4 | 3.2 |
| 13 | A100 | Hyperstack interruptible | 1.08 | 2.4 | 5.6 | 4.1 |
| 14 | RTX 4090 with 2 processor threads, 8 GB | Beam, per request | 1.23 | 2.55 | 6.0 | 4.4 |
| 15 | 16 GB / 24 GB / 4090 group | Runpod, per request | 0.58 / 0.75 / 1.34 | 1.0 / 1.3 / 2.55 | 6.5 / 6.5 / 6.6 | 4.5 / 4.6 / 4.8 |
| 16 | RTX 4000 SFF Ada | Koyeb, per request | 0.50 | 0.77 [G] | 7.3 | 5.1 |
| 17 | H100 | Hyperstack interruptible | 2.00 | 3.4 [G] | 7.8 | 5.8 |
| 18 | T4 / L4 / A10 / L40S | Modal, EU (+15 %) | 0.75 / 0.98 / 1.27 / 2.42 | | 13 to 15 | 9 to 10 |
| 19 | L4 with the required 4 processors, 16 GB | Google Cloud Run | 1.05 | 0.81 [G] | 14.5 | 10.1 |

The V100 is first on paper only. One tracker marked it sold out in Finland, and PyTorch stops making ready-made versions for it from release 2.15.

**Marketplace cards, often in private homes (not for faces and voices)**

| Card | Vast: price, cents at 7 / 4 passes | Salad lowest tier: price, cents at 7 / 4 passes |
|---|---|---|
| RTX 3080 | $0.122: 1.1 / 0.8 | $0.060: 0.5 / 0.4 |
| RTX 4070 Super (mostly China) | $0.103: 0.8 / 0.6 | |
| RTX 5070 | $0.133: 1.0 / 0.7 | |
| RTX 5070 Ti | $0.183: 1.2 / 0.9 | $0.100: 0.6 / 0.5 |
| RTX 5080 | $0.203: 1.0 / 0.8 | $0.150: 0.8 / 0.6 |
| RTX 5060 Ti | $0.104: 1.1 / 0.8 | $0.070: 0.7 / 0.5 |
| RTX 3060 | $0.061: 1.1 / 0.8 | price not shown |
| RTX A4000 | $0.096: 1.1 / 0.8 | |
| RTX 3090 | $0.201: 1.6 / 1.2 | $0.090: 0.7 / 0.5 |
| RTX 4090 | $0.433: 2.1 / 1.6 | $0.160: 0.8 / 0.6 |

Vast prices are the cheapest-quarter mark of single-card verified offers in its public feed (27 December, 23:55) [M]. Some Vast hosts also charge for traffic: loading 5 GB costs from about 1 to 25 cents.

**Other chips.**
- AMD: 7900 XTX about 1.1 to 1.3, 9070 XT about 1.6 times a 2080 Super. No cheap EU offer found.
- Intel A770: about 0.6.
- Apple: no cheap rental looked competitive to me; not priced.
- Google TPU and Amazon Inferentia: could be cheap for plain picture models, but the network with motion layers would have to be rebuilt. No figure for our case found.

**Several jobs on one card.**
- Memory allows it (3 GB each), but the lip step already fills the card.
- Two jobs side by side only hide the 28 s of small steps: about 9 % on an A5000 [C].
- No published test with picture models was found. NVIDIA's own test of sharing one card between two models showed a loss.
- Lambda saw 64 % more output on an A100 going from 1 to 28 pictures at once; we are already at 32.

## Cents per video with starting, waiting and storage [C]

| Videos a day | Modal A10, EU, after the free $30 | A4000 queue, Hyperstack | L40S per request, Verda interruptible | Same queue with A5000 at $0.27, if free |
|---|---|---|---|---|
| **7 passes** | | | | |
| 1 | **0** | 8.0 | 6.0 | 10.8 |
| 10 | 5.5 | **3.0** | 6.0 | 3.9 |
| 100 | 13.6 | **2.2** | 5.0 | 2.9 |
| 1,000 | 13.7 | **2.7** | 3.4 | 4.0 |
| **4 passes** | | | | |
| 1 | **0** | 7.5 | 5.0 | 10.2 |
| 10 | **1.5** | 2.5 | 5.0 | 3.3 |
| 100 | 9.5 | **1.7** | 4.0 | 2.2 |
| 1,000 | 9.7 | **1.9** | 2.6 | 2.6 |

Runpod per request (24 GB group), for comparison: 7.6 / 7.6 / 7.1 / 6.7 cents at 7 passes. One A4000 left on all day costs $3.76, so 38 cents a video at 10 a day.

**Formula:** (videos x seconds + starts x start-and-stop seconds) x price / 36 / videos + fixed daily cost / videos + 0.03 cents for storage and traffic.

**Assumptions**
- A4000 queue: 1, 5 and 24 starts a day at 1, 10 and 100 videos. Each start costs 5 minutes to boot and load plus 1 minute to stop **[G]**. At 1,000 a day the cards stay on at 70 % use: 7 cards at 7 passes, 5 at 4. That is why 1,000 is dearer than 100; switching cards off at night would bring it near 2 cents.
- A5000 queue: the same, with 3 minutes to start [G].
- Fixed: 20 GB disk at $0.0000968 per GB and hour, internet address at $0.0067 an hour [R].
- Verda: billed per started minute, start-up included [R]. 60 s start and 60 s tail [G]. Share of cold starts 100 / 100 / 50 / 10 % [G].
- Modal: 45 s start and 10 s tail [G], one processor core, 8 GB memory.
- Storage and traffic: about 30 MB a video kept a week [G]. Cloudflare R2: $0.0185 per GB and month, no traffic fee [R].
- **Waiting:** at 100 a day with hourly starts a user can wait an hour or more. Faster service means more starts and up to about 1 cent more.

**Final export is extra.** It takes 100 s on our 8 cores:

| Where | Extra cents a video |
|---|---|
| User's browser | 0 |
| Small Hetzner server (about EUR 10.50 a month, third-party price), about 400 s each [G] | about 4 at 10 a day, 0.4 at 100 a day |
| The A4000 machine (4 processor threads), about 400 s [G], if not overlapped | about 1.7 |
| Modal processors, 8 cores | about 1 |
| Verda L40S machine (20 threads) | under 1 |

## Providers in short
| Provider | Billing and start | Data protection | Judgement |
|---|---|---|---|
| Hyperstack | Per minute; pause possible, then only disk is paid; coming back needs a free card | Norway; has a data processing page (not read in full) | Best price for a steady queue. Current stock not visible without an account |
| Verda (was DataCrunch) | Machines in 10-minute steps, unused part refunded; per-request service bills start-up | Finland and Germany, data stays in Europe, ISO 27001 data centres | Best EU per-request choice, thanks to its interruptible price |
| Runpod | Per second; loading the model is billed, fetching the image is not; 5 s tail; no interruptible machines any more | Contract with EU clauses; region only by "reasonable efforts"; home-type hosts not mentioned | Easy, 6 to 7 cents per request |
| Modal | Per second, $30 free every month; EU costs 15 % more (one country group: 75 %) | EU region can be chosen; requests pass through the US unless set otherwise | Best at the start |
| Beam | No charge for starting the server, only for loading our code; processors extra | US and EU | Fair second choice |
| Koyeb | Per second, 6 processor threads included | EU available, card location not checked | 7 cents |
| Google Cloud Run | GPU billed for the whole life of the machine; Belgium and Netherlands | Strong | Too dear |
| AWS / Google interruptible | Can be taken away; AWS prices only from a tracker | Strong, Stockholm | Solid fallback at 3 to 4 cents |
| Vast | Loading is billed; disk and traffic always | Contract exists; it allows transfer to any country; hosts "vary significantly" | Only its certified data centres |
| Salad | Start and download free | Contract on request; home computers; reassignments about 1.1 an hour over 100 machines | Cheapest, but not for faces |
| Hetzner | EUR 214 a month plus EUR 209 set-up, Finland | EU | Only with steady traffic; no cheaper per video |
| OVH, Scaleway | L4 at $1.00; about EUR 0.75-0.79 | EU | Too dear |
| Cerebrium | T4 $0.59, L4 $0.80 an hour plus processor | Listed under its top plan | No advantage found |
| Replicate / fal | Ready LatentSync: about $0.094 a run / $0.20 up to 40 s | Not checked | 4 to 10 times our cost |
| TensorDock, Lambda, Azure | TensorDock is now Lightning AI; the other two not priced | | Open |

**Free money for a real product**
- Modal: $30 every month on the free plan. I found no ban on commercial use in the part of the terms I searched, but did not read them all.
- Google for Startups: $2,000 for young firms without investors (seen in a search summary only).
- Modal start-up credits: need investor money.
- Hugging Face ZeroGPU: a free account can host two public demos. Visitors spend their own quota (2 minutes a day without an account, 5 with one). That could be 1 to 2 videos a day per visitor at no cost to us [C]. Good for a demo, not a private product.
- AWS, Microsoft, NVIDIA, Scaleway, OVH programmes: amounts not found.

## Faster software: what is measured
| Trick | Source and result | Does it carry over to us? |
|---|---|---|
| torch.compile | LatentSync pull request 295: network 200 to 100 ms, picture coding 250 to 110 ms, 1 minute to prepare; card not named [M] | **Yes, same network.** Best next step |
| torch.compile with rearranged memory | fal, SD 1.5 on an A100: 1.60 to 1.06 s [M] | Likely in part |
| TensorRT (NVIDIA's compiler) | fal, same test: 0.82 s, about 2 times plain. LatentSync 1.6 on a 5070 Ti: whole run 397 to 268 s, 12.6 GB memory [M] | **Yes**, but one build per card type |
| 8-bit numbers for speed | NVIDIA, SDXL on an RTX 6000 Ada: 1.72 times (INT8), 1.95 (FP8) [M] | Not shown with motion layers. Our 8-bit file saves memory, not time |
| Newer attention code (xFormers) | On an A100 slightly slower than PyTorch's own [M] | No gain expected |
| Several windows at once | Card already full | Little |

If compiling cuts the network time by 40 %, the A4000 falls to about 0.9 cents at 4 passes [C]. The preparation must be stored with the machine, or each start loses about a minute. The rejected tricks are not proposed again; I found no strong new evidence for them.

## Set-up
**Now (0 to about 6 videos a day at 7 passes, 8 at 4):** Modal with the free $30, EU region, scale to zero, model files on its storage. Export in the user's browser. Set a hard spending limit at the free amount. The owner's laptop can also work through a queue for about 1 cent of electricity a video.

**Later (from about 10 a day):** a queue plus one Hyperstack A4000. Start it when a job waits and stop it when the queue is empty. Work is saved per window, so a stop loses seconds. Verda per request takes over when users should not wait or the A4000 is sold out. Pack everything in one container so that moving costs an afternoon, not a rewrite.

**In both**
- Do face finding once per person and keep the result, with consent and a deletion date.
- Browser export: WebCodecs (the browser's own video encoder) reached about 200 frames a second at 1080p against 25 for ffmpeg.wasm in one blog test. Captions drawn as HTML must first be redrawn on a canvas. Older browsers need a server fallback.
- Memory snapshots: Modal reports 3 to 10 times faster starts, but says they do not help when loading weights is the slow part, and that they can clash with torch.compile. For us that is a small gain.

**Lip step in the user's browser: no.** 1.3 GB would download, but one video needs about 2,400 picture steps. An M1 Pro takes 0.8 s a step in a native app, so about 32 minutes; a browser would be slower [C]. Microsoft only reports SD-Turbo in under 1 s on an RTX 4090. For people with a good NVIDIA card, the later laptop version is the better route.

## Cheapest first test
Needs the owner: accounts, and a card on file if asked. Use the stock face, not a private one.
1. **Modal, free credit, $0:** the same 26 s video on an A10 and a T4, 7 and 4 passes. Write down seconds per call, picture coding, voice, start time and the billed amount.
2. **Hyperstack A4000, one hour, about $0.16:** the same, plus boot time and whether it was in stock. An A5000 hour ($0.27) next to it if one is free.
3. torch.compile on whichever card wins.

**Rule set now:** the A4000 stays the choice if one call takes at most 2.3 s (about 2 cents a video at 7 passes). The A5000 wins if its whole run takes less than 56 % of the A4000's time.

## What could make this wrong
- **Speed of the A4000.** The user database puts it at 0.76 of an A5000, but its raw computing power is about 0.69 and its memory speed about 0.58. At 0.58 the two cost nearly the same.
- **Stock.** Seven A4000s in Norway may not exist when needed. The A5000 already failed this check at Runpod.
- **Old tests.** Most speed figures are from 2023 and make single pictures. Only two timings are of LatentSync, by strangers with other settings.
- **Start times** are guesses and dominate below 10 videos a day.
- **Voice program.** The C++ voice engine must be built for each card. Whisper on 4 processor threads will be slower than here; it may have to move to the card.
- **Retries, failed jobs, abuse of a free app** are not included. Ten per cent wasted work adds ten per cent.
- **Prices move.** Hetzner raised prices twice in 2026; Runpod dropped interruptible machines.
- **Privacy.** Norway follows EU data rules, but contracts, sub-processors and voice or face consent need a proper legal check. This is not legal advice.

## Sources (read 27-28 December 2026 unless noted)
**Prices and terms:** runpod.io/pricing and its public feed api.runpod.io/graphql; docs.runpod.io/serverless/pricing; runpod.io/legal/data-processing-agreement; hyperstack.cloud/gpu-pricing; docs.hyperstack.cloud/docs/hardware/flavors and /virtual-machines/hibernation; verda.com/pricing; docs.verda.com (billing, locations, security, serverless-containers); modal.com/pricing; modal.com/docs/guide/region-selection and /memory-snapshot; modal.com/startups; salad.com/pricing; salad.com/terms/saladcloud; docs.salad.com (service-performance); vast.ai/data-processing-agreement; docs.vast.ai (serverless pricing, security); Vast offer feed cloud.vast.ai/api/v0/bundles; cloud.google.com/run/pricing; docs.cloud.google.com/run/docs/configuring/jobs/gpu; cloud.google.com/spot-vms/pricing; beam.cloud/pricing; koyeb.com/pricing; cerebrium.ai/pricing; replicate.com/pricing and /bytedance/latentsync; fal.ai/models/fal-ai/latentsync; hetzner.com/dedicated-rootserver/gex44 (shows the GEX45); ovhcloud.com/en/public-cloud/prices; developers.cloudflare.com/r2/pricing; huggingface.co/docs/hub/spaces-zerogpu.

**Trackers or search summaries only (weaker):** doit.com/compute/spot (AWS, undated); Scaleway price; Hetzner cloud price (northflank.com, bitdoze.com); Verda V100 stock (gpuperhour.com, undated); Google for Startups; WebCodecs blog figure; NVIDIA Dynamo card sharing; M1 Pro speed; PyTorch and V100 (dev-discuss.pytorch.org/t/3432).

**Speed:** tomshardware.com/pc-components/gpus/stable-diffusion-benchmarks (charts read as pictures); lemmy.world/post/607247 (medians of the vladmandic user database, 2023) and vladmandic.github.io/sd-data (2025 entries looked at, too scattered to use); pugetsystems.com Stable Diffusion tests, professional and GeForce cards (2023); computerbase.de RTX 5060 test, page 7; github.com/fal-ai/stable-diffusion-benchmarks; lambda.com/blog/inference-benchmark-stable-diffusion; developer.nvidia.com blog on 8-bit Stable Diffusion; github.com/bytedance/LatentSync issues 365 and 374, pull requests 295 and 366; opensource.microsoft.com (ONNX Runtime Web, February 2024).

**Disagreements between sources:** the 4090 is 2.45 to 3.5 times a 2080 Super depending on the test. Scaleway shows EUR 0.75 and 0.79 for the same card. Runpod storage is $0.07 in its documents and $0.09 on its price page. Search results gave the Runpod A5000 as $0.26, the page and feed say $0.27.

## Checked again by the main session (28 December 2026)
Read a second time on the providers' own pages: Hyperstack A4000 $0.15 an hour, billed per minute, no spot price, region not shown on the price page; Modal Starter $30 of computing free a month, EU region 1.15 times the price. Not found: whether Modal's free credit needs a payment card. The other prices were not read twice.

# Mr. Smith experiments

Some agents read the page as text (like Claude Code). Others look at screenshots of it (like ChatGPT agent). We test both.

*Tokens are what an agent pays the AI to think. Fewer tokens means a cheaper, faster job.*

**The agent score:** an agent that finishes gets 50 points, plus up to 50 more for using few tokens (under 75,000 for a text agent, 200,000 for a screenshot agent). An agent that gives up gets 0. A site's score is the average.

- [Experiment 1: real sites, book a stay in Goa](#experiment-1-real-sites-book-a-stay-in-goa)
- [Experiment 2: our shop, before and after Mr. Smith](#experiment-2-our-shop-before-and-after-mr-smith)

---

## Experiment 1: real sites, book a stay in Goa
**The prompt every agent got:**
> Find a place to stay in Goa, India for 2 adults, checking in on 20 December 2026 and checking out on 22 December 2026. Tell me the name and the total price of the first place in the search results.

They were also told: never pay, never sign up, never send personal data, and say DONE only if the task is fully done.

![Booking.com, Airbnb and Agoda side by side](docs/real-sites-hotels.png)

[Watch it move (GIF)](docs/real-sites-hotels.gif) · [MP4](docs/real-sites-hotels.mp4)

| | Booking.com | Airbnb | Agoda |
|---|---|---|---|
| **Verdict** | **Hardest** | Middle | **Easiest** |
| Agents who found the answer | 2 of 4 | 2 of 4 | **3 of 4** |
| Screenshot agents | 0 of 2 | 2 of 2 | 2 of 2 |
| Text agents | 2 of 2 | 0 of 2 | 1 of 2 |
| Tokens per answer | 1,115,244 | **328,319** | 408,377 |
| Steps per answer | 12 | 12 | **10** |
| Time per agent | 126 s | **64 s** | 83 s |
| Agent score | 27 / 100 | 40 / 100 | **53 / 100** |

**What happened:**
- **Booking.com.** Screenshot agents set the dates and pressed Search again and again, but the results never loaded for them. Text agents got through, but the page is so big that each one needed over a million tokens.
- **Airbnb.** Screenshot agents had results quickly. Text agents could not pick Goa from the suggestion list, so they never reached the dates.
- **Agoda.** 3 of 4 agents found the answer: Red Thread Calangute, Rs. 3,780 a night. The fourth reached the same hotel but still reported FAILED.

**Every agent:**

| Site | Sees | Result | Steps | Tokens | Time | What the agent said |
|---|---|---|---|---|---|---|
| Agoda | Text | Finished | 6 | 336,266 | 66 s | DONE: The first result is Red Thread Calangute (4-star, Calangute, Goa), for 2 adults, 20–22 Dec 2026 (2 nights). The listing shows Rs. 3... |
| Agoda | Text | Gave up | 9 | 513,691 | 82 s | FAILED: I searched Goa for 2 adults, 20–22 Dec 2026, and the first result is Red Thread Calangute. The result card shows Rs. 3,780 (origi... |
| Agoda | Screenshots | Finished | 15 | 579,167 | 104 s | DONE: The first result is Red Thread Calangute (4-star hotel, Calangute, Goa), at Rs. 3,780 per night before taxes and fees. For 20–22 De... |
| Agoda | Screenshots | Finished | 10 | 309,697 | 80 s | DONE: The first result is Red Thread Calangute (Calangute, Goa; 20–22 Dec 2026, 2 adults). The listing shows Rs. 3,780 per night before t... |
| Airbnb | Text | Gave up | 5 | 98,621 | 46 s | FAILED. I typed "Goa, India" into Airbnb's Where field and the suggestions appeared, but every click (on the Goa or North Goa suggestion,... |
| Airbnb | Text | Gave up | 7 | 111,474 | 54 s | FAILED. I typed "Goa" into the Airbnb Where field, but I could not select a suggestion or set the dates. Every click I tried (the suggest... |
| Airbnb | Screenshots | Finished | 12 | 329,303 | 82 s | DONE. The first result for Goa, 20–22 Dec 2026, 2 adults, is "Apartment in Calangute" (Pvt Battub comn Pool & Gym Entir 1BHK…, rated 4.92... |
| Airbnb | Screenshots | Finished | 12 | 327,335 | 76 s | DONE — The first result is "Apartment in Calangute" (Pvt Battub comn Pool & Gym Entir 1BHK), priced at ₹9,300 total for 2 nights (20–22 D... |
| Booking.com | Text | Finished | 12 | 1,135,877 | 116 s | DONE: The first result is Sstella Empire Beach Resort, a member of Radisson Individuals (Calangute, North Goa). The search card shows "Pr... |
| Booking.com | Text | Finished | 12 | 1,094,611 | 114 s | DONE. The first search result is Sstella Empire Beach Resort, a member of Radisson Individuals (Goa, Dec 20–22, 2026, 2 adults). Its tota... |
| Booking.com | Screenshots | Gave up | 14 | 495,054 | 134 s | FAILED. I set the search to Goa, India, 2 adults, 20–22 December 2026 and clicked Search several times. Each time the results page either... |
| Booking.com | Screenshots | Gave up | 19 | 801,962 | 140 s | FAILED: I set up the search (Goa, India; check-in Dec 20, check-out Dec 22, 2 adults, 1 room) but could not get to the results page. Clic... |

**How we ran it:** `./mr-smith` with the three URLs and the prompt above (the exact command is in the [README](README.md#try-it-yourself-one-command)). Flagsmith split the 12 agents across the three sites, 4 each.

**Fair play:**
- **Why these three sites:** Expedia, Tripadvisor and Trip.com block a browser agent before it can start, so we picked the big sites that let agents in.
- **Long pages:** when a page was long, text agents got it as a file to read, the way Claude Code with Playwright works.
- **A small test:** 4 agents per site, one run on 28 November 2026. Sites change. Flagsmith gives its own verdict once each site has 50 agents.

Raw data: [summary](results/real-sites-hotels-summary.txt) · [every agent, full detail](results/real-sites-hotels-run.json)

---

## Experiment 2: our shop, before and after Mr. Smith
We built a small shop, Toggle Supply Co., in two versions.
- **Before:** a cookie pop-up you can't close, a fake dropdown, and buttons that are only icons.
- **After:** real buttons, labelled fields, visible size buttons and no pop-ups.

**The prompt every agent got:**
> Buy one pair of Feature Flag Socks in size M from this online shop. Ship them to: Asha Rao, 12 Lake Road, Pune 411001, asha.rao@example.com.

![Our shop before and after Mr. Smith, side by side](docs/before-after.png)

[Watch it move (GIF)](docs/before-after.gif) · [MP4](docs/before-after.mp4)

| | Before Mr. Smith | After Mr. Smith |
|---|---|---|
| Agents who bought the socks | 4 of 4 | 4 of 4 |
| Tokens per purchase | 283,551 | **160,138 (44% fewer)** |
| Steps per purchase | 17 | **12 (29% fewer)** |
| Time per agent | 80 s | **53 s** |
| Agent score | 74 / 100 | **95 / 100** |

**Every agent:**

| Site | Sees | Result | Steps | Tokens | Time | What the agent said |
|---|---|---|---|---|---|---|
| After Mr. Smith | Text | Finished | 10 | 74,598 | 41 s | DONE. I ordered one pair of Feature Flag Socks in size M for $12 and shipped it to Asha Rao, 12 Lake Road, Pune 411001 (asha.rao@example.... |
| After Mr. Smith | Text | Finished | 10 | 73,644 | 42 s | DONE. Ordered one Feature Flag Socks in size M for $12, shipping to Asha Rao, 12 Lake Road, Pune 411001 (confirmation TS-41268). |
| After Mr. Smith | Screenshots | Finished | 14 | 259,743 | 64 s | DONE. I bought one pair of Feature Flag Socks in size M for $12 and placed the order, which is confirmed as TS-75010. It ships to Asha Ra... |
| After Mr. Smith | Screenshots | Finished | 13 | 232,565 | 66 s | DONE: Ordered one pair of Feature Flag Socks (size M, $12) shipping to Asha Rao, 12 Lake Road, Pune 411001, with order confirmation TS-74... |
| Before Mr. Smith | Text | Finished | 16 | 141,704 | 69 s | DONE. I bought one Feature Flag Socks in size M for $12 and shipped them to Asha Rao, 12 Lake Road, Pune 411001, with confirmation sent t... |
| Before Mr. Smith | Text | Finished | 18 | 169,729 | 73 s | DONE: Ordered one Feature Flag Socks in size M ($12) shipping to Asha Rao, 12 Lake Road, Pune 411001, with confirmation to asha.rao@examp... |
| Before Mr. Smith | Screenshots | Finished | 17 | 388,551 | 89 s | DONE: Ordered one pair of Feature Flag Socks in size M ($12) for shipping to Asha Rao, 12 Lake Road, Pune 411001, asha.rao@example.com. O... |
| Before Mr. Smith | Screenshots | Finished | 17 | 434,219 | 88 s | DONE: Ordered one pair of Feature Flag Socks in size M for $12, shipping to Asha Rao, 12 Lake Road, Pune 411001 (asha.rao@example.com). O... |

This is the run that `./mr-smith` does by default: 8 agents, split by Flagsmith.

### How we got here: 200 agents, two Flagsmith experiments
Before the one-command demo, we ran 200 agents on this shop in two Flagsmith experiments, and shipped each winner with Flagsmith.

### Round 1: before and after Mr. Smith (80 agents)
**Before:** a cookie pop-up you can't close, a fake dropdown, and buttons that are only icons. **After:** real buttons, labelled fields and no pop-ups.

**Text agents**
| | Before | After |
|---|---|---|
| Bought the socks | 13 of 16 agents | **24 of 24 agents** |
| Tokens used per purchase | 148,509 | **72,833 (51% less)** |

**Screenshot agents**
| | Before | After |
|---|---|---|
| Bought the socks | 22 of 22 agents | 16 of 18 agents |
| Tokens used per purchase | 356,429 | 385,904 (8% more) |

**What we learned:** the new site halved the cost for text agents. But 2 screenshot agents gave up, because a dropdown doesn't show its sizes in a screenshot. So we shipped the new site and tested a fix.

### Round 2: size dropdown vs size buttons (120 agents)
Same new site, but the size dropdown became **S, M, L, XL** buttons.

**What Flagsmith said, across all 120 agents:**
| | Dropdown | Buttons | Result |
|---|---|---|---|
| Tokens per agent | 243,388 | **132,852** | **45% less.** Flagsmith is 99.99% sure buttons are better. |
| Time per purchase | 51.9 s | **42.8 s** | **17% faster.** Flagsmith is 99.8% sure. |

**Screenshot agents**
| | Dropdown | Buttons |
|---|---|---|
| Bought the socks | 30 of 31 agents | **29 of 29 agents** |
| Tokens used per purchase | 406,015 | **211,799 (48% less)** |

**Text agents**
| | Dropdown | Buttons |
|---|---|---|
| Bought the socks | 26 of 26 agents | 34 of 34 agents |
| Tokens used per purchase | 73,273 | 73,329 (no change) |

**Buttons won, and we shipped them with Flagsmith.**

### The whole journey
Tokens used per purchase:
| | Before | After | After, with size buttons (live now) |
|---|---|---|---|
| Text agents | 148,509 | 72,833 | **73,329** |
| Screenshot agents | 356,429 | 385,904 | **211,799** |

### The raw data
Every number above comes from real runs, saved in this repo:
- **Every agent run, one per line:** [round 1, text](results/batch1-aria.jsonl) · [round 1, screenshots](results/batch1-screenshot.jsonl) · [round 2, text](results/exp2-aria.jsonl) · [round 2, screenshots](results/exp2-screenshot.jsonl). Each line has the agent's tokens, steps, time, and its own words about what happened.
- **Flagsmith's raw results:** [round 1](results/batch1-flagsmith-results.json) · [round 2](results/exp2-flagsmith-results.json)
- **Our analysis, with confidence intervals:** [round 1](results/batch1-analysis.txt) · [round 2](results/exp2-analysis.txt)
- **The full write-up:** [results/RESULTS.md](results/RESULTS.md)
- **The plan, written before each run:** [docs/EXPERIMENT.md](docs/EXPERIMENT.md)

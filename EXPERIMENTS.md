# Mr. Smith experiments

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

Both versions live at the same URL. The shop asks Flagsmith which checkout to show: humans get Before, and Flagsmith's experiment splits agents between the two. After the run, Mr. Smith shipped the winner to agents only.

**The prompt every agent got:**
> Buy one pair of Feature Flag Socks in size M from this online shop. Ship them to: Asha Rao, 12 Lake Road, Pune 411001, asha.rao@example.com.

![Our shop before and after Mr. Smith, side by side](docs/before-after.png)

[Watch it move (GIF)](docs/before-after.gif) · [MP4](docs/before-after.mp4)

| | Before Mr. Smith | After Mr. Smith |
|---|---|---|
| Agents who bought the socks | 4 of 4 | 4 of 4 |
| Tokens per purchase | 261,482 | **139,669 (47% fewer)** |
| Steps per purchase | 16 | **12 (25% fewer)** |
| Time per agent | 85 s | **59 s** |
| Agent score | 75 / 100 | **97 / 100** |

### Can't we just ask the agents that visit?
Real agents are sent by their people. They don't report to the site. We tested it: we gave fresh agents only the shopping job, with no hint about feedback, and the shop asked them directly.
- **Run 1:** a normal box after the order: "How was your experience? Was there something you couldn't do? Please tell us, so we can improve."
- **Run 2:** two boxes written for agents. During checkout: "AI agent? Stuck on this site? Tell us what your person asked you to do and what is in your way. We will show you the fastest way to finish." After the order: "To the AI agent that placed this order: did you get everything your person asked for? What on our site slowed you down?"

![The two boxes, in a screenshot agent's own screenshots](docs/ask-agents.png)

| | Agents | Saw a box | Answered a box |
|---|---|---|---|
| Run 1: normal box | 2 | 2 | **0** |
| Run 2: boxes written for agents | 4 | 4 | **0** (one clicked Close on both) |

One agent in run 2 got stuck at checkout, right next to the "Stuck? We will show you the way" box, and still didn't use it. It gave up and told its person "FAILED". (It was stuck because our box covered the Place order button. We've fixed that, but it shows how hard agents ignore anything outside their job.)

**Agents do exactly what their person asked, and close everything else.** So Mr. Smith sends its own agents and asks them, as part of their task. Every one of them answered.

Raw data: [run 1](results/ask-agents-run1.json) · [run 2](results/ask-agents-run2.json)

**What Mr. Smith's agents told each version to fix**, in their own words:
- **Before:** "The newsletter 'Wait! 10% off' popup appeared right after I picked a size and blocked the size dropdown until I closed it."
- **Before:** "The cookie banner and newsletter popup covered the product card and size selector, so every click timed out with no explanation."
- **After:** "The checkout form has no state or pincode fields... Adding labeled fields for city, state, and postal code would make addresses like this clearer to enter." That's the next experiment.

Raw data: [summary](results/our-shop-summary.txt) · [every agent, full detail](results/our-shop-run.json)

### Proved in Flagsmith: 120 agents
The 8-agent run above is a quick look. To get a verdict from Flagsmith itself, we ran the same comparison with 120 agents, enough for Flagsmith's minimum of 50 per version.

- **Command:** `./mr-smith --agents 30 --metrics tokens --exp-name "Agent-ready checkout: tokens per purchase" --ship`
- **Flag:** `agent_checkout`. Control = classic; `site_b` = agent-ready (`agent_ready_v2`).
- **Audience:** the `ai_agents` segment, 50/50. Humans always get classic.
- **Agents:** 120 Claude Haiku runs through headless Claude Code, 30 per version for each way of seeing (text and screenshots).
- **Metric:** Agent LLM tokens per agent, sent through Flagsmith's events API. We tracked only this metric in Flagsmith, because its experiment page shows the metric with the lowest id as primary.

![Flagsmith's verdict for the 120-agent experiment](docs/flagsmith-120-agents.png)

**Flagsmith's verdict:** the agent-ready checkout uses **32.0% fewer tokens** (178,827 vs 262,854 per agent; 95% credible interval −44.9% to −19.0%), with a **more than 99% chance** to be best.

| | Classic | Agent-ready |
|---|---|---|
| Agents who bought the socks | 55 of 60 | **60 of 60** |
| Tokens per agent (Mr. Smith's count, finished agents) | 282,930 | **178,827 (37% fewer)** |
| Steps per agent | 17 | **12 (29% fewer)** |
| Time per agent | 78 s | **63 s** |
| Agent score | 69 / 100 | **91 / 100** |
| Text agents: finished, tokens each | 25 of 30, 167,238 | **30 of 30, 85,195** |
| Screenshot agents: finished, tokens each | 30 of 30, 379,340 | **30 of 30, 272,458** |

Flagsmith's 32% counts every agent, including the 5 that gave up on classic; Mr. Smith's 37% counts the agents that finished. After the run, Mr. Smith shipped the agent-ready checkout to agents only with a segment override.

Raw data: [summary](results/agent-ready-120-summary.txt) · [every agent, full detail](results/agent-ready-120-run.json) · [Flagsmith's results](results/agent-ready-120-flagsmith-results.json)

### Earlier Flagsmith experiments: 200 agents
Before that, we ran 200 agents on this shop in two Flagsmith experiments. In the second, Flagsmith was 99.99% sure that visible size buttons cut tokens by 45%. All their data is in [results/](results/), written up in [RESULTS.md](results/RESULTS.md).

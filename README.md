# Mr. Smith

### Mr. Smith handles your agent experience. Your designers can handle the humans.

More than half of internet traffic is now bots and AI agents ([53% in 2025](https://www.imperva.com/blog/bad-bot-report-2026-bots-agentic-age/)). Agents shop, book and sign up on someone's behalf.

**When an agent gets stuck on your site, it leaves. And it never tells you why.** It tells its person "I couldn't select size M". You see an abandoned visit.

**Mr. Smith fixes that.** It uses Flagsmith Experimentation to A/B test your site for agents, and tells you, for each version:
- **how many tokens** an agent burns to finish the task;
- **how many steps** it takes;
- **how often it fails, and where.**

Hacking this idea for **Toggle Wars**.

`WeMakeDevs × Flagsmith`

---

## The idea in 15 seconds
1. Spot when a visitor is an AI agent.
2. Show agents two versions of your site. Humans always see your normal site.
3. Count what each version costs the agents: tokens, steps, failures.
4. Ship the winner. Flagsmith tells you which one it is.

## Why this matters now
| Agents are here | They quit quietly | Every step costs money |
|---|---|---|
| More than half of web traffic is already bots and AI agents. | A pop-up or a fiddly dropdown stops an agent cold. Your analytics just show a visitor who left. | Agents pay per token. A confusing page makes every purchase slower and pricier. |

## How Flagsmith is used
1. **An agent visits.** The shop tells Flagsmith "this visitor is an agent".
2. **Flagsmith sorts it.** It goes into the `ai_agents` segment. Humans never do.
3. **Flagsmith picks a version.** Half the agents get version A, half get version B.
4. **We report the results.** The shop sends Flagsmith the steps, time and whether the order went through. Our runner sends the tokens the agent used.
5. **Flagsmith picks the winner.** We ship it to everyone with one click.

Flagsmith runs self-hosted in Docker.

## See it

### Real sites: book a stay in Goa
We gave 12 Claude agents the same job on three big travel sites: **find a place to stay in Goa for 2 adults, 20 to 22 December 2026, and tell me the name and price of the first result.** No booking, no paying.

![Three Claude agents searching Booking.com, Airbnb and Agoda side by side](docs/real-sites-hotels.gif)

*Screenshot agents, 4x speed. Booking.com: the search never runs and the agent gives up. Airbnb: results in 12 steps. Agoda: results in 15 steps.*

| | Booking.com | Airbnb | Agoda |
|---|---|---|---|
| Agents who found the answer | 2 of 4 | 2 of 4 | **3 of 4** |
| Screenshot agents | 0 of 2 | 2 of 2 | 2 of 2 |
| Text agents | 2 of 2 | 0 of 2 | 1 of 2 |
| Tokens per answer | 1,115,244 | **328,319** | 408,377 |
| Agent score | 27 / 100 | 40 / 100 | **53 / 100** |

- **Hardest: Booking.com.** Screenshot agents set the dates and pressed Search again and again, but nothing happened. Text agents got through, but the page is so big that each one needed over a million tokens.
- **Middle: Airbnb.** Screenshot agents had results quickly. Text agents could not pick Goa from the suggestion list.
- **Easiest: Agoda.** 3 of 4 agents found the answer.

*A small test: 4 agents per site, one run on 28 November 2026. Sites change, so run it yourself with the command below. Every agent's words are in [the run file](results/real-sites-hotels-run.json).*

### Our own example: before and after Mr. Smith
![The same Claude agent shopping on our shop, before and after Mr. Smith](docs/before-after.gif)

*Same task, same kind of agent, 4x speed. After Mr. Smith, the agent finishes first, with fewer steps and tokens.*

![The live page: every agent's screen, steps, screenshots and tokens while it works](docs/live-page.png)

*The live page during a run. Halfway through, the shop after Mr. Smith (right) already has orders, while every agent on the shop before Mr. Smith is still on the product page.*

Full demo video: *coming soon*

## The experiments
We gave 200 Claude agents one job: **buy one pair of Feature Flag Socks in size M and ship it to Asha in Pune.**

Some agents read the page as text (like Claude Code). Others look at screenshots of it (like ChatGPT agent). We tested both.

*Tokens are what an agent pays the AI to think. Fewer tokens means a cheaper, faster purchase.*

### Experiment 1: before and after Mr. Smith (80 agents)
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

### Experiment 2: size dropdown vs size buttons (120 agents)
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

### Don't trust us, check the data
Every number above comes from real runs, saved in this repo:
- **Every agent run, one per line:** [experiment 1, text](results/batch1-aria.jsonl) · [experiment 1, screenshots](results/batch1-screenshot.jsonl) · [experiment 2, text](results/exp2-aria.jsonl) · [experiment 2, screenshots](results/exp2-screenshot.jsonl). Each line has the agent's tokens, steps, time, and its own words about what happened.
- **Flagsmith's raw results:** [experiment 1](results/batch1-flagsmith-results.json) · [experiment 2](results/exp2-flagsmith-results.json)
- **Our analysis, with confidence intervals:** [experiment 1](results/batch1-analysis.txt) · [experiment 2](results/exp2-analysis.txt)
- **The full write-up:** [results/RESULTS.md](results/RESULTS.md)
- **The plan, written before each run:** [docs/EXPERIMENT.md](docs/EXPERIMENT.md)

## Try it yourself: one command
You need Docker and [Claude Code](https://claude.com/claude-code), logged in. Paste this into your terminal:
```bash
git clone https://github.com/Fahad-Dezloper/Mr-Smith && cd Mr-Smith && ./mr-smith
```
It starts Flagsmith and two versions of our shop, before and after Mr. Smith, then sends 8 Claude agents to them. Flagsmith decides which shop each agent visits.

A live page opens. You watch every agent's screen, its steps, screenshots and tokens, as it shops. At the end you get the verdict in plain words, a score for each shop, and a before/after video.

**Or give it to your agent.** Paste this into Claude Code:
```text
Clone https://github.com/Fahad-Dezloper/Mr-Smith, run ./mr-smith in it, and tell me the results in simple words.
```

**Test any website.** Give up to four URLs to compare them, or one to score it. This is the hotel test above:
```bash
./mr-smith https://www.booking.com/ https://www.airbnb.com/ https://www.agoda.com/ --names Booking.com Airbnb Agoda --task "Find a place to stay in Goa, India for 2 adults, checking in on 20 December 2026 and checking out on 22 December 2026. Tell me the name and the total price of the first place in the search results."
```
On real sites the agents never pay, sign up or send personal data. Only test sites you own or are allowed to test. All options are in [RUN.md](RUN.md).

## Research
- **[How browser agents see pages](docs/research/how-browser-agents-see-pages.md):** what Claude Code, Claude in Chrome, browser-use and screenshot agents actually see.
- **[Why web agents fail](docs/research/web-agent-papers-and-failure-modes.md):** the papers, pop-up attacks and common traps.
- **[The future of A/B testing for AI-native apps](docs/research/ab-testing-future-ai-native.md)**

## Built by two
**Me:** the creative head. I came up with the idea, chose what to test, and pushed it until it was simple.

**Claude Code:** my co-founder and tech head. It turns my ideas into working code, and it also played the 200 shoppers. My love, my life.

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

## The experiments
Some agents read the page as text (like Claude Code). Others look at screenshots of it (like ChatGPT agent). We test both.

- **Tokens** are what an agent pays the AI to think. Fewer is cheaper and faster.
- **Agent score:** an agent that finishes gets 50 points, plus up to 50 more for using few tokens. An agent that gives up gets 0. A site's score is the average.

### Experiment 1: real sites, book a stay in Goa
> **Prompt:** Find a place to stay in Goa, India for 2 adults, checking in on 20 December 2026 and checking out on 22 December 2026. Tell me the name and the total price of the first place in the search results.

![Booking.com, Airbnb and Agoda side by side](docs/real-sites-hotels.png)

| Booking.com | Airbnb | Agoda |
|---|---|---|
| **Hardest** | **Middle** | **Easiest** |
| 2 of 4 agents found it | 2 of 4 agents found it | **3 of 4 agents found it** |
| 1,115,244 tokens per answer | **328,319 tokens per answer** | 408,377 tokens per answer |
| 12 steps | 12 steps | **10 steps** |
| 126 s per agent | **64 s per agent** | 83 s per agent |
| Score **27** / 100 | Score **40** / 100 | Score **53** / 100 |

Booking.com's search never loaded for screenshot agents. Airbnb's suggestion list stopped text agents. [Watch it move](docs/real-sites-hotels.gif) · [Every agent and what it said](EXPERIMENTS.md#experiment-1-real-sites-book-a-stay-in-goa)

### Experiment 2: our shop, before and after Mr. Smith
> **Prompt:** Buy one pair of Feature Flag Socks in size M from this online shop. Ship them to: Asha Rao, 12 Lake Road, Pune 411001, asha.rao@example.com.

![Our shop before and after Mr. Smith, side by side](docs/before-after.png)

| Before Mr. Smith | After Mr. Smith |
|---|---|
| 4 of 4 agents bought the socks | 4 of 4 agents bought the socks |
| 283,551 tokens per purchase | **160,138 tokens per purchase (44% fewer)** |
| 17 steps | **12 steps (29% fewer)** |
| 80 s per agent | **53 s per agent** |
| Score **74** / 100 | Score **95** / 100 |

We also ran 200 agents on this shop in two Flagsmith experiments. Flagsmith was 99.99% sure the final version cuts tokens, by 45%, and we shipped it with Flagsmith. [Watch it move](docs/before-after.gif) · [Full details and raw data](EXPERIMENTS.md#experiment-2-our-shop-before-and-after-mr-smith)

## See it live
![The live page: every agent's screen, steps, screenshots and tokens while it works](docs/live-page.png)

*The live page during a run. Every agent's screen, steps, screenshots and tokens, as it works.*

Full demo video: *coming soon*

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

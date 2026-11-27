# Mr. Smith

### Mr. Smith handles your agent experience. Your designers can handle the humans.

More than half of internet traffic is now bots and AI agents ([53% in 2025](https://www.imperva.com/blog/bad-bot-report-2026-bots-agentic-age/)). Agents shop, book and sign up on someone's behalf.

**When an agent gets stuck on your site, it leaves. And it never tells you why.** It tells its person "I couldn't select size M". You see an abandoned visit.

**Mr. Smith fixes that.** It uses Flagsmith Experimentation to A/B test your site for agents, and tells you, for each version:
- **how many tokens** an agent burns to finish the task;
- **how many steps** it takes;
- **how often it fails, and where.**

Fewer tokens and fewer steps mean agents get through your site faster, cheaper, and more often.

Hacking this idea for **Toggle Wars**.

`WeMakeDevs × Flagsmith`

---

## The idea in 15 seconds
1. Spot when a visitor is an AI agent.
2. Show agents two versions of your site.
3. Count what each version costs them: tokens, steps, failures.
4. Ship the winner. Flagsmith tells you which one it is.

## Why this matters now
| 🤖 Agents are here | 🚪 They quit quietly | 💸 Every step costs money |
|---|---|---|
| More than half of web traffic is already bots and AI agents. | A pop-up or a fiddly dropdown stops an agent cold. Your analytics just show a visitor who left. | Agents pay per token. A confusing page makes every purchase slower and pricier. |

## How Flagsmith is used
```
agent visits the shop → Flagsmith sees "actor = agent" → puts it in the ai_agents segment
       → experiment gives it version A or B → shop reports steps, time, success
       → our runner reports the agent's tokens → Flagsmith says which version wins → we ship it with the same flag
```

- **Segment:** `ai_agents`, so only agents are tested and humans are never enrolled.
- **Flags:** `agent_experience` and `size_picker`, with one version each.
- **Experiments:** two of them, each with four metrics: tokens, steps, time and success.
- **Shipping the winner:** done by completing the experiment, which serves the winning version to everyone.
- **Hosting:** self-hosted Flagsmith in Docker.

## See it
🎥 Demo video: *coming soon*

## The experiments: 200 real Claude agents, real runs
We gave real Claude agents one job: **"Buy one pair of Feature Flag Socks in size M and ship it to Asha in Pune."** Nobody told them anything about the site.

They looked at the page in one of two ways, the same two ways real agents do:
- 🌳 **Reading the page structure,** like Claude Code with Playwright MCP.
- 📸 **Looking at screenshots and clicking pixels,** like ChatGPT agent and other computer-use agents.

### Experiment 1: messy site vs agent-friendly site (80 agents)
The messy site has a cookie pop-up you can't click past, a fake dropdown, and icon-only buttons. The agent-friendly site has real buttons, labelled fields and no pop-ups.

| | Messy | Agent-friendly |
|---|---|---|
| 🌳 Structure readers finished | 13 of 16 | **24 of 24** |
| 🌳 Tokens per purchase | 148,509 | **72,833 (−51%)** |
| 📸 Screenshot agents finished | 22 of 22 | 16 of 18 😬 |
| 📸 Tokens per purchase | 356,429 | 385,904 (+8%) |

**What we learned:** the agent-friendly site halved the cost for structure readers. It *hurt* screenshot agents, though: its size dropdown never shows its options in a screenshot, so two of them gave up.

➡️ We shipped the agent-friendly site with Flagsmith anyway, then tested a fix for what broke.

### Experiment 2: size dropdown vs size buttons (120 agents)
We kept the agent-friendly site and only swapped the size dropdown for visible **S · M · L · XL** buttons.

**Flagsmith's own verdict:**

| | Dropdown | Buttons | Change | Flagsmith's chance it's better |
|---|---|---|---|---|
| **Tokens per agent** | 243,388 | **132,852** | **−45%** | **99.99%** |
| Time per purchase | 51.9 s | **42.8 s** | −17% | 99.8% |

| By agent type | Dropdown | Buttons |
|---|---|---|
| 📸 Screenshot agents, tokens per purchase | 406,015 | **211,799 (−48%)** |
| 📸 Screenshot agents finished | 30 of 31 | **29 of 29** |
| 🌳 Structure readers, tokens per purchase | 73,273 | 73,329 (no change) |
| 🌳 Structure readers finished | 26 of 26 | 34 of 34 |

✅ **Buttons won, and we shipped them with Flagsmith.**

### The whole journey
| Tokens per purchase | Messy site | Agent-friendly | + size buttons (live now) |
|---|---|---|---|
| 🌳 Structure readers | 148,509 | 72,833 | **73,329** |
| 📸 Screenshot agents | 356,429 | 385,904 | **211,799** |

### Don't trust us, check the data
Every number above comes from real runs, saved in this repo:
- **Every agent run, one per line:** [experiment 1, structure](results/batch1-aria.jsonl) · [experiment 1, screenshots](results/batch1-screenshot.jsonl) · [experiment 2, structure](results/exp2-aria.jsonl) · [experiment 2, screenshots](results/exp2-screenshot.jsonl). Each line has the agent's tokens, steps, time, and its own words about what happened.
- **Flagsmith's raw results:** [experiment 1](results/batch1-flagsmith-results.json) · [experiment 2](results/exp2-flagsmith-results.json)
- **Our analysis, with confidence intervals:** [experiment 1](results/batch1-analysis.txt) · [experiment 2](results/exp2-analysis.txt)
- **The full write-up:** [results/RESULTS.md](results/RESULTS.md)
- **The plan, committed before each run:** [docs/EXPERIMENT.md](docs/EXPERIMENT.md)

## Want to run it yourself?
Open Claude Code in this repo and say: **"Follow RUN.md and run Mr. Smith."** Or follow [RUN.md](RUN.md) by hand.

## Research
We read up before building:
- **[How browser agents see pages](docs/research/how-browser-agents-see-pages.md):** what Playwright MCP, Claude in Chrome, browser-use and computer-use agents actually "see".
- **[Why web agents fail](docs/research/web-agent-papers-and-failure-modes.md):** the papers, pop-up attacks and common traps.
- **[The future of A/B testing for AI-native apps](docs/research/ab-testing-future-ai-native.md)**

## Built by two
**Me:** the creative head. I came up with the idea, chose what to test, and pushed it until it was simple.

**Claude Code:** my co-founder and tech head. It turns my ideas into working code, and it also played the 200 shoppers. My love, my life. 🤖❤️

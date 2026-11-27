# Mr. Smith

### Mr. Smith handles your agent experience. Your designers can handle the humans.

More than half of internet traffic is now bots and AI agents ([53% in 2025](https://www.imperva.com/blog/bad-bot-report-2026-bots-agentic-age/)). Agents shop, book and sign up on someone's behalf.

**When an agent gets stuck on your site, it leaves. And it never tells you why.** It tells its person "I couldn't select size M". You see an abandoned visit.

**Mr. Smith fixes that.** It uses Flagsmith Experimentation to A/B test your site for agents, and tells you, for each version:
- **how many tokens** an agent burns to finish the task;
- **how many steps** it takes;
- **how often it fails, and where.**

Fewer tokens and fewer steps mean agents get through your site faster, cheaper, and more often.

Built for **Toggle Wars**, the WeMakeDevs × Flagsmith Experimentation Hackathon (Track 01: Test Something Real; it also runs on self-hosted Flagsmith for Track 03).

---

## The idea in 30 seconds
1. **Detect agents passively.** Nothing on the page says "AI, do X". We read only what the browser already exposes: automation flags, declared agent user-agents, and Claude in Chrome's page markers. That becomes a Flagsmith trait, `actor=agent`.
2. **Segment.** Flagsmith segment `ai_agents` (`actor = agent`). Humans are never enrolled.
3. **Experiment.** Multivariate flag `agent_experience`: `classic` against `agent_ready`, split 50/50 inside the agent segment.
4. **Measure the agent's cost:**
   - **LLM tokens per run** (primary)
   - steps to purchase, and steps beyond the shortest path
   - task completion
   - time
5. **Real agent traffic.** Real Claude agents shop the site through two perception harnesses copied from production agents, so the traffic isn't simulated clicks.

Flagsmith's Bayesian engine then tells you whether the agent-ready version wins, and you ship it with the same flag.

## Why this matters now
- **Automated traffic is now over half of web traffic,** and agent traffic is growing fast. No experimentation platform has a built-in "agent cohort".
- **Agents fail on common UI patterns:**
  - timed pop-ups (clicked 86% of the time in one study, cutting task success by 47%)
  - custom dropdowns
  - icon-only buttons
  - unlabelled fields

  See [docs/research/web-agent-papers-and-failure-modes.md](docs/research/web-agent-papers-and-failure-modes.md).
- **No published study A/B tests the same site at two levels of agent-readiness.** This project is a small, controlled, reproducible measurement of exactly that.

## How Flagsmith is used
| Flagsmith feature | Where |
|---|---|
| Self-hosted Flagsmith (Docker) with Experimentation and the "Flagsmith database" warehouse | `setup/docker-compose.yml` |
| Identities and traits (`actor`, `agent_signal`) | `shop/app.js` → `flagsmith.init({ identity, traits })` |
| Segment `ai_agents` | `setup/index.html` |
| Multivariate flag `agent_experience` with variant key `agent_ready` | `setup/index.html` |
| Experiment with hypothesis, 4 metrics, audience = segment, 50/50 split | `setup/index.html` |
| Completing an experiment with rollout decision *variant* (ship the winner), then a follow-up experiment on a second flag `size_picker` | `setup/index.html` (experiment 2) |
| `getExperimentFlag` (exposure), `trackEvent` (metrics) | `shop/app.js` |
| Raw Events API (`/v1/events`) for runtime-reported `agent_tokens` | `runner/run_claude_code_agents.py` |
| Results API (Bayesian lift and chance to win) | read after the run |

## Architecture
```
                 ┌──────────────── Flagsmith (self-hosted) ─────────────────┐
                 │ trait actor → segment ai_agents → experiment             │
                 │ flag agent_experience: classic | agent_ready             │
                 │ metrics: agent_tokens · agent_steps · task_completed · time │
                 └──────▲──────────────────────────────▲────────────────────┘
       identify + traits│ exposure, steps, completion  │ agent_tokens (exact, from the agent runtime)
                        │                              │
   ┌────────────────────┴──────────┐        ┌──────────┴─────────────────────────┐
   │ shop/ (Toggle Supply Co.)     │◀──────▶│ runner/                            │
   │ agent-detect.js → actor trait │ browser│ claude -p (headless Claude Code)    │
   │ classic | agent_ready UI      │  tab   │  └─ browse.py (only allowed tool)   │
   │ passive step + time counter   │        │ harness: aria tree | screenshot     │
   └───────────────────────────────┘        └─────────────────────────────────────┘
```

## Run it yourself
Requirements: Docker, Python 3.11+, and the [Claude Code](https://claude.com/claude-code) CLI logged in. No API key is needed, because the agents run as headless Claude Code sessions on your login.

```bash
# 1. Flagsmith (self-hosted, Experimentation enabled)
docker compose -f setup/docker-compose.yml -p mr-smith up -d          # API on :8000

# 2. Serve the shop and the setup page
python3 -m http.server 5179                                            # from the repo root

# 3. Python deps for the runner
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt && .venv/bin/python -m playwright install chromium
```

1. Create `setup/credentials.local.json` with `{"email":"admin@example.test","password":"<choose one>"}`. It's gitignored.
2. Open `http://localhost:5179/setup/index.html` and click **Run setup**. It creates the project, segment, flag, metrics and the running experiment, then prints the environment key.
3. Put that key in `runner/config.local.json` as `{"envKey":"<key>"}`. It's gitignored.
4. Try the shop as a human at `http://localhost:5179/shop/index.html?debug`, or preview the agent bucket with `&actor=agent`.
5. Send agents:

```bash
.venv/bin/python runner/baseline.py                                   # shortest path per variant
.venv/bin/python runner/run_claude_code_agents.py --harness aria       --runs 40 --model haiku
.venv/bin/python runner/run_claude_code_agents.py --harness screenshot --runs 40 --model haiku
.venv/bin/python runner/analyze.py runner/results/*.jsonl
```

Then open the experiment in Flagsmith and refresh the results.

**Experiment 2:**
1. Click **Run experiment 2 setup** on the same page. It ships `agent_ready` and starts the `size_picker` experiment.
2. Run both harnesses again. To run them at the same time, give each its own `--port`:

```bash
.venv/bin/python runner/run_claude_code_agents.py --harness aria       --runs 60 --model haiku
.venv/bin/python runner/run_claude_code_agents.py --harness screenshot --runs 60 --model haiku --port 47112
```

## The agents: modelled on how real agents see pages
We first researched how production agents perceive pages, reading open-source code where available. The full write-up is [docs/research/how-browser-agents-see-pages.md](docs/research/how-browser-agents-see-pages.md).

| Harness | What the agent sees | Stands in for |
|---|---|---|
| `aria` | Playwright's AI accessibility snapshot with `[ref=eN]`; acts via `aria-ref` | Claude Code with Playwright MCP, accessibility-tree agents |
| `screenshot` | a 1280×800 PNG; clicks pixels, types, presses keys | computer-use agents (Operator, ChatGPT agent, Gemini) |

Each agent is a `claude -p` session whose **only** permitted tool is `runner/browse.py`, which controls its own tab. The prompt contains just the task, with no hints about pop-ups or the site.

## Results: two experiments, 200 real Claude agents
**Experiment 1: classic vs agent_ready (80 runs).**
- **Accessibility-tree agents** (like Playwright MCP) spent **51% fewer tokens** on agent_ready and stopped failing on the `div` cookie modal.
- **Screenshot agents** (like computer use) did slightly *worse*: a native `<select>` never shows its options in a screenshot.
- Lesson: "agent-ready" depends on how the agent sees the page, so test it.

**We shipped agent_ready with the same flag, then ran experiment 2 on what broke.**

**Experiment 2: dropdown vs visible size buttons (120 runs).** Flagsmith's own Bayesian verdict:

| Metric | Lift with buttons | Chance to win |
|---|---|---|
| **Agent LLM tokens** | **−45%** (CI −58% to −33%) | **>99.99%** |
| Time to purchase | −17% | 99.8% |
| Task completed | +2% | 71% |

- **Screenshot agents:** buttons halved their cost (406k → 212k tokens per purchase).
- **Accessibility-tree agents:** buttons cost them nothing (73k → 73k).
- **Shipped:** `buttons` went out through the same flag.

| Tokens per purchase | classic | agent_ready | + size buttons (shipped) |
|---|---|---|---|
| Accessibility-tree agent | 148,509 | 72,833 | 73,329 |
| Screenshot agent | 356,429 | 385,904 | **211,799** |

Full write-up: [results/RESULTS.md](results/RESULTS.md).

## Honest limits
- **Detection misses many real agents.** Passive detection catches automation and agents that declare themselves. It misses agents running in a person's own browser (Atlas, Comet, Edge Copilot) and stealth cloud browsers. The agent-ready changes are ordinary accessibility improvements, so you can also roll them out to everyone with the same flag.
- **Scope:** one shop, one task, one model (Haiku), two harnesses, 20 to 34 runs per arm per harness. Completion can't be powered at this N, so it's reported with intervals.
- **Variants change several things at once,** so the result is about the bundle of fixes.
- **Classic needs 3 more clicks** on its shortest path, so we report **excess steps** beyond each variant's shortest path.

Full design: [docs/EXPERIMENT.md](docs/EXPERIMENT.md).

## Flagsmith bugs found while building
1. Creating a multivariate feature with nested `multivariate_options` silently drops each option's `key`. Without a key, experiment exposures for that variation are not counted.
2. `PATCH .../mv-options/{id}/` with a partial body returns **500**, from a `KeyError` in `MultivariateFeatureOptionSerializer.validate`. The workaround is a `PUT` with the full object (see `setup/index.html`).

## Research
- [How browser agents see pages](docs/research/how-browser-agents-see-pages.md): Playwright MCP, Claude in Chrome, browser-use, computer-use agents; detection.
- [Web-agent papers and failure modes](docs/research/web-agent-papers-and-failure-modes.md): WebArena, Mind2Web, pop-up attacks, accessibility, methodology.
- [The future of A/B testing for AI-native apps](docs/research/ab-testing-future-ai-native.md)

## Built with AI
Built with Claude Code as a pair programmer, which the hackathon rules ask us to disclose. The test agents are also Claude (headless Claude Code). All code was reviewed and is understood by the author.

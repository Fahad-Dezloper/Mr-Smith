# Run Mr. Smith yourself

You need Docker and [Claude Code](https://claude.com/claude-code), logged in. Python 3.11+ too.

## The one command
```bash
./mr-smith
```
It sets up Python, starts Flagsmith in Docker, and sends 8 Claude agents to our shop. They all open the same URL. The shop asks Flagsmith which checkout to show: humans get the classic one, and Flagsmith's experiment splits agents between before and after Mr. Smith.

A live page opens at http://localhost:47300. You watch every agent's screen, steps, screenshots and tokens as it works. At the end you get:
- the verdict in plain words, in the terminal and on the page;
- an agent score out of 100 for each site;
- what the agents told each site to fix, in their own words;
- a side-by-side before/after video.

Everything is saved in `runner/results/mr-smith-<id>/`, including `report.html`.

## Test any website
```bash
./mr-smith https://your-site.com https://your-new-site.com --task "Find the pricing page and pick the cheapest plan"
./mr-smith https://your-site.com --task "Book a demo"
```
- **Two to four URLs** compare them with a Flagsmith experiment. **One URL** scores a single site.
- On real sites the agents never pay, sign up or send personal data. They stop at that step and report how far they got.
- Only test sites you own or are allowed to test.

| Option | What it does |
|---|---|
| `--task "..."` | What the agents should do |
| `--agents 2` | Agents per site, for each way of seeing |
| `--sees text`, `screenshot` or `both` | Agents that read the page as text, look at screenshots, or both (default) |
| `--names "Old" "New"` | Names for the two sites |
| `--model haiku` | Which Claude model the agents use |
| `--ship` | At the end, ship the winner to agents only: a Flagsmith segment override for `ai_agents`. Humans keep the default |
| `--no-feedback-ask` | Give agents only the task, with no request for feedback. Used to test whether agents answer a site on their own |
| `--ask-visitors` | The demo shop shows its own feedback boxes for agents (`?ask=1`) |
| `--no-flagsmith` | Split agents evenly without Flagsmith |

**The agent score:** an agent that finishes gets 50 points, plus up to 50 more for using few tokens (under 75,000 for a text agent, 200,000 for a screenshot agent). An agent that gives up gets 0. The site's score is the average.

**Usage:** the agents run on your Claude Code plan. The default 8 agents use about 1.5 million tokens on Haiku.

---

## The original experiments, step by step
This is how we ran the 200-agent experiments in the README, with the lower-level runner.

### 1. Start everything
```bash
docker compose -f setup/docker-compose.yml -p mr-smith up -d        # Flagsmith on :8000
python3 -m http.server 5179                                          # the shop + setup page (keep it running)
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt && .venv/bin/python -m playwright install chromium
```

### 2. Set up Flagsmith (one click)
1. Create `setup/credentials.local.json` with `{"email":"admin@example.test","password":"<choose one>"}`. It's gitignored.
2. Open http://localhost:5179/setup/index.html and click **Run setup**. It creates the segment, flag, metrics and experiment 1, then prints an environment key.
3. Save that key in `runner/config.local.json` as `{"envKey":"<key>"}`. It's gitignored.
4. Optional: see the shop as a human at http://localhost:5179/shop/index.html?debug, or as an agent with `&actor=agent`.

### 3. Experiment 1: before vs after
```bash
.venv/bin/python runner/run_claude_code_agents.py --harness aria       --runs 40 --model haiku
.venv/bin/python runner/run_claude_code_agents.py --harness screenshot --runs 40 --model haiku --port 47112
```

### 4. Experiment 2: size dropdown vs size buttons
Click **Run experiment 2 setup** on the setup page. It ships experiment 1's winner and starts experiment 2. Then run:
```bash
.venv/bin/python runner/run_claude_code_agents.py --harness aria       --runs 60 --model haiku
.venv/bin/python runner/run_claude_code_agents.py --harness screenshot --runs 60 --model haiku --port 47112
```

### 5. Read the results
```bash
.venv/bin/python runner/baseline.py                  # shortest possible path for each version
.venv/bin/python runner/analyze.py runner/results/*.jsonl
```
Then open the experiment in Flagsmith (http://localhost:8000) and refresh its results.

**Notes:**
- **What the agents are:** each one is a headless `claude -p` session, and its only allowed tool is `runner/browse.py`, which drives its own browser tab.
- **Two ways of seeing:** `--harness aria` reads the page structure; `--harness screenshot` sees screenshots and clicks pixels.
- **Usage:** each run uses your Claude Code plan, at about 75k tokens per structure run and 200–400k per screenshot run.

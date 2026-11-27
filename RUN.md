# Run Mr. Smith yourself

**Easiest:** open [Claude Code](https://claude.com/claude-code) in this folder and say *"Follow RUN.md and run Mr. Smith."*

You need Docker, Python 3.11+, and the Claude Code CLI, logged in.

## 1. Start everything
```bash
docker compose -f setup/docker-compose.yml -p mr-smith up -d        # Flagsmith on :8000
python3 -m http.server 5179                                          # the shop + setup page (keep it running)
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt && .venv/bin/python -m playwright install chromium
```

## 2. Set up Flagsmith (one click)
1. Create `setup/credentials.local.json` with `{"email":"admin@example.test","password":"<choose one>"}`. It's gitignored.
2. Open http://localhost:5179/setup/index.html and click **Run setup**. It creates the segment, flag, metrics and experiment 1, then prints an environment key.
3. Save that key in `runner/config.local.json` as `{"envKey":"<key>"}`. It's gitignored.
4. Optional: see the shop as a human at http://localhost:5179/shop/index.html?debug, or as an agent with `&actor=agent`.

## 3. Experiment 1: messy vs agent-friendly
```bash
.venv/bin/python runner/run_claude_code_agents.py --harness aria       --runs 40 --model haiku
.venv/bin/python runner/run_claude_code_agents.py --harness screenshot --runs 40 --model haiku --port 47112
```

## 4. Experiment 2: size dropdown vs size buttons
Click **Run experiment 2 setup** on the setup page. It ships experiment 1's winner and starts experiment 2. Then run:
```bash
.venv/bin/python runner/run_claude_code_agents.py --harness aria       --runs 60 --model haiku
.venv/bin/python runner/run_claude_code_agents.py --harness screenshot --runs 60 --model haiku --port 47112
```

## 5. Read the results
```bash
.venv/bin/python runner/baseline.py                  # shortest possible path for each version
.venv/bin/python runner/analyze.py runner/results/*.jsonl
```
Then open the experiment in Flagsmith (http://localhost:8000) and refresh its results.

**Notes:**
- **What the agents are:** each one is a headless `claude -p` session, and its only allowed tool is `runner/browse.py`, which drives its own browser tab.
- **Two ways of seeing:** `--harness aria` reads the page structure; `--harness screenshot` sees screenshots and clicks pixels.
- **Usage:** each run uses your Claude Code plan, at about 75k tokens per structure run and 200–400k per screenshot run.

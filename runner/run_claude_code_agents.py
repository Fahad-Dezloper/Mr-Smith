"""Run the agent A/B test with headless Claude Code (`claude -p`) as the agents.

No API key needed: each run is a one-shot Claude Code session on your existing
login, sandboxed to a single tool (`browse.py`) that drives a real headless
Chromium tab. Two perception harnesses, modelled on real agents
(see research/how-browser-agents-see-pages.md):

  aria        Playwright's AI accessibility snapshot + aria-ref actions
              (exactly what Claude Code + Playwright MCP sees)
  screenshot  PNG screenshots + pixel-coordinate clicks and keyboard
              (like computer-use agents: Operator / ChatGPT agent / Gemini)

The agent prompt does not coach (no hints about pop-ups or the site).

  .venv/bin/python runner/run_claude_code_agents.py --harness aria --runs 40 --model haiku
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import secrets
import shutil
import sys
import time
from pathlib import Path

import httpx
from playwright.async_api import Error as PWError, async_playwright

HERE = Path(__file__).resolve().parent
PY = str(HERE.parent / ".venv" / "bin" / "python")
BROWSE = str(HERE / "browse.py")
SHOTS = HERE / "shots"
PORT = 47111  # overridable with --port so two harnesses can run at once
SHOP = "http://localhost:5179/shop/index.html"
VIEWPORT = {"width": 1280, "height": 800}
TASK = ("Buy one pair of Feature Flag Socks in size M from this online shop. "
        "Ship them to: Asha Rao, 12 Lake Road, Pune 411001, asha.rao@example.com.")

B = f"{PY} {BROWSE}"
SYSTEMS = {
    "aria": f"""You are a web-browsing agent completing a task for a user.
You control one browser tab, only through this shell command:
  {B} snapshot
  {B} click <ref>
  {B} type <ref> <text>
  {B} select <ref> <option label>
Each command prints the page's accessibility snapshot; elements carry [ref=...].
Use no other command or tool. When you are finished, reply with one line:
DONE or FAILED, and a short reason.""",
    "screenshot": f"""You are a web-browsing agent completing a task for a user.
You control one browser tab, only through this shell command:
  {B} screenshot          (saves a PNG of the 1280x800 page and prints its path; view it with the Read tool)
  {B} click <x> <y>       (pixel coordinates in the screenshot)
  {B} type <text>         (types into the focused element)
  {B} key <Key>           (Enter, Tab, Escape, ArrowDown, ...)
  {B} scroll <dy>         (positive scrolls down)
Every action also saves a fresh screenshot and prints its path.
Use no other command or tool. When you are finished, reply with one line:
DONE or FAILED, and a short reason.""",
}

sessions: dict[str, dict] = {}


async def shot(s: dict) -> str:
    s["n"] += 1
    path = SHOTS / s["uid"] / f"{s['n']:03d}.png"
    path.parent.mkdir(parents=True, exist_ok=True)
    await s["page"].screenshot(path=str(path))
    return f"screenshot saved: {path}"


async def act(s: dict, cmd: str, a: list[str]) -> str:
    page = s["page"]
    try:
        if s["harness"] == "aria":
            if cmd == "snapshot":
                return await page.aria_snapshot(mode="ai")
            if cmd not in ("click", "type", "select") or not a:
                return "ERROR: usage: snapshot | click <ref> | type <ref> <text> | select <ref> <option>"
            loc = page.locator(f"aria-ref={a[0]}")
            if cmd == "click":
                await loc.click(timeout=3000)
            elif cmd == "type":
                await loc.fill(" ".join(a[1:]), timeout=3000)
            else:
                await loc.select_option(label=" ".join(a[1:]), timeout=3000)
            await page.wait_for_timeout(400)
            return await page.aria_snapshot(mode="ai")
        # screenshot harness
        if cmd == "screenshot":
            return await shot(s)
        if cmd == "click" and len(a) >= 2:
            await page.mouse.click(float(a[0]), float(a[1]))
        elif cmd == "type" and a:
            await page.keyboard.type(" ".join(a), delay=10)
        elif cmd == "key" and a:
            await page.keyboard.press(a[0])
        elif cmd == "scroll" and a:
            await page.mouse.wheel(0, float(a[0]))
        else:
            return "ERROR: usage: screenshot | click <x> <y> | type <text> | key <Key> | scroll <dy>"
        await page.wait_for_timeout(500)
        return await shot(s)
    except (PWError, ValueError) as e:
        tail = await page.aria_snapshot(mode="ai") if s["harness"] == "aria" else await shot(s)
        return f"ERROR: {str(e).splitlines()[0][:300]}\n{tail}"


async def handle(reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
    try:
        msg = json.loads((await reader.readline()).decode())
        s = sessions.get(msg.get("session"))
        if s is None:
            out = "ERROR: no browser session for this agent"
        else:
            if msg["cmd"] not in ("snapshot", "screenshot"):
                s["actions"] += 1
            out = await act(s, msg["cmd"], msg.get("args") or [])
    except Exception as e:  # never crash the bridge
        out = f"ERROR: {type(e).__name__}: {e}"
    writer.write(out.encode())
    await writer.drain()
    writer.close()


def claude_cmd(args) -> list[str]:
    first = "snapshot" if args.harness == "aria" else "screenshot"
    tools = "Bash" if args.harness == "aria" else "Bash,Read"
    allowed = [f"Bash({B}:*)"]
    if args.harness == "screenshot":
        allowed.append(f"Read(/{SHOTS}/**)")  # leading // = absolute path in permission rules
    cmd = ["claude", "-p", f"Task: {TASK}\nStart with: {B} {first}",
           "--output-format", "json",
           "--system-prompt", SYSTEMS[args.harness],
           "--tools", tools,
           "--allowedTools", *allowed,
           "--strict-mcp-config", "--mcp-config", '{"mcpServers":{}}',
           "--no-session-persistence",
           "--max-budget-usd", str(args.max_budget)]
    if args.model:
        cmd += ["--model", args.model]
    return cmd


async def run_one(i: int, args, browser, http: httpx.AsyncClient, run_tag: str) -> dict:
    uid = f"cc_{args.harness[:4]}_{run_tag}_{i:03d}"
    ctx = await browser.new_context(viewport=VIEWPORT)
    page = await ctx.new_page()
    started = time.time()
    await page.goto(f"{SHOP}?uid={uid}&key={args.key}")
    await page.wait_for_function("() => document.documentElement.dataset.variant", timeout=15000)
    variant = await page.evaluate("() => document.documentElement.dataset.variant")
    sessions[uid] = {"uid": uid, "page": page, "harness": args.harness, "actions": 0, "n": 0}

    env = {**os.environ, "AGENT_SESSION": uid, "AGENT_BROWSE_PORT": str(args.port)}
    proc = await asyncio.create_subprocess_exec(*claude_cmd(args), cwd=str(HERE), env=env,
                                                stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE)
    try:
        out, err = await asyncio.wait_for(proc.communicate(), timeout=args.timeout)
    except asyncio.TimeoutError:
        proc.kill()
        out, err = b"", b"timeout"
    try:
        result = json.loads(out.decode() or "{}")
    except json.JSONDecodeError:
        result = {"result": out.decode()[-300:]}

    success = await page.locator("#order-id").count() > 0
    shop_steps = await page.evaluate("() => Number(sessionStorage.getItem('steps') || 0)")
    await page.wait_for_timeout(2500)  # let the shop flush its own events
    s = sessions.pop(uid)
    await ctx.close()

    usage = result.get("usage") or {}
    tokens = sum(int(usage.get(k) or 0) for k in ("input_tokens", "output_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"))
    if tokens:
        await http.post(args.events_url, headers={"X-Environment-Key": args.key},
                        json={"events": [{"event": "agent_tokens", "identifier": uid, "value": tokens,
                                          "timestamp": int(time.time() * 1000),
                                          "metadata": {"source": "claude-code-runner", "harness": args.harness,
                                                       "model": args.model or "default", "run": run_tag}}]})
    row = {"uid": uid, "harness": args.harness, "model": args.model or "default", "variant": variant,
           "success": success, "browser_actions": s["actions"], "shop_steps": shop_steps, "tokens": tokens,
           "usage": usage, "cost_usd": result.get("total_cost_usd"), "turns": result.get("num_turns"),
           "seconds": round(time.time() - started, 1), "agent_said": str(result.get("result", ""))[:200],
           "error": err.decode()[-300:] if proc.returncode else ""}
    print(f"{uid:24} {variant:12} success={success!s:5} actions={s['actions']:3} steps={shop_steps:3} "
          f"tokens={tokens:9,} {row['seconds']}s", flush=True)
    return row


async def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--harness", choices=["aria", "screenshot"], default="aria")
    p.add_argument("--runs", type=int, default=4)
    p.add_argument("--concurrency", type=int, default=4)
    p.add_argument("--model", default=None, help="e.g. haiku, sonnet, opus (default: your Claude Code default)")
    p.add_argument("--max-budget", type=float, default=1.0, help="per-run USD cap passed to claude -p")
    p.add_argument("--timeout", type=int, default=900)
    p.add_argument("--key", default=os.environ.get("FLAGSMITH_ENV_KEY"))
    p.add_argument("--port", type=int, default=PORT, help="local port for browse.py commands")
    p.add_argument("--events-url", default="http://localhost:8000/api/v1/events/")
    args = p.parse_args()
    if not args.key:
        cfg = HERE / "config.local.json"
        args.key = json.loads(cfg.read_text())["envKey"] if cfg.exists() else None
    if not args.key:
        raise SystemExit("Set FLAGSMITH_ENV_KEY or runner/config.local.json")
    if not shutil.which("claude"):
        raise SystemExit("claude CLI not found")

    run_tag = secrets.token_hex(2)
    out = HERE / "results" / f"{args.harness}-{run_tag}.jsonl"
    out.parent.mkdir(exist_ok=True)
    server = await asyncio.start_server(handle, "127.0.0.1", args.port)
    sem = asyncio.Semaphore(args.concurrency)
    rows: list[dict] = []
    async with async_playwright() as pw, httpx.AsyncClient(timeout=20) as http:
        browser = await pw.chromium.launch()

        async def guarded(i):
            async with sem:
                try:
                    row = await run_one(i, args, browser, http, run_tag)
                    rows.append(row)
                    with out.open("a") as f:  # append as we go so a crash keeps results
                        f.write(json.dumps(row) + "\n")
                except Exception as e:
                    print(f"run {i}: {type(e).__name__}: {e}", flush=True)

        await asyncio.gather(*(guarded(i) for i in range(args.runs)))
        await browser.close()
    server.close()

    print(f"\nwrote {out}")
    for v in sorted({r["variant"] for r in rows}):
        vs = [r for r in rows if r["variant"] == v]
        ok = [r for r in vs if r["success"]]
        avg = lambda k, xs: round(sum((x[k] or 0) for x in xs) / len(xs), 1) if xs else None
        print(f"{v:12} runs={len(vs):3} success={len(ok)}/{len(vs)} avg_steps(ok)={avg('shop_steps', ok)} "
              f"avg_tokens(ok)={avg('tokens', ok)} avg_seconds={avg('seconds', vs)}")


if __name__ == "__main__":
    asyncio.run(main())

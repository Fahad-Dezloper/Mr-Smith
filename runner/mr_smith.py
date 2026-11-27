"""Mr. Smith: send real AI agents to one or two websites and see which one is easier for them.

  ./mr-smith                                   the demo: messy shop vs agent-friendly shop
  ./mr-smith https://a.example https://b.example --task "Find the pricing page and pick a plan"
  ./mr-smith https://a.example --task "..."    score one site

Each agent is a headless Claude Code session (`claude -p`) that can only use
browse.py to drive its own browser tab. Text agents read the page as text
(like Claude Code); screenshot agents look at screenshots and click pixels
(like ChatGPT agent). With two sites, Flagsmith runs the A/B experiment: it
decides which site each agent visits and gives the verdict.
A live page shows every agent's screen while it works.
"""
from __future__ import annotations

import argparse
import asyncio
import functools
import http.server
import json
import os
import re
import secrets
import shutil
import statistics
import subprocess
import sys
import threading
import time
import webbrowser
from pathlib import Path
from urllib.parse import urlparse

from playwright.async_api import Error as PWError, async_playwright
from rich.console import Console
from rich.live import Live
from rich.table import Table

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import run_claude_code_agents as rcc  # noqa: E402  (browser actions + agent instructions)
from flagsmith_exp import Flagsmith  # noqa: E402

console = Console()
TTY = sys.stdout.isatty()
USAGE_KEYS = ("input_tokens", "output_tokens", "cache_read_input_tokens", "cache_creation_input_tokens")
SAFE_RULES = ("Rules: this is a real website. Never pay, never type payment details, never create an account, "
              "and never submit an order or a form that sends personal data. If the next step needs any of that, "
              "stop there and reply DONE with what you reached.")
DEFAULT_TASK = "Find the main product on this site and add it to the cart, or get as close to that as you can."

state: dict = {"agents": [], "sites": [], "flagsmith": None, "verdict": None, "done": False}


# ---------- the demo sites (served from this repo) ----------
def serve_repo(port: int) -> None:
    handler = functools.partial(QuietHandler, directory=str(ROOT))
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", port), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


# ---------- live page ----------
async def dash_handler(reader: asyncio.StreamReader, writer: asyncio.StreamWriter, outdir: Path) -> None:
    try:
        line = (await reader.readline()).decode()
        while (await reader.readline()) not in (b"\r\n", b"\n", b""):
            pass
        path = line.split(" ")[1].split("?")[0] if " " in line else "/"
        if path == "/state":
            body, ctype = json.dumps(state).encode(), "application/json"
        elif path.startswith("/frame/"):
            f = outdir / "live" / (re.sub(r"[^\w]", "", path[7:]) + ".jpg")
            body, ctype = (f.read_bytes() if f.exists() else b""), "image/jpeg"
        elif path.startswith("/video/"):
            f = outdir / re.sub(r"[^\w.\-]", "", path[7:])
            body, ctype = (f.read_bytes() if f.exists() else b""), ("image/gif" if f.suffix == ".gif" else "video/mp4")
        else:
            body, ctype = (HERE / "dashboard.html").read_bytes(), "text/html; charset=utf-8"
        writer.write(f"HTTP/1.1 200 OK\r\nContent-Type: {ctype}\r\nContent-Length: {len(body)}\r\n"
                     "Cache-Control: no-store\r\nConnection: close\r\n\r\n".encode() + body)
        await writer.drain()
    except Exception:
        pass
    finally:
        writer.close()


async def frame(s: dict) -> None:
    try:
        await s["page"].screenshot(path=str(s["live"]), type="jpeg", quality=55)
    except PWError:
        pass


# ---------- the bridge browse.py talks to ----------
async def bridge(reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
    try:
        msg = json.loads((await reader.readline()).decode())
        s = rcc.sessions.get(msg.get("session"))
        if s is None:
            out = "ERROR: no browser session for this agent"
        else:
            a, cmd, args = s["agent"], msg["cmd"], msg.get("args") or []
            if cmd not in ("snapshot", "screenshot"):
                s["actions"] += 1
                a["steps"] = s["actions"]
            a["doing"] = " ".join([cmd, *args])[:70]
            out = await rcc.act(s, cmd, args)
            a["looks"] += 1  # every command hands the agent a fresh view of the page
            await frame(s)
    except Exception as e:  # never crash the bridge
        out = f"ERROR: {type(e).__name__}: {e}"
    writer.write(out.encode())
    await writer.drain()
    writer.close()


def claude_cmd(harness: str, task: str, args) -> list[str]:
    first = "snapshot" if harness == "aria" else "screenshot"
    allowed = [f"Bash({rcc.B}:*)"]
    if harness == "screenshot":
        allowed.append(f"Read(/{rcc.SHOTS}/**)")
    cmd = ["claude", "-p", f"Task: {task}\nStart with: {rcc.B} {first}",
           "--output-format", "stream-json", "--verbose",
           "--system-prompt", rcc.SYSTEMS[harness],
           "--tools", "Bash" if harness == "aria" else "Bash,Read",
           "--allowedTools", *allowed,
           "--strict-mcp-config", "--mcp-config", '{"mcpServers":{}}',
           "--no-session-persistence", "--max-budget-usd", str(args.max_budget)]
    return cmd + (["--model", args.model] if args.model else [])


async def run_agent(a: dict, args, browser, fs: Flagsmith | None, outdir: Path) -> None:
    site = state["sites"][a["site"]]
    harness = "aria" if a["sees"] == "text" else "screenshot"
    ctx = await browser.new_context(viewport=rcc.VIEWPORT, record_video_dir=str(outdir / "raw"), record_video_size=rcc.VIEWPORT)
    page = await ctx.new_page()
    a.update(status="working", started=time.time())
    if fs:
        await asyncio.to_thread(fs.exposure, a["uid"], a["site"])
    try:
        await page.goto(site["url"], timeout=30000, wait_until="domcontentloaded")
        await page.wait_for_timeout(1500)
    except PWError as e:
        a.update(status="gave up", said=f"Could not open the site: {str(e).splitlines()[0][:120]}")
    s = {"uid": a["uid"], "page": page, "harness": harness, "actions": 0, "n": 0, "agent": a,
         "live": outdir / "live" / f"{a['uid']}.jpg"}
    rcc.sessions[a["uid"]] = s
    await frame(s)

    result: dict = {}
    if a["status"] == "working":
        env = {**os.environ, "AGENT_SESSION": a["uid"], "AGENT_BROWSE_PORT": str(args.port)}
        proc = await asyncio.create_subprocess_exec(*claude_cmd(harness, state["task"], args), cwd=str(HERE), env=env,
                                                    stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE,
                                                    limit=256 * 1024 * 1024)
        per_call: dict = {}

        async def read() -> None:
            nonlocal result
            while line := await proc.stdout.readline():
                try:
                    ev = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if ev.get("type") == "assistant":
                    m = ev.get("message") or {}
                    u = m.get("usage") or {}
                    per_call[m.get("id")] = sum(int(u.get(k) or 0) for k in USAGE_KEYS)
                    a["tokens"] = sum(per_call.values())
                    for c in m.get("content") or []:
                        if c.get("type") == "text" and c.get("text", "").strip():
                            a["said"] = c["text"].strip()[:200]
                elif ev.get("type") == "result":
                    result = ev

        try:
            await asyncio.wait_for(asyncio.gather(read(), proc.wait()), timeout=args.timeout)
        except asyncio.TimeoutError:
            proc.kill()
            a["said"] = "Ran out of time."
        u = result.get("usage") or {}
        a["tokens"] = sum(int(u.get(k) or 0) for k in USAGE_KEYS) or a["tokens"]
        said = str(result.get("result") or a["said"]).strip()
        a["said"] = said[:200]
        if site.get("check"):
            finished = await page.locator(site["check"]).count() > 0
        else:
            last = said.splitlines()[-1] if said else ""
            finished = bool(re.match(r"\W*DONE\b", last, re.I) or re.match(r"\W*DONE\b", said, re.I))
        a["status"] = "finished" if finished else "gave up"

    a["seconds"] = round(time.time() - a["started"], 1)
    await frame(s)
    await page.wait_for_timeout(1500)  # a beat on the last screen for the video
    video = page.video
    rcc.sessions.pop(a["uid"], None)
    await ctx.close()
    if video:
        src = Path(await video.path())
        dst = outdir / "videos" / f"{'AB'[a['site']]}-{a['sees']}-{a['uid']}.webm"
        dst.parent.mkdir(exist_ok=True)
        shutil.move(str(src), dst)
        a["video"] = str(dst)
    if fs:
        await asyncio.to_thread(fs.report, a["uid"], a["status"] == "finished", a["steps"], int(a["seconds"] * 1000), a["tokens"])
    if not TTY:
        print(f"[{'AB'[a['site']]}] {a['sees']:10} agent {a['uid']}: {a['status']}, {a['steps']} steps, "
              f"{a['tokens']:,} tokens, {a['seconds']}s. Said: {a['said'][:100]}", flush=True)


# ---------- scoring and the verdict ----------
BASE_TOKENS = {"text": 75_000, "screenshot": 200_000}  # what a clean, simple purchase costs each kind of agent


def agent_points(x: dict) -> float:
    """An agent that finishes gets 50 points, plus up to 50 more for using few tokens.
    An agent that gives up gets 0."""
    if x["status"] != "finished":
        return 0
    return 50 + 50 * min(1, BASE_TOKENS[x["sees"]] / max(1, x["tokens"]))


def score(agents: list[dict]) -> int:
    return round(sum(agent_points(x) for x in agents) / len(agents)) if agents else 0


def site_stats(i: int, sees: str | None = None) -> dict:
    ags = [x for x in state["agents"] if x["site"] == i and (sees is None or x["sees"] == sees) and x["status"] in ("finished", "gave up")]
    fin = [x for x in ags if x["status"] == "finished"]
    mean = lambda k, xs: round(statistics.mean(x[k] for x in xs)) if xs else None  # noqa: E731
    return {"agents": len(ags), "finished": len(fin), "tokens": mean("tokens", fin), "steps": mean("steps", fin),
            "seconds": mean("seconds", ags), "looks": mean("looks", fin), "score": score(ags)}


def pct(a, b) -> str:
    if not a or not b:
        return ""
    d = round((b - a) / a * 100)
    return f"{abs(d)}% {'fewer' if d < 0 else 'more'}" if d else "the same"


def verdict() -> dict:
    sites = state["sites"]
    out = {"sites": [], "by_agent": {}, "lines": []}
    for i, s in enumerate(sites):
        st = site_stats(i)
        out["sites"].append({**st, "name": s["name"]})
    for sees in sorted({x["sees"] for x in state["agents"]}):
        out["by_agent"][sees] = [site_stats(i, sees) for i in range(len(sites))]
    L = out["lines"]
    for i, s in enumerate(out["sites"]):
        L.append(f"{s['name']}: agent score {s['score']}/100. {s['finished']} of {s['agents']} agents finished"
                 + (f", using {s['tokens']:,} tokens and {s['steps']} steps on average." if s["tokens"] else "."))
    if len(sites) == 2:
        a, b = out["sites"]
        win = 1 if b["score"] > a["score"] else 0 if a["score"] > b["score"] else (1 if (b["tokens"] or 9e9) < (a["tokens"] or 9e9) else 0)
        w, l = out["sites"][win], out["sites"][1 - win]
        out["winner"] = win
        bits = []
        if w["finished"] / max(1, w["agents"]) > l["finished"] / max(1, l["agents"]):
            bits.append(f"more agents finished ({w['finished']} of {w['agents']} vs {l['finished']} of {l['agents']})")
        if w["tokens"] and l["tokens"]:
            bits.append(f"{pct(l['tokens'], w['tokens'])} tokens")
        if w["steps"] and l["steps"] and w["steps"] != l["steps"]:
            bits.append(f"{pct(l['steps'], w['steps'])} steps")
        L.append(f"Winner: {w['name']}" + (f": {', '.join(bits)}." if bits else "."))
        for sees, (sa, sb) in out["by_agent"].items():
            who = "Text agents" if sees == "text" else "Screenshot agents"
            if sa["tokens"] and sb["tokens"]:
                L.append(f"{who}: {sa['finished']} of {sa['agents']} finished on {a['name']}, {sb['finished']} of {sb['agents']} on {b['name']}. "
                         f"Tokens per finish: {sa['tokens']:,} vs {sb['tokens']:,}.")
            else:
                L.append(f"{who}: {sa['finished']} of {sa['agents']} finished on {a['name']}, {sb['finished']} of {sb['agents']} on {b['name']}.")
    return out


def flagsmith_summary(res: dict | None, fs: Flagsmith) -> list[str]:
    if not res or not res.get("payload"):
        return ["Flagsmith: no results yet."]
    names = {v: k for k, v in fs.metric_ids.items()}
    lines = []
    for m in res["payload"].get("metrics", []):
        key = names.get(m["metric_id"])
        v = m.get("variants") or {}
        na, nb = (v.get("control") or {}).get("n", 0), (v.get("site_b") or {}).get("n", 0)
        inf = (m.get("inference") or {}).get("site_b")
        label = {"tokens": "tokens", "steps": "steps", "time": "time", "finished": "finishing"}.get(key, key)
        if inf:
            lines.append(f"Flagsmith on {label}: site B is {abs(round(inf['lift'] * 100))}% {'lower' if inf['lift'] < 0 else 'higher'}, "
                         f"{round(inf['chance_to_win'] * 100, 1)}% chance B is better.")
        elif key == "tokens":
            lines.append(f"Flagsmith counted {na} agents on site A and {nb} on site B. It gives its verdict once each site has 50 agents.")
    return lines


# ---------- before/after video ----------
def make_video(outdir: Path) -> str | None:
    if not shutil.which("ffmpeg") or len(state["sites"]) != 2:
        return None
    pick = []
    for i in (0, 1):
        ags = [x for x in state["agents"] if x["site"] == i and x.get("video")]
        if not ags:
            return None
        pref = [x for x in ags if x["sees"] == "screenshot"] or ags
        med = statistics.median(x["tokens"] for x in pref)
        pick.append(min(pref, key=lambda x: abs(x["tokens"] - med)))
    from playwright.sync_api import sync_playwright
    banners = []
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        pg = b.new_page(viewport={"width": 640, "height": 56})
        for i, a in enumerate(pick):
            color = "#1f7a4d" if a["status"] == "finished" else "#b3261e"
            pg.set_content(f"""<body style="margin:0;background:#141413;color:#fff;font:600 19px system-ui;height:56px;display:flex;
                align-items:center;justify-content:space-between;padding:0 16px;box-sizing:border-box">
                <span>{state['sites'][i]['name']}</span><span style="font-weight:500;font-size:15px">
                <span style="color:{color}">{a['status']}</span> &middot; {a['steps']} steps &middot; {a['tokens']:,} tokens</span></body>""")
            f = outdir / f"banner{i}.png"
            pg.screenshot(path=str(f))
            banners.append(str(f))
        b.close()

    def leg(i: int) -> str:
        return (f"[{i}:v]setpts=PTS/4,scale=640:-2,tpad=stop_mode=clone:stop_duration=120[s{i}];"
                f"[{i + 2}:v]scale=640:56[b{i}];[b{i}][s{i}]vstack=inputs=2:shortest=1[v{i}]")

    dur = max(x["seconds"] for x in pick) / 4 + 2
    mp4, gif = outdir / "before-after.mp4", outdir / "before-after.gif"
    fc = f"{leg(0)};{leg(1)};[v0][v1]hstack=inputs=2,pad=iw+8:ih+8:4:4:color=0x141413[v]"
    r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", pick[0]["video"], "-i", pick[1]["video"],
                        "-loop", "1", "-i", banners[0], "-loop", "1", "-i", banners[1], "-filter_complex", fc,
                        "-map", "[v]", "-t", f"{dur:.1f}", "-r", "24", "-pix_fmt", "yuv420p", str(mp4)], capture_output=True, text=True)
    if r.returncode:
        console.print(f"[yellow]Could not make the video: {r.stderr[-200:]}")
        return None
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(mp4), "-vf",
                    "fps=8,scale=960:-2:flags=lanczos,split[a][b];[a]palettegen=max_colors=96[p];[b][p]paletteuse=dither=bayer",
                    str(gif)], capture_output=True)
    return str(mp4)


# ---------- terminal view ----------
def table() -> Table:
    t = Table(title=f"Task: {state['task'][:110]}", title_justify="left", expand=True)
    for c in ("Site", "Agent", "Sees", "Status", "Steps", "Looks", "Tokens", "Time", "Doing / said"):
        t.add_column(c, overflow="fold" if c == "Doing / said" else "ellipsis", ratio=4 if c == "Doing / said" else None)
    colors = {"finished": "green", "gave up": "red", "working": "yellow", "waiting": "dim"}
    for a in state["agents"]:
        secs = a["seconds"] or (round(time.time() - a["started"]) if a.get("started") else 0)
        t.add_row("AB"[a["site"]], a["uid"][-6:], a["sees"], f"[{colors[a['status']]}]{a['status']}", str(a["steps"]),
                  str(a["looks"]), f"{a['tokens']:,}", f"{secs:.0f}s", a["doing"] if a["status"] == "working" else a["said"][:90])
    return t


async def main() -> None:
    p = argparse.ArgumentParser(description="Send AI agents to your site(s) and see which is easier for them.")
    p.add_argument("urls", nargs="*", help="one site to score, or two to compare (default: the demo shops)")
    p.add_argument("--task", help="what the agents should do")
    p.add_argument("--agents", type=int, default=2, help="agents per site, per way of seeing (default 2)")
    p.add_argument("--sees", choices=["text", "screenshot", "both"], default="both")
    p.add_argument("--names", nargs=2, metavar=("A", "B"), help="names for the two sites")
    p.add_argument("--model", default="haiku")
    p.add_argument("--concurrency", type=int, default=8)
    p.add_argument("--max-budget", type=float, default=1.0)
    p.add_argument("--timeout", type=int, default=600)
    p.add_argument("--no-flagsmith", action="store_true", help="skip Flagsmith and split agents evenly")
    p.add_argument("--no-open", action="store_true", help="do not open the live page")
    p.add_argument("--port", type=int, default=47121, help="port for the agents' browser commands")
    p.add_argument("--live-port", type=int, default=47300)
    p.add_argument("--site-port", type=int, default=47200)
    args = p.parse_args()
    if not shutil.which("claude"):
        raise SystemExit("Claude Code (the `claude` command) is needed. Install it from https://claude.com/claude-code and log in.")

    demo = not args.urls
    if demo:
        serve_repo(args.site_port)
        shop = f"http://localhost:{args.site_port}/shop/index.html"
        state["sites"] = [{"name": "Messy shop", "url": f"{shop}?variant=classic", "check": "#order-id"},
                          {"name": "Agent-friendly shop", "url": f"{shop}?variant=agent_ready_v2", "check": "#order-id"}]
        state["task"] = args.task or rcc.TASK
    else:
        if len(args.urls) > 2:
            raise SystemExit("Give one URL to score, or two to compare.")
        names = args.names or ([f"Site A ({urlparse(args.urls[0]).netloc})", f"Site B ({urlparse(args.urls[1]).netloc})"]
                               if len(args.urls) == 2 else [urlparse(args.urls[0]).netloc])
        state["sites"] = [{"name": n, "url": u} for n, u in zip(names, args.urls)]
        state["task"] = f"{args.task or DEFAULT_TASK} {SAFE_RULES}"
        if not args.task:
            console.print(f"[dim]No --task given, so the agents will: {DEFAULT_TASK}")
    if args.names and demo:
        for s, n in zip(state["sites"], args.names):
            s["name"] = n

    tag = secrets.token_hex(3)
    outdir = HERE / "results" / f"mr-smith-{tag}"
    (outdir / "live").mkdir(parents=True)
    sees = ["text", "screenshot"] if args.sees == "both" else [args.sees]

    # Flagsmith decides which site each agent visits.
    fs = None
    if len(state["sites"]) == 2 and not args.no_flagsmith:
        fs = Flagsmith()
        if not fs.alive():
            raise SystemExit("Flagsmith is not running on localhost:8000. Start it with ./mr-smith (it starts Docker for you), "
                             "or add --no-flagsmith.")
        with console.status("Setting up the Flagsmith experiment..."):
            fs.setup_base()
            state["flagsmith"] = fs.start_experiment(tag, state["sites"][0]["url"], state["sites"][1]["url"], state["task"])
            for s in sees:
                arms = fs.assign(f"ms_{tag}_{s[:4]}", args.agents)
                for i, uids in enumerate(arms):
                    state["agents"] += [{"uid": u, "site": i, "sees": s} for u in uids]
        console.print(f"Flagsmith experiment [bold]{state['flagsmith']['flag']}[/] is running. "
                      "Flagsmith picks which site each agent visits.")
    else:
        for s in sees:
            for i in range(len(state["sites"])):
                state["agents"] += [{"uid": f"ms_{tag}_{s[:4]}_{i}{k}", "site": i, "sees": s} for k in range(args.agents)]
    for a in state["agents"]:
        a.update(status="waiting", steps=0, looks=0, tokens=0, seconds=0, doing="", said="")

    live_srv = await asyncio.start_server(lambda r, w: dash_handler(r, w, outdir), "127.0.0.1", args.live_port)
    bridge_srv = await asyncio.start_server(bridge, "127.0.0.1", args.port)
    live_url = f"http://localhost:{args.live_port}/"
    console.print(f"Watch it live: [bold underline]{live_url}[/]")
    if not args.no_open:
        webbrowser.open(live_url)

    sem = asyncio.Semaphore(args.concurrency)
    async with async_playwright() as pw:
        browser = await pw.chromium.launch()

        async def guarded(a):
            async with sem:
                try:
                    await run_agent(a, args, browser, fs, outdir)
                except Exception as e:
                    a.update(status="gave up", said=f"Runner error: {type(e).__name__}: {e}"[:200])

        jobs = asyncio.gather(*(guarded(a) for a in state["agents"]))
        if TTY:
            with Live(table(), console=console, refresh_per_second=2) as live:
                while not jobs.done():
                    live.update(table())
                    await asyncio.sleep(0.5)
                live.update(table())
        await jobs
        await browser.close()
    bridge_srv.close()

    v = verdict()
    if fs:
        with console.status("Asking Flagsmith for its verdict..."):
            v["flagsmith"] = flagsmith_summary(await asyncio.to_thread(fs.results), fs)
        v["lines"] += v["flagsmith"]
    state["verdict"] = v
    with console.status("Making the before/after video..."):
        video = await asyncio.to_thread(make_video, outdir)
    if video:
        state["video"] = "before-after.mp4"
        v["lines"].append(f"Before/after video: {video}")
    state["done"] = True
    (outdir / "summary.json").write_text(json.dumps(state, indent=2, default=str))
    (outdir / "summary.txt").write_text("\n".join(v["lines"]) + "\n")
    page = (HERE / "dashboard.html").read_text().replace(
        "<script>", "<script>window.STATIC = " + json.dumps(state, default=str).replace("</", "<\\/") + ";\n", 1)
    report = outdir / "report.html"
    report.write_text(page)

    console.rule("Mr. Smith's verdict")
    for line in v["lines"]:
        console.print(line, highlight=False)
    console.print(f"\nThe full report, with every agent's last screen and the video: {report}")
    if not args.no_open and not TTY:
        webbrowser.open(report.as_uri())
    if TTY:
        console.print(f"The live page stays open at {live_url}. Press Ctrl+C to quit.")
        try:
            await asyncio.Event().wait()
        except asyncio.CancelledError:
            pass
    live_srv.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass

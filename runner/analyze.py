"""Summarise agent runs honestly: per harness x variant, with intervals.

  .venv/bin/python runner/analyze.py runner/results/aria-XXXX.jsonl runner/results/screenshot-YYYY.jsonl

Reports completion (Wilson 95% CI), excess steps over the shortest path
(bootstrap 95% CI of the mean), tokens per successful purchase, and time.
"""
import json
import math
import random
import statistics as st
import sys

SHORTEST = {"classic": 13, "agent_ready": 10, "agent_ready_v2": 11}  # from runner/baseline.py
# Experiment 1: classic vs agent_ready. Experiment 2: agent_ready vs agent_ready_v2 (size buttons).
ORDER = ["classic", "agent_ready", "agent_ready_v2"]
random.seed(7)


def wilson(k, n, z=1.96):
    if n == 0:
        return (float("nan"),) * 2
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


def boot(xs, f=st.mean, b=4000):
    if len(xs) < 2:
        return (float("nan"),) * 2
    s = sorted(f([random.choice(xs) for _ in xs]) for _ in range(b))
    return s[int(0.025 * b)], s[int(0.975 * b)]


def boot_diff(a, b, n=4000):
    """Bootstrap CI of mean(a) - mean(b) and P(mean(a) < mean(b))."""
    if len(a) < 2 or len(b) < 2:
        return float("nan"), float("nan"), float("nan")
    diffs = sorted(st.mean(random.choices(a, k=len(a))) - st.mean(random.choices(b, k=len(b))) for _ in range(n))
    return diffs[int(0.025 * n)], diffs[int(0.975 * n)], sum(d < 0 for d in diffs) / n


def main(paths):
    rows = [json.loads(l) for p in paths for l in open(p) if l.strip()]
    print(f"{len(rows)} runs from {len(paths)} file(s)\n")
    groups = [(h, [r for r in rows if r.get("harness") == h]) for h in sorted({r.get("harness", "?") for r in rows})]
    if len(groups) > 1:
        groups.append(("all harnesses pooled (what Flagsmith sees)", rows))
    for h, hrows in groups:
        print(f"=== harness: {h} ===")
        variants = [v for v in ORDER if any(r["variant"] == v for r in hrows)]
        by = {}
        for v in variants:
            vs = [r for r in hrows if r["variant"] == v]
            ok = [r for r in vs if r["success"]]
            excess = [r["shop_steps"] - SHORTEST[v] for r in ok]
            tok = [r["tokens"] for r in ok]
            secs = [r["seconds"] for r in ok]
            lo, hi = wilson(len(ok), len(vs))
            by[v] = {"excess": excess, "tokens": tok, "secs": secs, "all_tokens": [r["tokens"] for r in vs]}
            print(f"  {v:14} n={len(vs):2}  completed {len(ok)}/{len(vs)} ({len(ok)/len(vs):.0%}, 95% CI {lo:.0%}-{hi:.0%})")
            if ok:
                elo, ehi = boot(excess)
                tlo, thi = boot(tok)
                print(f"                 excess steps over shortest path: mean {st.mean(excess):.1f} (CI {elo:.1f}-{ehi:.1f}), median {st.median(excess)}")
                print(f"                 tokens per successful purchase:  mean {st.mean(tok):,.0f} (CI {tlo:,.0f}-{thi:,.0f}), median {st.median(tok):,.0f}")
                print(f"                 tokens per run (incl. failures): mean {st.mean(by[v]['all_tokens']):,.0f}")
                print(f"                 seconds per purchase:            mean {st.mean(secs):.0f}, median {st.median(secs):.0f}")
        if len(variants) == 2 and all(by[v]["tokens"] for v in variants):
            c_name, t_name = variants
            for k, label in (("excess", "excess steps"), ("tokens", "tokens/success"), ("all_tokens", "tokens/run"), ("secs", "seconds")):
                a, c = by[t_name][k], by[c_name][k]
                lo, hi, pr = boot_diff(a, c)
                rel = (st.mean(a) - st.mean(c)) / st.mean(c) if st.mean(c) else float("nan")
                print(f"  {t_name} - {c_name}, {label:14}: {st.mean(a) - st.mean(c):+,.1f} ({rel:+.0%}), 95% CI {lo:+,.1f} to {hi:+,.1f}, P({t_name} lower) = {pr:.0%}")
        print()


if __name__ == "__main__":
    main(sys.argv[1:])

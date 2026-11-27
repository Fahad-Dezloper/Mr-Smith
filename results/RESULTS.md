# Results: batch 1 (pre-registered)

**Setup:** 80 real agent runs, all Claude Haiku via headless Claude Code, 40 per harness. Each agent got the same task, "buy one pair of Feature Flag Socks in size M and ship to …". Variant assignment came from Flagsmith (`agent_experience`, 50/50 within segment `ai_agents`). Raw rows are in `batch1-*.jsonl`; the full analysis output is in `batch1-analysis.txt`.

Shortest possible path, from `runner/baseline.py`: classic 13 steps, agent_ready 10 steps.

## Accessibility-tree agents (like Claude Code + Playwright MCP)
| | classic (n=16) | agent_ready (n=24) | difference (95% CI) |
|---|---|---|---|
| Completed | 13/16 = **81%** (CI 57–93%) | 24/24 = **100%** (CI 86–100%) | |
| Tokens per successful purchase | 148,509 | **72,833** | **−51%** (−57% to −47%) |
| Seconds per purchase | 73 | **40** | **−45%** |
| Extra steps beyond shortest path | 0.2 | 0.0 | |

**Why 3 classic runs failed:** the blocking cookie modal's "Accept all" is a `div`, so it has no button role in the accessibility tree. The agents clicked the product card underneath, every click was intercepted by the overlay and timed out, and they gave up. This is the pop-up failure mode the literature describes, reproduced.

## Screenshot agents (like computer-use agents)
| | classic (n=22) | agent_ready (n=18) | difference (95% CI) |
|---|---|---|---|
| Completed | 22/22 = **100%** (CI 85–100%) | 16/18 = **89%** (CI 67–97%) | |
| Tokens per successful purchase | 356,429 | 385,904 | +8% (CI crosses 0) |
| Seconds per purchase | 88 | 83 | −6% |
| Extra steps beyond shortest path | 4.0 | **6.3** | +2.3 (worse) |

**Why agent_ready did worse here:** the "accessible" native `<select>` for size. Its option list is drawn outside the page, so it never appears in a page screenshot. Vision agents clicked, pressed arrow keys and typed "M", couldn't confirm the choice, and wasted steps; 2 of them gave up. The custom `div` dropdown in classic, which is bad for accessibility-tree agents, is fully visible in screenshots.

## What we learned
1. **For accessibility-tree agents, agent-readiness roughly halves the cost of a purchase and removes failures.**
2. **"Agent-ready" is not one thing.** A fix that helps accessibility-tree agents can hurt vision agents. That's exactly why it should be **A/B tested with Flagsmith rather than assumed**.
3. **Next experiment:** an `agent_ready_v2` with size as visible, labelled buttons, so it works for both perception styles.

## What Flagsmith's engine says
Flagsmith received every event (0 identities excluded) and its raw means agree with ours.

| Metric | control | agent_ready |
|---|---|---|
| Tokens | 253,951 | 193,827 |
| Steps | 14.0 | 11.7 |
| Time | 64.5 s | 43.9 s |
| Completion | 0.9 | 0.9 |

Flagsmith still shows **"collecting data"**. It computes a chance to win only once each arm has at least 50 identities, and we had 41 and 47. We should have sized the batch for that floor. Two more caveats:
- Flagsmith's experiment pools both harnesses, whose effects point in opposite directions.
- Its counts include a few smoke-test and page-check visits outside the pre-registered batch.

## Limits
- One shop, one task, one model.
- About 20 runs per arm per harness. Completion intervals are wide.
- Several UI changes are bundled into each variant.
- Passive detection would miss many real-world agents; see `docs/EXPERIMENT.md`.

# Experiment design: A/B testing the agent experience

*Mr. Smith handles your agent experience. Your designers can handle the humans.*

## Why
More and more website visitors are AI agents acting for a person ("buy me socks in size M"). When a site confuses an agent, that person pays for it in tokens and time, and the agent usually gives up silently. **The agent that abandoned your site never tells you why.** So we measure agents passively and test fixes with Flagsmith, the same way teams test fixes for humans.

## Hypothesis
For AI-agent visitors, an **agent-ready** checkout spends **fewer tokens per successful purchase** and wastes **fewer steps beyond the shortest path** than the **classic** checkout, without changing what humans see. The agent-ready checkout has named buttons and links, labelled fields, a native select and checkbox, and no blocking pop-ups.

## Variants
| | classic (control) | agent_ready |
|---|---|---|
| Cookie notice | blocking modal, `div` buttons | non-blocking bar, real `<button>` |
| Promo | newsletter pop-up after 1.2 s, `×` span to close | none |
| Product links | clickable `div` cards | `<a>` "View Feature Flag Socks" |
| Size | custom `div` dropdown | native `<select>` labelled "Size" |
| Add to cart / cart | icon-only `div`s (＋🛍, 🛒) | named buttons and links |
| Checkout form | placeholder-only inputs, custom checkbox that doesn't expose its state, "Invalid" error | labelled inputs with `autocomplete`, native checkbox, specific error |

The literature backs these patterns as agent blockers, the custom dropdown and timed pop-up most strongly. See `docs/research/web-agent-papers-and-failure-modes.md`. Classic genuinely needs more clicks, so we report steps **relative to each variant's shortest path**: 13 for classic and 10 for agent_ready, measured by `runner/baseline.py`.

## Flagsmith setup (self-hosted)
| Piece | Value |
|---|---|
| Trait | `actor` = `agent` or `human`, plus `agent_signal`, set on every visit by `shop/agent-detect.js` |
| Segment | `ai_agents`: `actor` equals `agent` |
| Flag | `agent_experience`, multivariate. Control is `classic`; the variant has key `agent_ready` |
| Experiment audience | segment `ai_agents` only, so humans always get `classic` (verified: 20/20 humans not enrolled) |
| Split | 50 / 50 |

## Metrics
| Metric | Event | Aggregation | Better when |
|---|---|---|---|
| **LLM tokens per run** (primary) | `agent_tokens`, value = input + output + cache tokens reported by the agent runtime | mean | lower |
| Steps to purchase | `agent_steps`, value = clicks + field changes counted by the shop | mean | lower |
| Task completed | `task_completed` | occurrence | higher |
| Time to purchase | `time_to_purchase_ms` | mean | lower |

Our own analysis (`runner/analyze.py`) adds:
- **excess steps** over the shortest path;
- **tokens per successful purchase**;
- Wilson CIs for completion and bootstrap CIs for means.

## Agents (traffic)
Real LLM agents (headless Claude Code, `claude -p`), each sandboxed to one browser-control command. We use two perception harnesses modelled on production agents; see `docs/research/how-browser-agents-see-pages.md`.
- **aria:** Playwright's AI accessibility snapshot plus `aria-ref` actions. This is exactly what Claude Code with Playwright MCP sees.
- **screenshot:** a PNG plus pixel clicks and keyboard input, like computer-use agents (Operator, ChatGPT agent, Gemini).

The agent prompt contains only the task and the tool usage, with no hints about pop-ups or the site. The agent isn't told which variant it got.

## Pre-registered sample and decision
- **40 runs per harness**, about 20 per arm, fixed in advance. We don't stop early on a good-looking "chance to win".
- **Model:** Claude Haiku (via Claude Code).
- **Decision:** ship `agent_ready` to the agent segment if tokens per run have a chance to win above 95% and completion is not worse.
- **Completion** with about 20 per arm is reported descriptively; it can't be powered at this N.

## Known limits
- **Passive detection** catches automation like ours (`navigator.webdriver`, headless UA) and agents that declare themselves (`Claude-Agent` UA, Claude in Chrome's `claude-agent-*` page markers). It **misses** agents running in a person's own browser (Atlas, Comet, Edge Copilot) and stealth cloud browsers. ChatGPT agent's signed `Signature-Agent` header is visible only server-side.
- **Scope:** one shop, one task, one model, two harnesses. The variants change several things at once, so the result is about the bundle, not any single fix.
- **Smoke tests:** a handful of smoke-test runs, two of them with an earlier, coached harness, are also in the Flagsmith experiment. The repo's analysis uses only the pre-registered batch.

---

# Experiment 2: visible size buttons (pre-registered before any run)

## Why
Batch 1 showed `agent_ready` halving tokens for accessibility-tree agents but *hurting* screenshot agents: the option list of a native `<select>` never appears in a screenshot, so 2 of 18 vision agents gave up and the rest wasted about 2 steps on the size picker.

## What changed in Flagsmith
1. **Experiment 1 completed** with rollout decision *variant*: `agent_experience` now serves `agent_ready` to everyone. Its changes are ordinary accessibility fixes, so humans get them too.
2. **New multivariate flag `size_picker`**: control `dropdown` (the native select), variant key `buttons`. The buttons are visible, labelled S/M/L/XL buttons in a "Size" group with `aria-pressed`, plus a visible "Selected size: M" line.
3. **New experiment "Visible size buttons"**: audience `ai_agents`, 50/50, the same 4 metrics.

In our data the two arms are called `agent_ready` (dropdown) and `agent_ready_v2` (buttons). Shortest path, from `runner/baseline.py`, is 10 for agent_ready and 11 for agent_ready_v2, because a Playwright `select_option` doesn't fire a trusted change event and so isn't counted.

## Hypothesis
Visible size buttons keep the accessibility-tree result and remove the screenshot-agent failures, so **tokens per run fall for agents overall**, and completion is not worse for either harness.

## Sample and decision
- **60 runs per harness** (about 30 per arm), 120 in total, Claude Haiku, fixed in advance. That puts both arms above Flagsmith's 50-identity floor, so its engine returns a verdict.
- **Decision:** ship `buttons` if Flagsmith's chance to win on LLM tokens is above 95% and completion is not worse in either harness. If the two harnesses disagree, we report that instead of a pooled win.
- Four exposure-only page checks (`snap2_*`) were made while verifying the setup, and are in Flagsmith's counts.

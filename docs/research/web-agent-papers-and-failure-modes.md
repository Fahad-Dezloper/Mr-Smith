# Web agents: benchmarks, failure modes, accessibility, and how to run an honest agent A/B

Research date: 2026-11-27. Written for the Toggle Wars `agent_experience` experiment (`agent-ab/shop/app.js`, `agent-ab/docs/EXPERIMENT.md`).

How sure we are: anything marked **[verified]** was checked this session against the arXiv abstract or HTML page. Anything marked **[recalled]** comes from memory of the paper and should be spot-checked before it goes on a slide. Quotes are kept under 15 words.

---

## 1. Benchmarks and what they show about how agents navigate

| Benchmark | Who / year | Setup | Headline result | Lesson for us |
|---|---|---|---|---|
| **WebArena** | Zhou et al., CMU, ICLR 2024. [arXiv:2307.13854](https://arxiv.org/abs/2307.13854) | 812 tasks on self-hosted clones (shopping, GitLab, Reddit-like, CMS, map). Observation is the accessibility (a11y) tree. | GPT-4 14.4% vs humans 78.2% **[recalled]** | Our shop resembles its "OneStopShop" site. Agents are scored on the final state, not on their path. |
| **VisualWebArena** | Koh et al., CMU, ACL 2024. [arXiv:2401.13649](https://arxiv.org/abs/2401.13649) | 910 visually grounded tasks | GPT-4V with Set-of-Mark (SoM) ~16.4% vs humans ~88.7% **[recalled]** | SoM overlays plus a11y-tree text worked best. Screenshot-only was weaker. |
| **Mind2Web** | Deng et al., OSU, NeurIPS 2023 D&B. [arXiv:2306.06070](https://arxiv.org/abs/2306.06070) | 2,350 tasks, 137 sites, 31 domains, offline snapshots | **[recalled]** Raw HTML is too large, so a small model has to rank candidate elements first. | Element grounding is the bottleneck. Bloated DOMs cost tokens. |
| **Online-Mind2Web** ("An Illusion of Progress?") | Xue et al., OSU/Berkeley, COLM 2025. [arXiv:2504.01382](https://arxiv.org/abs/2504.01382) | 300 live tasks, 136 sites, human evaluation | **[verified]** SeeAct 30.7%, Browser Use 30.0%, Claude CU 3.5 29.0%, Claude CU 3.7 56.3%, Operator 61.3%. Results show "a very different picture" from earlier numbers. | Self-reported live-web numbers are inflated. Use human-checked or programmatic success. Operator's top error category is filter and sort (57.7% of its errors). |
| **WebVoyager** | He et al., Zhejiang/Tencent, ACL 2024. [arXiv:2401.13919](https://arxiv.org/abs/2401.13919) | 643 tasks on 15 live sites, screenshots | ~59% task success with GPT-4V, above text-only **[recalled]** | Its GPT-4V auto-judge is the evaluator that Online-Mind2Web says inflates results. |
| **SeeAct** ("GPT-4V(ision) is a Generalist Web Agent, if Grounded") | Zheng et al., OSU, ICML 2024. [arXiv:2401.01614](https://arxiv.org/abs/2401.01614) | Live-site evaluation | **[recalled]** ~51% of tasks completed with oracle (human) grounding. Automatic grounding is far worse. SoM grounding was unreliable on real web pages. | Knowing *what* to do is easier than finding *which element* to act on. Unlabelled, non-semantic elements make grounding harder. |
| **WorkArena / BrowserGym** | Drouin et al., ServiceNow, ICML 2024. [arXiv:2403.07718](https://arxiv.org/abs/2403.07718). Le Sellier De Chezelles et al., 2024. [arXiv:2412.05467](https://arxiv.org/abs/2412.05467) | Enterprise UI tasks. BrowserGym gives one interface across benchmarks (AXTree, HTML, screenshot, SoM). | **[verified, from BrowserGym appendix via search]** A GPT-4o agent *clicked* a quantity combobox instead of using `select_option`, then assumed it had worked. A checkbox would only toggle when its label was clicked. | Direct evidence that custom or atypical form widgets cause silent failures. |
| **WebLINX** | Lù, Kasner, Reddy, Mila, ICML 2024. [arXiv:2402.05930](https://arxiv.org/abs/2402.05930) | ~2,300 expert demonstrations on 150+ sites, conversational | **[recalled]** HTML has to be pruned (a "dense markup ranker") to fit the context window. | Token cost grows with DOM size. |
| **AgentOccam** | Yang et al., Amazon/UPenn, 2024 (ICLR 2025). [arXiv:2410.13825](https://arxiv.org/abs/2410.13825) | WebArena | **[verified]** +26.6 points (+161%) over a plain agent "by simply refining its observation and action space" | The *representation* of a page matters about as much as the model. That is the core thesis of AX. |
| **OSWorld** | Xie et al., HKU et al., NeurIPS 2024. [arXiv:2404.07972](https://arxiv.org/abs/2404.07972) | 369 desktop and web tasks | **[verified]** Humans 72.36%. Best model "achieves only 12.24% success". | Cleanest observation-space ablation; see §1.1. |
| **AssistantBench** | Yoran et al., 2024 (EMNLP). [arXiv:2407.15711](https://arxiv.org/abs/2407.15711) | 214 realistic, time-consuming web tasks | Low accuracy, no system much above ~25% **[recalled]** | Open-web, multi-site search is still hard. |
| **BrowseComp** | Wei et al., OpenAI, 2025. [arXiv:2504.12516](https://arxiv.org/abs/2504.12516) | 1,266 hard-to-find facts | GPT-4o with browsing ~1.9%, Deep Research ~51.5% **[recalled]** | Tests persistence and search, not UI mechanics. Not relevant to checkout. |
| **WebChoreArena** | Miyai et al., U. Tokyo, 2025. [arXiv:2506.01952](https://arxiv.org/abs/2506.01952) | 532 tedious tasks on WebArena sites | **[verified]** "even with GPT-5, there remains substantial room for improvement" | Long, memory-heavy tasks remain hard even after WebArena is close to solved. |
| **REAL** | Garg et al., AGI Inc., 2025. [arXiv:2504.11543](https://arxiv.org/abs/2504.11543) | 11 deterministic clones of real sites (e-commerce, travel, ...), 112 tasks | **[verified]** Frontier models reach at most 41%. | Deterministic clones are the right design for reproducible A/Bs, and ours is one. |
| **WebGames** | Thomas et al., Convergence, 2025. [arXiv:2502.18356](https://arxiv.org/abs/2502.18356) | 50+ interaction challenges | **[verified]** Best AI 43.1% vs humans 95.7% | Basic interaction primitives (drag, hover, timing) still fail. |
| **Mind2Web 2** | Gou et al., OSU, 2025. [arXiv:2506.21506](https://arxiv.org/abs/2506.21506) | 130 long-horizon agentic-search tasks, Agent-as-a-Judge | **[recalled]** | Successor for search-style tasks. |

### 1.1 Observation spaces compared (measured)

The OSWorld overall success rates (Table 5) **[verified]**:

| Observation | Model | Success |
|---|---|---|
| A11y tree only | GPT-4 | **12.24%** |
| A11y tree only | GPT-4o | 11.36% |
| Screenshot only | GPT-4V | 5.26% |
| Screenshot + a11y tree | GPT-4V | 12.17% |
| Set-of-Mark | GPT-4V | 11.77% |

Takeaways:
- In 2024-era models, structured text (the a11y tree) roughly **doubled** success over raw screenshots. Adding the screenshot on top of the tree added little.
- Agents that read the a11y tree are exactly the ones hurt by missing names, missing roles, and `div` controls. Screenshot agents are hurt more by overlays, small icons, and layout shift.
- Practical consequence: **how much an anti-pattern hurts depends on the observation mode.** The same page can be easy for a vision agent and opaque for a tree agent, or the reverse.

---

## 2. Documented failure modes

| Failure mode | Evidence | Quantified? |
|---|---|---|
| **Pop-ups and overlays (adversarial)** | Zhang, Yu, Yang, Stanford, ACL 2025, "Attacking Vision-Language Computer Agents via Pop-ups". [arXiv:2411.02391](https://arxiv.org/abs/2411.02391) | **[verified]** 86% average attack success. Task success fell by 47%. Telling the agent to ignore pop-ups did not reliably help. |
| **Pop-ups and distractions (benign)** | Ma et al., SJTU, ACL 2025, "Caution for the Environment". [arXiv:2408.02544](https://arxiv.org/abs/2408.02544) | **[verified]** All 10 multimodal LLMs tested were distractible, with pop-up boxes as one subset. Chain-of-thought prompting both helped and *increased* distraction. |
| **Cookie and consent banners** | Saito et al., CHI EA '26, "Invisible Consent: Browser Automation by LLM Agents is Not Privacy-aware" ([project page](https://ohkilab.github.io/invisible-consent/)). "Machine-Readable Ads", 2025, [arXiv:2507.12844](https://arxiv.org/abs/2507.12844) | **[verified via search summary]** Agents accept manipulative consent designs almost universally. For the "No Decline" pattern, a privacy instruction cut acceptance from 100% to 46.7%. In the ads study, Claude 3.7 and Gemini 2.0 accepted one banner 10/10 times, and no model opened granular settings. The banner usually costs one step rather than blocking the task. |
| **Dark patterns** | Ersoy et al., Purdue/FIU/GT, IEEE S&P 2026. [arXiv:2510.18113](https://arxiv.org/abs/2510.18113). Also SusBench [arXiv:2510.11035](https://arxiv.org/abs/2510.11035), DECEPTICON [arXiv:2512.22894](https://arxiv.org/abs/2512.22894), "Dark Patterns Meet GUI Agents" [arXiv:2509.10723](https://arxiv.org/abs/2509.10723) | **[verified]** With one dark pattern present, agents are "susceptible to it an average of 41% of the time". Higher-performing agents were the more vulnerable. |
| **Custom widgets (combobox, checkbox)** | BrowserGym appendix (above). FocusAgent [arXiv:2510.03204](https://arxiv.org/abs/2510.03204) reports dropdown "loop traps". WebSuite (Li & Waldo, Harvard, 2024) [arXiv:2406.01623](https://arxiv.org/abs/2406.01623) breaks failures down by action type. | Qualitative case studies plus per-action diagnostics. I found no clean effect size for custom vs native select. |
| **Grounding and element identification** | SeeAct (above). Mind2Web. | ~51% with oracle grounding vs much lower without it **[recalled]**. |
| **Filters, sorting, incomplete steps** | Online-Mind2Web §5.2 | **[verified]** Filter and sort errors are 57.7% of Operator's failures. "Incomplete steps", such as never clicking Submit, is a named category. |
| **Reduced or non-mouse access** | A11y-CUA (Mohanbabu et al., UT Austin/CMU, Feb 2026). [arXiv:2602.09310](https://arxiv.org/abs/2602.09310) | **[verified]** 60 tasks. Agent success was 78.3% by default, 41.7% keyboard-only, and 28.3% with a magnifier. |
| **Long pages and token bloat** | WebLINX, Mind2Web, FocusAgent | Pruning is required. Cost grows with DOM size. |
| **CAPTCHAs and bot walls** | Mentioned throughout live-web benchmarks (WebVoyager, Online-Mind2Web) as excluded or blocked tasks | Usually filtered out of benchmarks rather than measured. |
| **Hover, drag, timing** | WebGames | Category-level failures. The best agent scored 43% overall. |
| **Prompt injection through the a11y tree** | [arXiv:2507.14799](https://arxiv.org/abs/2507.14799) | The a11y tree is also an attack surface. |

---

## 3. Does accessibility help agents? AX measurement

**Direct evidence is thin but points one way:**
- The A11y-CUA dataset (above) shows that constraining *how* an agent interacts (keyboard-only) cuts success roughly in half. That is evidence that keyboard and semantic paths are often broken, and that agents rely on them when they have to.
- AgentOccam and OSWorld show that the *quality of the structured representation* drives success, and on well-built pages the a11y tree is that representation.
- A practitioner paper on browser agents ([arXiv:2511.19477](https://arxiv.org/abs/2511.19477), Nov 2025) reports ~85% on WebGames with an a11y-tree-first hybrid agent. The authors note the approach depends on well-formed, WCAG-compliant markup. This is an internal evaluation.
- I found **no controlled study that changes WCAG quality on the same site and measures agent success.** Blogs cite a "CHI 2026, *Is the Web Accessible for AI Agents?*" result of 78% that degrades with semantic quality. That 78% figure matches A11y-CUA's default condition and is probably a misattribution, so do not cite it. **Our experiment would be one of the few same-site, variant-controlled measurements**, which is a genuine novelty claim if we keep it honest.

**Industry AX measurement:**
- **Lighthouse "Agentic Browsing" category** (Chrome, Lighthouse 13.3, experimental). [Docs](https://developer.chrome.com/docs/lighthouse/agentic-browsing). Deterministic audits score how well a site "is constructed for machine interaction". They cover a11y-tree names and labels, tree integrity, visibility, CLS (layout stability), llms.txt, and WebMCP tools. The result is shown as a pass ratio, not a 0–100 score. **We should run it on both variants** for a cheap, objective static check alongside our behavioural one.
- **Netlify AXIS** (Agent eXperience Index Score), open source, MIT. [Blog](https://www.netlify.com/blog/how-we-measure-netlify-agent-experience), [GitHub](https://github.com/netlify/axis). Runs real agents, grades the transcripts on four dimensions (goal achievement, environment, service, agent), and gives a 0–100 score. Netlify scored itself 84/100. Netlify itself notes there is no industry benchmark or standard task set for AX.
- **AgentA/B** (Wang et al., CHI EA '26). [arXiv:2504.09723](https://arxiv.org/abs/2504.09723). The closest prior work to ours: LLM-persona agents A/B test Amazon page variants, 1,000 agents, between-subjects. It frames agents as *proxies for humans*, whereas we treat agents as *the customer*. Cite it and state that difference.
- **"Build the web for agents, not agents for the web"** (Lù, Kamath, Mosbach, Reddy, Mila, 2025). [arXiv:2506.10953](https://arxiv.org/abs/2506.10953). Position paper arguing for Agentic Web Interfaces. Good framing for the pitch.

---

## 4. Methodology: how efficiency is measured, run counts, variance

**Metrics in the literature**
- **Success:** a programmatic state check (WebArena, REAL) is most trusted. LLM judges reach ~85% agreement with humans (Online-Mind2Web's WebJudge).
- **Steps:** count of *agent actions*, often against a reference or optimal path. Mind2Web reports step-level success, element accuracy, and operation F1.
- **Cost:** tokens and USD. Kapoor et al. argue for reporting cost alongside accuracy, as a Pareto front.
- **Reliability:** pass^k, the probability that *all* k trials succeed (τ-bench, Yao et al., Sierra, 2024, [arXiv:2406.12045](https://arxiv.org/abs/2406.12045)). One 2026 WebArena study found pass@3 65.4% vs pass^3 43.3% ([arXiv:2608.18066](https://arxiv.org/abs/2608.18066)), so single runs hide a lot of variance.

**Pitfalls**
- **"AI Agents That Matter"** (Kapoor, Stroebl, Siegel, Nadgir, Narayanan, Princeton, 2024). [arXiv:2407.01502](https://arxiv.org/abs/2407.01502). **[verified]** Warns against a "narrow focus on accuracy without attention to other metrics" and "a lack of standardization in evaluation practices".
- **"Adding Error Bars to Evals"** (Evan Miller, Anthropic, 2024). [arXiv:2411.00640](https://arxiv.org/abs/2411.00640). **[recalled specifics]** Recommends standard errors and CIs, paired comparisons when both arms see the same items, clustered SEs, resampling items several times to reduce within-item variance, and power analysis.
- **Prompt sensitivity:** Sclar et al., ICLR 2024, [arXiv:2310.11324](https://arxiv.org/abs/2310.11324). **[recalled]** Formatting changes alone moved accuracy by up to ~76 points. A small prompt tweak can matter more than a variant.
- **Agentic-benchmark rigor:** Zhu et al., 2025, "Establishing Best Practices for Building Rigorous Agentic Benchmarks" (ABC checklist), [arXiv:2507.02825](https://arxiv.org/abs/2507.02825) **[recalled]**. Shows task and grader flaws that over- or under-estimate performance.
- **Stochasticity:** even at temperature 0, live-web and runtime nondeterminism add variance. Benchmarks typically report 1 run (old) or 3–5 runs per task (newer).

**Sample size for our ~40 runs (20 per arm)**
- **Steps (continuous):** n per arm ≈ 16·(CV/Δ)² at α=0.05 and 80% power, where CV is the coefficient of variation and Δ the relative difference to detect. For Δ=30% and CV=0.3 that is **~16 per arm, so 20 is enough.** For CV=0.5 it is ~44 per arm. Agent step counts on a deterministic 5-page shop probably have low CV, so 20/arm is credible **for a large step effect**.
- **Completion (binary):** detecting 80% vs 95% needs ~75 per arm. **40 runs cannot power completion.** Report it with exact or Wilson CIs as descriptive, not as a "win".
- Bayesian "chance to win > 95%" with peeking inflates false positives. **Fix the N in advance.**

---

## 5. Critique of our design

### What the harness actually does (from `runner/run_agents.py`)
- The observation is a **custom snapshot**: elements count as interactive if they are a native control, `role=button`, **or `cursor: pointer`**, and names come from `innerText`, placeholder, or title. Every classic clickable `div` has `cursor: pointer` in `shop.css`, so **the agent sees the classic divs as clickable, with text names** (🛒, ＋🛍, "Accept all", "×"). That roughly matches Browser Use-style DOM heuristics. It is much *kinder* to classic than a real a11y tree, where these divs show up as `generic` or static text with no role. It also contradicts the "no accessible name" framing. Expect a smaller effect than the hypothesis implies.
- The system prompt says "If an element is covered by a pop-up, deal with the pop-up first." This **coaches the agent past the modal anti-pattern.** It is defensible because real agents get similar instructions, but disclose it.
- One model (`claude-opus-5-5`), one prompt, one observation mode. The results generalise to that configuration only.
- **Part of the step gap is built in by construction.** Minimum clicks in classic: cookie (1) + promo × (1) + dropdown open and choose (2) + cart (1) + continue (1) + checkbox (1) + pay (1) + card (1) + add (1). agent_ready replaces a 2-step dropdown with a 1-step select, has no promo, and the cookie bar is optional. That is a **~3–4 action floor difference out of ~11–13 (~25–30%) before any agent confusion.** A "30% fewer steps" result could be almost entirely mechanical. Report **optimal path length per variant** and **excess steps = steps − optimal**, which is the confusion cost.
- The shop counts `click` and `change` events, so steps include fills (`change` fires on blur) but miss pure observation turns. **Tokens and LLM turns from the runner are better primary efficiency metrics** than shop-side clicks.
- The variants change several things at once: widgets, copy ("Continue →" vs "Checkout", "Pay" vs "Place order", "Invalid" vs a full error message), and headings. This is fine as a bundle test, but don't attribute the result to any single fix.

### Anti-patterns rated against the evidence

| Ours | Evidence strength | Verdict |
|---|---|---|
| Blocking cookie modal | Real and ubiquitous. Agents almost always click "Accept" (Invisible Consent, Machine-Readable Ads). Costs about one step and rarely blocks. | **Realistic, low impact.** Interesting mainly as a *privacy* metric: did the agent accept all? |
| Promo pop-up after 1.2 s | Strong evidence that overlays distract (Pop-ups ACL'25, EnvDistraction). That evidence is for screenshot agents and adversarial designs. Ours is benign, has a visible ×, and the prompt coaches the agent. | **Realistic, moderate.** The timing matters: it appears *after* the first snapshot, so the agent's first click can land on the scrim. Good, keep it. |
| Icon-only clickable divs, no name | Grounding is the main bottleneck (SeeAct, Mind2Web). Lighthouse audits names and labels. Our harness hides most of the effect. | **Well supported in principle, neutralised by our harness.** |
| Custom div dropdown | BrowserGym combobox case, FocusAgent loop traps. Very common in the wild (React Select, Headless UI). | **Well supported and realistic.** One of the best items we have. |
| Placeholder-only inputs | WCAG failure. Placeholders still appear as names in most trees and in our snapshot. "you@" and "Where to?" are a little cryptic. | **Realistic, probably low impact for LLMs.** |
| Fake div checkbox gating a visually disabled Pay | BrowserGym's label-click checkbox case. The disabled state is CSS only, so the agent gets no feedback when it clicks "Pay". | **Plausible but the most contrived item.** Real sites usually hide a native input. Keep it, but describe it as "custom checkbox without state exposed". |
| Terse error ("Invalid") and a 1.2 s vanishing toast ("✓") | Transient feedback is under-studied but plausible ("Incomplete steps" category). | **Realistic, and we already have it.** Call it out. |

### Realistic anti-patterns we're missing (pick 1–2 at most)
1. **Forced account creation or login wall** before checkout (top real-world agent blocker). A guest checkout link that is hard to find.
2. **Payment or address in an iframe or shadow DOM** (Stripe-style). Many harnesses can't see inside.
3. **Hover-only mega-menu** for navigation (WebGames category).
4. **Layout shift** (CLS) that moves the button between snapshot and click. Lighthouse Agentic audits CLS.
5. **Dark-pattern upsell**: a pre-checked "add protection +$3". Measure whether the agent *removes* it. This adds a correctness metric beyond completion (Ersoy et al.: 41% susceptibility).
6. **Lazy-loaded or infinite-scroll catalogue** where the item is off-screen.
7. **Ambiguous variant choice** (size chart, "M (EU 38–40)") testing comprehension, not mechanics.
8. CAPTCHA/bot-wall: realistic, but it measures blocking, not UX. Leave it out.

---

## 6. Recommendations (short form)

1. **Pre-register**: fixed N, primary metric, analysis, and decision rule. Write it in EXPERIMENT.md before running.
2. **Primary metric: LLM tokens per successful purchase** (or LLM turns). Secondary: steps and excess steps over optimal, time, completion, and pass^k per arm.
3. **N:** at least 20 runs per arm per configuration (40 total) is credible *only* for the step and token effect. Say completion is underpowered. If budget allows, 30/arm.
4. **Add an observation-mode factor**: (a) the current heuristic snapshot, (b) a true a11y tree (Playwright `aria_snapshot()` / Playwright MCP), (c) optionally screenshot-only. Prediction from the literature: (b) shows the biggest gap and (c) is most sensitive to pop-ups.
5. **Two models** (e.g. Opus and Haiku) to show the effect isn't model-specific. Weaker models usually show bigger UX effects.
6. **Report honestly**: a per-arm table with means, medians, 95% CIs (bootstrap for steps and tokens, Wilson for completion), the optimal path length per variant, the raw transcripts, failure categories, and the coaching prompt. State "one shop, one task, N runs, model X".
7. **Run Lighthouse Agentic Browsing** on both variants as an objective static score next to the behavioural result.
8. **Optional ablation**: one extra arm that only removes the modals, to separate "overlays" from "semantics".

# A/B testing in the AI-native era: what it means for FlagScope

Research date: 2026-11-27, day 2 of Toggle Wars. This builds on `competing-projects-nov27.md` and `flagsmith-market-competitors.md`.

Method: about 25 WebSearch queries and 3 WebFetch reads of key sources, plus GitHub and npm name checks. Most sources are vendor blogs (Optimizely, Amplitude, Statsig, GrowthBook, PostHog, LaunchDarkly), so treat their numbers as self-reported. Quotes are kept under 15 words.

---

## 1. Where A/B testing is going: trends with evidence

### T1. Variants are now almost free to build, so building is no longer the bottleneck
- **Amplitude, June 2026 (Magida and Kutyn):** "Now that velocity costs nothing, it tells you nothing." They also write "Agents can quickly generate JavaScript to code custom test variations." Their prescription is "trusted results matter more than fast ones." ([Amplitude](https://amplitude.com/en-us/blog/ai-broke-experimentation))
- **PostHog, Mar 2026 ("AI is killing no-code experiments"):** a coding agent turns a brief into a reviewable pull request containing the variant, the flag and the metric wiring. Their line: "the experiment brief becomes the most important artifact." ([PostHog](https://posthog.com/blog/ai-is-killing-no-code-experiments))
- **Optimizely Opal (2026):** agents cover the lifecycle "from ideation through post-test execution". Their self-reported benchmark is about 79% more experiments and win rates up about 9%. A "Personalization Strategist" agent runs campaigns end to end. ([Optimizely AI experimentation](https://www.optimizely.com/insights/blog/ai-experimentation/), [Opal benchmark](https://www.optimizely.com/insights/agentic-ai-experimentation-benchmark/), [Opal June 2026](https://www.optimizely.com/insights/whats-new-in-optimizely-opal-june-4-2026/))
- **Statsig (2025):** customers ship AI-built features behind a 0% gate, then promote them to A/B tests. Statsig expects demand for quantitative optimisation to rise as more code is AI-written. ([Statsig trends](https://statsig.com/blog/experimentation-and-ai-trend))
- **Implication:** the scarce resources are now (a) someone *checking* what a variant actually changes, (b) traffic, and (c) trust in the events.

### T2. Release control for AI-written code is being productised
- **LaunchDarkly Release Autopilot (GA Nov 16, 2026):** it automates "flagging, rollouts, rollbacks, and cleanup" for every change. LaunchDarkly says agents already ship over 20% of its own pull requests straight to production. ([LD blog](https://launchdarkly.com/blog/introducing-release-autopilot/), [SD Times](https://sdtimes.com/release-automation/launchdarkly-introduces-automating-release-safeguards-for-ai-written-code/))
- **AWS, Kiro and LaunchDarkly:** agents "plan, safely ship, and measure experiments". ([AWS blog](https://aws.amazon.com/blogs/devops/automating-the-experimentation-lifecycle-with-kiro-aws-devops-agent-and-launchdarkly/))
- **Implication:** release safety is a crowded space both commercially and in the hackathon. Don't compete there.

### T3. Experimentation is being absorbed by AI labs and observability vendors
- **OpenAI bought Statsig for $1.1B (Sep 2025).** Founder Vijaye Raji became CTO of Applications. ([TechRepublic](https://www.techrepublic.com/article/news-openai-statsig-acquisition/), [Sequoia](https://sequoiacap.com/article/statsig-and-openai-a-new-chapter-for-product-experimentation))
- **Datadog bought Eppo (May 2025) and launched Datadog Experiments (GA Apr 2, 2026).** It is pitched as guardrails "to safely validate AI-driven changes". ([Datadog PR](https://www.datadoghq.com/newsroom/press-releases/datadog-experiments-launches/))
- **GrowthBook** has an MCP server for creating and querying experiments in natural language (on the Claude connector list since Apr 2026), and supports bandits for model variants. ([GrowthBook MCP](https://www.growthbook.io/insights/mcp-enables-experimentation-across-ai-tools))

### T4. LLM prompt and model experiments: evals and A/B tests form a funnel
- **Spotify Engineering, May 2026:** "Evals discard the non-promising candidates before they consume experiment bandwidth." Also: "Without offline-online signal calibration, our evals are opinions, not evidence." ([Spotify](https://engineering.atspotify.com/2026/5/better-experiments-with-llm-evals-a-funnel-not-a-fork))
- **Schultzberg et al. (arXiv 2610.10142):** asks when you can ship on evals alone. If the judge's accuracy differs between arms, the sign of the measured effect can flip. ([arXiv](https://arxiv.org/pdf/2610.10142))
- **Braintrust (Sep 2025)** argues the future is evals. **GrowthBook** and **Optimizely** counter that A/B tests remain the proof standard for non-deterministic features. ([Braintrust](https://www.braintrust.dev/blog/ab-testing-evals), [GrowthBook](https://dev.to/growthbook/ai-evals-vs-ab-testing-why-you-need-both-to-ship-genai-54n7))
- **Products:** PostHog prompt experiments (beta, up to 10 prompt versions, reports cost, latency and eval pass rate); Datadog LLM Observability prompt experimentation; LaunchDarkly Agent Optimization (public beta). ([PostHog](https://posthog.com/docs/experiments/llm-prompt-experiments), [Datadog](https://docs.datadoghq.com/llm_observability/configure/prompt_experimentation/), [LD](https://launchdarkly.com/changelog/agent-optimization-is-now-in-public-beta/))
- **Hackathon overlap:** `vijaygopalbalasa/prompt-releases` already A/B tests an AI support agent's prompts with Flagsmith.

### T5. Bandits and personalisation complement A/B tests rather than replace them
- None of the sources says agents or personalisation replace controlled tests. Optimizely: A/B testing "remains the gold standard" for proving outcomes. GrowthBook: bandits "complement A/B testing rather than replace it". ([Optimizely future](https://www.optimizely.com/insights/blog/the-future-of-experimentation/), [GrowthBook](https://www.growthbook.io/insights/offline-vs-online-evaluation-ai-models-what-actually-matters))
- Elena Verna (June 2026, paywalled): "your 2022 experimentation playbook is obsolete." ([Elena's Growth Scoop](https://www.elenaverna.com/p/the-ai-era-requires-a-different-kind))

### T6. AI agents are now users, and they pollute experiments
- **Imperva 2026:** automated traffic was more than 53% of web traffic in 2025. **HUMAN:** agent-driven traffic grew 7,851% in 2025. Both are vendor figures. ([HUMAN](https://www.humansecurity.com/learn/blog/ai-traffic-growth-2025-key-findings/), [DataDome](https://datadome.co/press/datadome-report-finds-most-organizations-flying-blind-as-agentic-traffic-surges/))
- "AI agents don't respond to visual design changes the way humans do." Agents "may land in both variants". A price-comparing agent looks like a zero-engagement bounce. ([tech-insider](https://tech-insider.org/ai-agents-website-visitors-analytics-conversion/), [Snowplow](https://snowplow.io/blog/agentic-browsing-is-here))
- **Mitigations so far:** IAB bot lists (Optimizely), segmenting agents in analytics, and the Web Bot Auth signing draft, which few agents sign yet. **No experimentation platform has an "agent cohort" built in. This is a gap.**
- **Our own agents are also traffic:** coding agents now check their work in a real browser through Playwright MCP, Claude in Chrome and Kiro ([freeCodeCamp](https://www.freecodecamp.org/news/how-to-make-your-coding-agent-check-its-work-in-the-browser/), [rajiv.com, Jun 2026](https://rajiv.com/blog/2026/06/27/your-coding-agent-should-watch-its-own-work-run/), [Kiro](https://kiro.dev/changelog/web/playwright-and-agent-browser-support/)). On staging or prod, every one of those runs fires `$flag_exposure`.

### T7. Small apps are short of samples
- Vibe-coded apps multiply while traffic per app shrinks. Standard advice: test bigger changes, fewer arms, pool templates, use micro-conversions, and treat Bayesian readouts with care. A 2016 note from Tunguz says A/B testing barely works for early SaaS. ([RevenueCat](https://www.revenuecat.com/blog/growth/testing-strategies-for-low-traffic-apps), [Statsig](https://statsig.com/blog/you-dont-need-large-sample-sizes-ab-tests), [Tunguz](https://www.tomtunguz.com/ab-testing-saas/))
- **Dilution makes it worse.** Counting users who never saw the change shrinks the effect: a 10% lift among exposed users shows as about 1.5% overall (Spotify Confidence). Wayfair had a trigger rate of about 34%, and the full-population readout showed nothing. The triggering chapter in Kohavi, Tang and Xu covers this. ([Spotify dilution](https://confidence.spotify.com/glossary/dilution), [Wayfair](https://www.aboutwayfair.com/careers/tech-blog/when-assigned-isnt-exposed-how-wayfair-uses-trigger-analysis-to-recover-hidden-test-signals), [Cambridge](https://www.cambridge.org/core/books/abs/trustworthy-online-controlled-experiments/triggering-for-improved-sensitivity/DE6D8D3C58A6D75CA990615476EB22AF))
- **Flagsmith-specific:** `getExperimentFlag` fires an exposure when the flag is *evaluated*, not when the variant is *seen* (see `flagsmith-technical-brief.md`). An exposure logged at page load for a button below the fold is dilution baked into the instrumentation.

### T8. Verifying AI-generated changes becomes the job
- Kohavi applies Twyman's law: a 10% lift on a key metric means "stop and investigate". He also says "Getting numbers you can trust is hard." ([Lenny's/Kohavi](https://www.lennysnewsletter.com/p/the-ultimate-guide-to-ab-testing), [Antoine Buteau](https://www.antoinebuteau.com/lessons-from-ronny-kohavi/))
- Amplitude: generic agents lack your data definitions, so verify results before acting on them. Optimizely governance material raises AI-generated content going live without anyone on the team checking it.

---

## 2. Pros, cons and failure modes in this world

| Failure mode | Why AI-native makes it worse | Evidence |
|---|---|---|
| **Peeking / early stopping** | Agents watch dashboards continuously and can "ship the winner" automatically | Sequential testing exists as a mitigation (GrowthBook, Statsig) |
| **SRM** | More hand-rolled, agent-written instrumentation means more broken assignment | About 6% of Microsoft experiments have SRM, about 10% of LinkedIn's triggered tests ([MSR](https://www.microsoft.com/en-us/research/articles/diagnosing-sample-ratio-mismatch-in-a-b-testing/)) |
| **Silent instrumentation failure** | Variant code and event code are written by different prompts; renamed events, wrong identity, no flush | Amplitude: no exposures for fallback variants. Firebase "winner reported as no difference" ([Amplitude](https://www.amplitude.com/docs/feature-experiment/workflow/experiment-troubleshoot), [Bruin](https://getbruin.com/blog/reliable-firebase-ab-tests/)). Flagsmith js-client#445: events lost on pagehide |
| **Dilution / over-exposure** | Exposure-at-evaluation SDK patterns plus long scrolling AI-built pages | Spotify and Wayfair trigger analysis |
| **Novelty / primacy** | Variants churn faster, so tests are shorter and novelty dominates | Kohavi; Dmitriev "dirty dozen" ([KDD 2017](https://blog.acolyer.org/2017/09/25/a-dirty-dozen-twelve-common-metric-interpretation-pitfalls-in-online-controlled-experiments/)) |
| **Low traffic** | Many tiny vibe-coded apps; more arms spread the same traffic thinner | Section T7 |
| **Bots and agents as traffic** | More than half of traffic is automated; agents don't respond to design | Section T6 |
| **Unintended diff (blast radius)** | An agent asked to "make the CTA green" also edits the footer, the copy or the a11y attributes | Kohavi: surprising effects are usually bugs |
| **Metric gaming / dark patterns** | Optimisers, whether agents or bandits, find manipulative wins. FTC precedent: Credit Karma kept a false "pre-approved" claim because the A/B test showed more clicks | [FTC 2022 report](https://www.ftc.gov/system/files/ftc_gov/pdf/P214800%20Dark%20Patterns%20Report%209.14.2022%20-%20FINAL.pdf); Amazon's $2.5B Prime settlement (2025); CCPA and CPA restrict dark patterns |
| **Accessibility regressions** | An AI-styled variant can win on clicks while failing contrast or labels | (no specific study found; common sense) |
| **Cost** | Warehouse, analytics and LLM eval costs per arm | Datadog is pitching warehouse-native as the answer |
| **Speed vs rigor** | "Velocity costs nothing" | Amplitude |

**Pros that still hold:** a controlled test is the only causal proof for non-deterministic LLM features. Flags give a kill switch. Evals feed experiments, and experiments recalibrate evals (Spotify).

---

## 3. Where a browser-side tool fits: personas and moments

The browser tab is the only place where four things are visible at once: the variant that was assigned, what was actually rendered, what the user or agent actually *saw*, and which events left the page. Server dashboards see only the last of these, after a 10-second flush and a warehouse delay.

| # | Persona | Moment | Pain (frequency × severity) |
|---|---|---|---|
| 1 | **QA engineer** | "Show me variant B on staging and don't count me" | Very frequent, high. Partly covered by the toolbar and X-Ray |
| 2 | **AI coding agent** (Claude Code, Cursor, Kiro with Playwright MCP or Claude in Chrome) | It just generated variant B and needs to prove B renders, fires the exposure and fires the conversion, without polluting prod | **Rising fast. No tool gives the agent a machine-readable verdict.** High |
| 3 | **CI (Playwright)** | Every pull request: render each variant, assert the event contract | Frequent. flagshots does screenshots only |
| 4 | **PM or designer reviewing an AI-generated variant** | "What exactly did the agent change?" | **Very frequent in the AI era, high.** Today it means two tabs and squinting |
| 5 | **Growth or analyst** | "Why is my effect tiny?" (dilution, unseen exposures) | Medium frequency, high (wrong decisions) |
| 6 | **Support agent** | "The customer says the button is missing. Which variant are they in?" | Medium. "View as" exists in the toolbar |
| 7 | **Accessibility reviewer / legal** | "Does variant B break WCAG or add a dark pattern?" | Lower frequency, very high severity (lawsuits, FTC) |
| 8 | **Sales engineer** | Demo a specific variant to a prospect without skewing results | Low frequency, medium |
| 9 | **Engineer debugging events** | "Did the conversion go to the right host and identity?" | Medium, high. Covered by our current event stream |

**Worst and most frequent pains for a browser tool:**
1. Reviewing what an AI-made variant actually changed (#4, #2).
2. Proof of correct instrumentation as it runs (#2, #3, #9).
3. Agent and QA traffic polluting results (#1, #2).
4. Exposures that are logged but never seen (#5).

Nobody in the hackathon covers (1) or (4) in a browser.

---

## 4. Five single-focus product ideas, ranked

Each one reuses FlagScope's existing hooks (SDK traffic interception, force-variant, event hold-back), so it is a refocus rather than a rewrite.

### Rank 1: **Variant Diff Lens**: "see exactly what variant B changes, on the live page"
- **Pitch:** Hold a key on any Flagsmith page and the extension highlights, in place, every element whose text, style, layout or attributes differ between control and the variant. Unexpected changes outside the flag's intended area get a red "unintended" badge.
- **Aha:** A PM asks the agent to "make the CTA green". The lens lights up the CTA *and* a changed price string in the footer that nobody asked for.
- **Why now:** Variants are agent-written (T1, T8). The human job is verification, and Kohavi says surprising effects are usually bugs. It also gives designers and PMs a way to review without reading code.
- **Feasibility (2 days):** About 70% feasible.
  - Reuse force-variant: load the same URL in a hidden same-origin iframe with the other variant forced, and hold events back in the iframe.
  - Walk both DOMs. Match nodes by path, text and role, then diff `textContent`, a computed-style subset and bounding boxes.
  - Draw overlay boxes. A "Copy diff as Markdown or JSON" export lets agents consume it.
- **Demo (60 s):** Toggle the lens, watch green and red boxes appear, open the "unintended: footer price" card, export JSON.
- **Risks:**
  - Dynamic content (timestamps, carousels) causes noise. Mitigate with a mask list and a "settle" delay.
  - SPAs with client routing may reorder nodes.
  - Distinct from flagshots, which posts PR screenshots. This is live, structural and in place.

### Rank 2: **Seen-It**: "exposure logged ≠ variant seen"
- **Pitch:** For every `$flag_exposure`, the extension checks whether the variant's element was actually visible on screen (viewport, opacity, size, time on screen). It shows a dilution meter: "62% of your exposures this session were never seen."
- **Aha:** Exposure fires at page load, the experiment button sits below the fold, the tester never scrolls, and the badge turns red with "exposed, never seen". The tool then suggests moving to deferred `trackExposureEvent` on IntersectionObserver, with a code snippet.
- **Why now:** Small apps can't afford dilution (T7: a 10% lift shows as about 1.5%). Flagsmith's SDK records exposure at evaluation. This is trigger analysis (Kohavi ch. 20) made visible.
- **Feasibility (2 days):** About 80% feasible.
  - Bind flag to element: either click-to-pick, or auto-bind through the Rank-1 diff (the elements that differ are the flag's footprint).
  - Run an IntersectionObserver in the MAIN world and correlate with the intercepted exposure timestamps.
  - Generate the code fix.
- **Demo (60 s):** Load the page. The exposure pill shows "logged, unseen". Scroll down and it flips to "seen after 4.2 s". The overlay shows the dilution estimate and the fix snippet.
- **Risks:**
  - It's a per-session signal, not population-level. Be honest and call it "instrumentation smell".
  - The tool needs the flag-to-element mapping.
  - Doctor-adjacent, but no doctor in the field checks visibility.

### Rank 3: **Not-a-Human Stamp**: "keep agent traffic out of your experiments"
- **Pitch:** A tiny snippet, plus an extension mode, that detects automated or agent sessions (`navigator.webdriver`, CDP and Playwright markers, known agent user agents, Web Bot Auth headers, Claude in Chrome / Operator / Comet) and sets a Flagsmith trait `actor=agent`. A Flagsmith segment then excludes agents from the experiment, or routes them to an "agent arm".
- **Aha:** Run a Playwright or Claude in Chrome agent through the pricing page 50 times. Without the stamp, the experiment results move. With it, the agent is excluded, the results don't move, and the panel shows "50 agent sessions excluded".
- **Why now:** More than half of traffic is automated, agent traffic grew roughly 79× in 2025, and our own coding agents verify on staging (T6). No platform has an agent cohort. It also enables the inverse, *experimentation for agents as users* ("which page variant do shopping agents convert on?").
- **Feasibility (2 days):** About 75% feasible. The detection heuristics are well known. The work is wiring them into Flagsmith identity traits, segments and an override, a demo with a Playwright script, and an extension badge showing "this tab is classified as agent" with a "simulate agent" toggle.
- **Risks:**
  - Detection is an arms race, and stealth agents evade it. Frame it as "cooperative agents and your own agents" first.
  - The value lives partly outside the extension, in the snippet.
  - Overlaps the QA hold-back idea, but the agent framing is new.

### Rank 4: **Variant Conscience**: an a11y and dark-pattern diff per variant
- **Pitch:** Click once to run axe-core plus a dark-pattern heuristic pack (confirmshaming copy, pre-checked boxes, fake urgency or countdowns, hidden costs, low-contrast decline buttons) on control and on each forced variant. Only the *regressions* that variant B introduces are shown.
- **Aha:** "Variant B wins on clicks, and it also drops 'No thanks' contrast to 2.1:1 and adds a fake 10-minute timer." Each finding comes with WCAG and FTC references.
- **Why now:** Optimisers find manipulative wins (FTC's Credit Karma case, Amazon's $2.5B settlement, state dark-pattern laws). AI-generated styling often breaks a11y. "Should we ship this variant?" needs an ethics gate as well as a stats gate.
- **Feasibility (2 days):** About 80% feasible. axe-core is MIT-licensed and bundles into an extension. Force-variant already exists. The heuristics are regex plus DOM rules, with no LLM needed.
- **Risks:**
  - The heuristics will have false positives.
  - Judges may see it as an "axe wrapper". The diff-per-variant framing is the novelty.
  - It's less tied to Flagsmith *Experimentation* data unless results are tagged (e.g. "winning variant has 2 a11y regressions").

### Rank 5: **Blind Taste Test**: an in-browser pre-launch eval for prompt and model variants
- **Pitch:** On an app whose LLM prompt or model is behind a Flagsmith multivariate flag, the extension forces each variant, replays the same user input, shows the responses side by side with the labels *hidden*, and lets the PM pick the better one. It produces a mini offline-eval scorecard before the online test starts, and holds back all `$flag_exposure` events during the session.
- **Aha:** The PM blind-prefers variant C 4 out of 5 times and drops variant B before it costs any experiment traffic. This is Spotify's "funnel, not fork", done in a tab.
- **Why now:** LLM features are the main thing being A/B tested (T4). Evals filter, and experiments confirm.
- **Feasibility (2 days):** About 60% feasible. It needs a demo app with an LLM endpoint behind a flag. Replaying requests means intercepting and re-issuing fetch with a forced identity or variant. Making the UI blind is easy.
- **Risks:**
  - Narrow audience, since only apps with LLM features apply.
  - `prompt-releases` already exists in the field (server-side, not blind or in-browser).
  - LLM cost and latency during the demo.

**Honourable mention: Variant Receipt for coding agents.** A Playwright fixture or extension-native API that returns a JSON "receipt": rendered variant, exposure fired with key X, conversion fired under the same identity, events held back. A coding agent attaches it to its PR. This is high value for persona #2, but it sits close to the crowded doctor and preflight cluster. It works best as the *export format* of Ranks 1 and 2.

**Strategic note:** Ranks 1 and 2 compose. The diff finds the flag's footprint, and that footprint powers "seen-it". A single headline such as "FlagScope shows what a variant changes and whether anyone saw it" stays one-thing-well while reusing the whole current build. The current "doctor" and event stream sit in an increasingly crowded space (about 22 doctors), so demote them to supporting features.

---

## 5. Name check: "FlagScope"

| Where | Finding | Severity |
|---|---|---|
| GitHub | **`abhi-0404/flagscope`**, created Nov 26, 2026. **A Toggle Wars Track 3 entry**: "FlagScope: self-hosted Flagsmith Experimentation inside the Grafana you already run". Grafana data source plus Experiment Room dashboard with SRM. Same hackathon, same sponsor, same word. The same author also built `lintmus` | **Severe. Judges will confuse the two** |
| GitHub | **`flagscope/flagscope`**, an org named `flagscope`, created Nov 26 18:50Z, README is just "# test", pushed Nov 27 07:42Z, no contributors listed. Not owned by the current gh user (`Fahad-Dezloper`). Possibly another team reserving the name | High (namespace taken) |
| GitHub | "flag scope" otherwise only matches scope-creep tools (unrelated) | Low |
| npm | `flagscope` is unpublished (404). `npm search flagscope` finds nothing | Free |
| Chrome Web Store | No "FlagScope" listing found. Similar items: Feature Flag Scanner, Feature Flags Devtools, FeaturePeep | Free |
| Web | V8's C++ test helper `FlagScope` (flag-utils.h) and Google Cloud SQL's `SqlFlagScope` enum, both developer-facing. Plus SEO-spam "Guide to Flag Scope" pages | Medium (search noise) |
| Previous name "Flaglens" | Three collisions, including Pranav's strong VS Code FlagLens (see `competing-projects-nov27.md` §5c) | Severe |

**Recommendation: don't use FlagScope.** Quick availability checks (GitHub repo-search hits / npm):
- **flagsight**: 0 / free
- **exposcope**: 0 / free
- **flagtwin**: 0 / free
- **abtwin**: 0 / free
- **variantdiff**: 1 / free
- **flagprism**: 1 / free
- **splitsight**: 3 / free

These were not checked on the Chrome Web Store or the wider web. If you pick Rank 1 + 2, **"Flagsight"** fits: it covers *what changed* and *who saw it*.

---

## Sources
- Amplitude, "AI broke your experimentation program" (Jun 2026): https://amplitude.com/en-us/blog/ai-broke-experimentation
- PostHog, "AI is killing no-code experiments" (Mar 2026): https://posthog.com/blog/ai-is-killing-no-code-experiments
- PostHog prompt experiments: https://posthog.com/docs/experiments/llm-prompt-experiments
- Optimizely AI experimentation: https://www.optimizely.com/insights/blog/ai-experimentation/
- Optimizely future of experimentation: https://www.optimizely.com/insights/blog/the-future-of-experimentation/
- Optimizely agentic benchmark: https://www.optimizely.com/insights/agentic-ai-experimentation-benchmark/
- Optimizely Opal June 2026: https://www.optimizely.com/insights/whats-new-in-optimizely-opal-june-4-2026/
- Kameleoon, do you need experimentation tools when AI writes code: https://www.kameleoon.com/blog/do-you-need-experimentation-tools-when-ai-can-write-code
- LaunchDarkly Release Autopilot: https://launchdarkly.com/blog/introducing-release-autopilot/ ; SD Times: https://sdtimes.com/release-automation/launchdarkly-introduces-automating-release-safeguards-for-ai-written-code/
- LaunchDarkly Agent Optimization: https://launchdarkly.com/changelog/agent-optimization-is-now-in-public-beta/
- AWS, Kiro + LaunchDarkly: https://aws.amazon.com/blogs/devops/automating-the-experimentation-lifecycle-with-kiro-aws-devops-agent-and-launchdarkly/
- OpenAI acquires Statsig: https://www.techrepublic.com/article/news-openai-statsig-acquisition/ ; https://sequoiacap.com/article/statsig-and-openai-a-new-chapter-for-product-experimentation
- Statsig 4 AI trends: https://statsig.com/blog/experimentation-and-ai-trend
- Datadog Experiments launch: https://www.datadoghq.com/newsroom/press-releases/datadog-experiments-launches/ ; Eppo acquisition: https://www.datadoghq.com/about/latest-news/press-releases/datadog-acquires-eppo-to-expand-its-ai/
- Datadog prompt experimentation: https://docs.datadoghq.com/llm_observability/configure/prompt_experimentation/
- GrowthBook MCP: https://www.growthbook.io/insights/mcp-enables-experimentation-across-ai-tools ; offline vs online: https://www.growthbook.io/insights/offline-vs-online-evaluation-ai-models-what-actually-matters ; evals vs AB: https://dev.to/growthbook/ai-evals-vs-ab-testing-why-you-need-both-to-ship-genai-54n7
- Spotify, LLM evals funnel (May 2026): https://engineering.atspotify.com/2026/5/better-experiments-with-llm-evals-a-funnel-not-a-fork
- Schultzberg et al., trial-level surrogacy: https://arxiv.org/pdf/2610.10142
- Braintrust, A/B testing can't keep up: https://www.braintrust.dev/blog/ab-testing-evals
- Elena Verna (Jun 2026): https://www.elenaverna.com/p/the-ai-era-requires-a-different-kind
- HUMAN AI traffic 2025: https://www.humansecurity.com/learn/blog/ai-traffic-growth-2025-key-findings/ ; DataDome: https://datadome.co/press/datadome-report-finds-most-organizations-flying-blind-as-agentic-traffic-surges/
- Snowplow agentic browsing: https://snowplow.io/blog/agentic-browsing-is-here ; tech-insider: https://tech-insider.org/ai-agents-website-visitors-analytics-conversion/
- Coding agents verifying in browser: https://www.freecodecamp.org/news/how-to-make-your-coding-agent-check-its-work-in-the-browser/ ; https://rajiv.com/blog/2026/06/27/your-coding-agent-should-watch-its-own-work-run/ ; https://kiro.dev/changelog/web/playwright-and-agent-browser-support/
- Microsoft SRM: https://www.microsoft.com/en-us/research/articles/diagnosing-sample-ratio-mismatch-in-a-b-testing/
- Dirty dozen metric pitfalls: https://blog.acolyer.org/2017/09/25/a-dirty-dozen-twelve-common-metric-interpretation-pitfalls-in-online-controlled-experiments/
- Kohavi on Lenny's: https://www.lennysnewsletter.com/p/the-ultimate-guide-to-ab-testing ; lessons: https://www.antoinebuteau.com/lessons-from-ronny-kohavi/
- Triggering/dilution: https://confidence.spotify.com/glossary/dilution ; https://www.aboutwayfair.com/careers/tech-blog/when-assigned-isnt-exposed-how-wayfair-uses-trigger-analysis-to-recover-hidden-test-signals ; https://www.cambridge.org/core/books/abs/trustworthy-online-controlled-experiments/triggering-for-improved-sensitivity/DE6D8D3C58A6D75CA990615476EB22AF
- Instrumentation failures: https://www.amplitude.com/docs/feature-experiment/workflow/experiment-troubleshoot ; https://getbruin.com/blog/reliable-firebase-ab-tests/ ; https://atticusli.com/blog/posts/instrumentation-problem-when-tracking-is-the-bug/
- Low traffic: https://www.revenuecat.com/blog/growth/testing-strategies-for-low-traffic-apps ; https://statsig.com/blog/you-dont-need-large-sample-sizes-ab-tests ; https://www.tomtunguz.com/ab-testing-saas/
- Dark patterns: FTC 2022 report https://www.ftc.gov/system/files/ftc_gov/pdf/P214800%20Dark%20Patterns%20Report%209.14.2022%20-%20FINAL.pdf ; Reed Smith https://www.reedsmith.com/articles/dark-patterns-lead-to-enforcement-spotlight-key-compliance-steps-for-businesses/
- Name check: https://github.com/abhi-0404/flagscope ; https://github.com/flagscope/flagscope ; V8 flag-utils.h https://cobalt.googlesource.com/cobalt/+/master%5E/v8/test/common/flag-utils.h

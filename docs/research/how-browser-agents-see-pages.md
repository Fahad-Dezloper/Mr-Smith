# How production browser agents perceive and act on web pages (Nov 2026)

Research date: 2026-11-27. Goal: make the agent-ab runner's test agents see and act on the shop the way real browser agents do.

Method: (a) read the source of the open-source harnesses at their current `main` (Playwright `injected/src/ariaSnapshot*.ts`, Playwright MCP, browser-use 1.0.9 and 0.13.14, Stagehand, Skyvern, Nanobrowser), plus the shipped JS bundle of the **Claude in Chrome** extension (v1.0.109, `assets/accessibility-tree.js`), which is installed on this machine; (b) ran **one probe page** (`scratchpad/probe/index.html`: native button, onclick div, addEventListener-only div, cursor:pointer-only div, "card" div, role=button div, icon-only `<span aria-label>`, wrapped-label checkbox, custom dropdown, CSS hover menu, shadow-DOM button, iframe, below-the-fold button, full-screen cookie overlay) through three harnesses: our `SNAPSHOT_JS`, Playwright's `aria_snapshot(mode="ai")` (the same code Playwright MCP's `browser_snapshot` calls), and Claude in Chrome's own `__generateAccessibilityTree`; (c) measured `navigator.webdriver`/UA under each launch style; (d) official docs for closed products.

Confidence labels: **[src]** = read the code, **[run]** = measured, **[doc]** = official docs, **[2nd]** = secondary or vendor reporting.

---

## 1. Comparison table

| Agent | Observation | Element refs | Actions | Where it runs / identification |
|---|---|---|---|---|
| **Claude computer use** (`computer_toolset_20260801`) [doc] | Screenshots only (≤2576px long edge on new models). No DOM. | none; pixel coordinates | 17 members: `screenshot`, `zoom`, `left/right/middle/double/triple_click`, `left_click_drag`, `mouse_move`, `left_mouse_down/up`, `scroll`, `type`, `key`, `hold_key`, `wait`, `cursor_position` | Wherever you run it (reference: Docker + Xvfb + Firefox). Nothing to identify it |
| **Claude browser use tool** (`browser_toolset_20260801`, API) [doc] | Hybrid: `read_page` (a11y-style tree, `filter` = interactive / visible / all), `find` (natural language → ≤20 refs), `get_page_text`, `screenshot`/`zoom` | `[ref_N]`; target = `{type:"ref"}` or `{type:"coordinate"}` | 27 members: clicks, `hover`, `scroll_to`, `form_input`, `file_upload`, `type`, `key`, tabs… | Client-side; your executor decides |
| **Claude in Chrome** extension [src][doc][2nd] | Same toolset: `read_page`/`find`/`get_page_text` + screenshots. Tree comes from a **custom DOM walk** (`__generateAccessibilityTree`), not Chrome's AX tree | `ref_N` kept in `window.__claudeElementMap` (WeakRefs) | CDP through `chrome.debugger` (`Input.dispatchMouseEvent`, so events are trusted), `form_input` sets values directly, JS eval | **The user's real Chrome**, real cookies, normal UA, `webdriver=false`. Injects `#claude-agent-stop-container` / `claude-agent-animation-styles` DOM nodes while it drives the tab (CHEQ) |
| **Anthropic hosted browsers** (e.g. Claude Duet) [doc] | (browser toolset) | — | — | UA = Chrome + **`Claude-Agent/1.0`** token; IPs at `claude.com/.well-known/sail` |
| **Claude-User / ClaudeBot** [doc] | Plain HTTP fetch, no JS | — | — | `Claude-User` UA (fetches pages for chat; not a browser) |
| **Claude Code + Playwright MCP** [src][run] | `browser_snapshot` = Playwright aria snapshot in **`mode:'ai'`** (YAML). Screenshots only on request (`--caps=vision` adds coordinate tools) | `[ref=e12]`, iframes `f1e3` | `browser_click/type/fill_form/select_option/hover/drag/press_key/handle_dialog/evaluate/run_code_unsafe…`; every action returns a fresh snapshot | Local, **headed by default** (headless only on Linux without DISPLAY), Chrome channel, persistent profile. Adds `--disable-blink-features=AutomationControlled` → **`webdriver=false`** [run] |
| **OpenAI Operator / CUA → ChatGPT agent** [doc] | CUA: screenshots + mouse/keyboard ("raw pixels"). ChatGPT agent (Jul 2025) adds a text browser + terminal on a cloud VM | coordinates | `click(x,y)`, `double_click`, `drag`, `move`, `scroll`, `keypress`, `type`, `wait`, `screenshot` | **Cloud VM**. UA looks like normal Chrome; requests signed with **Web Bot Auth** (RFC 9421) `Signature-Agent: "https://chatgpt.com"`, keys at `chatgpt.com/.well-known/http-message-signatures-directory` |
| **OpenAI BrowserToolset** (Agents SDK) [doc] | `read_page` → `{text: body.innerText, elements:[{ref, role, label}]}`; your driver builds it | driver-defined | `read_page`, `click`, `type`, tabs | Your browser |
| **ChatGPT Atlas agent mode** [2nd] | Not documented (CUA lineage, so screenshots probably play a big part) | — | — | **The user's own Atlas (Chromium) browser**; UA is ordinary Chrome on macOS; HUMAN says agent and human traffic look the same. No signature documented |
| **Gemini computer use** [doc] | Screenshot + current URL | **0–999 normalized grid** | `click`, `double/triple/middle/right_click`, `move`, `drag_and_drop`, `scroll`, `type`, `press_key`, `hotkey`, `key_down/up`, `navigate`, `go_back/forward`, `wait`, `take_screenshot`; `safety_decision: require_confirmation` | Your Playwright/Browserbase |
| **Project Mariner** [doc] | "pixels and web elements" (screen + DOM), active tab only | — | — | User's Chrome via extension; **shut down May 2026** [2nd] |
| **Chrome auto browse** (Gemini 3, Jan 2026) [doc] | Not published | — | click/scroll/type; pauses for purchases | **User's local Chrome** or a remote cloud browser. No published UA token |
| **Microsoft Copilot Mode / Actions in Edge** [doc] | **Screenshots** of the page ("CUA models") | coordinates | select, scroll, type | User's Edge; curated site list by default; no published UA token |
| **Perplexity Comet** [2nd] | Self-reports a11y tree + DOM; also screenshots | — | — | User's Comet (Chromium); hidden internal extension; UA = Chrome |
| **Opera Neon "Do"** [2nd] | DOM tree + layout data, "not pixels" | — | — | Local in the user's Neon browser |
| **Dia** | No primary technical source found | — | — | User's browser |
| **browser-use 1.0** (Nov 2026) [src] | Agent writes Python in a REPL. "Ultrafast" `bu.state()` = **Chrome CDP `Accessibility.getFullAXTree`** filtered to ARIA control roles; plus `screenshot()`, `js()` | `[backendNodeId] role "name" = value states` | `bu.click(id)`, `bu.type(id,…)`, `click_at_xy`, `scroll`, raw CDP | Default **Browser Use Cloud** browser; local: CDP-launched Chrome, no automation flag → `webdriver=false` |
| **browser-use 0.x** (≤0.13, still very common) [src] | Serialized DOM tree + **screenshot (vision on by default)** | `[index]<tag attrs>`, `*[` marks new elements | click(index), input, select_dropdown, scroll, send_keys… | Local Playwright/CDP; `--disable-blink-features=AutomationControlled`, drops `--enable-automation` |
| **Stagehand v3** [src] | CDP AX tree "outline", generic/none roles replaced by the tag name, scrollables marked | `[frameOrdinal-backendNodeId]` | `act("…")` / `observe()` → LLM picks an id → CDP action | Local or Browserbase; CDP launch |
| **Skyvern** [src] | Screenshot (with element boxes) + JSON element tree | injected `unique_id` attr | click/input/select/upload… | Playwright with AutomationControlled disabled |
| **Nanobrowser (2026 rewrite)** [src] | AX tree + DOMSnapshot layout pass "to find what the AX tree leaves out (a clickable div is a nameless generic)": click listener or root `cursor:pointer` | per-document refs | CDP via `chrome.debugger` | User's Chrome extension |
| Agent-E / AgentQL / LaVague | DOM distillation with `mmid` (Agent-E); query language over a11y/DOM (AgentQL); HTML chunk retrieval → generated Selenium code (LaVague) | — | — | Not re-checked for 2026; small market share |

---

## 2. What counts as "interactive", and how names are computed (verified against source)

### 2a. Playwright MCP `browser_snapshot` (Playwright `ariaSnapshot.ts`, `mode:'ai'`) [src][run]
- Walks the DOM **including open shadow roots and `<slot>`s** and **same-origin and cross-origin iframes** (refs `f1e2`).
- Role = ARIA role (explicit or implicit). In AI mode, elements with no role become `generic`, **except** an inline generic whose only child is text: it is dropped. In practice an icon-only `<span aria-label="Close">×</span>` becomes bare `text: ×` with no ref.
- Visibility = `ariaOrVisible`. **A ref is given to every node that has a visible box and does not have `pointer-events:none`**, generics included. So every visible div gets a ref, but only the topmost click-target root is annotated **`[cursor=pointer]`**. That annotation is the only hint that a div is clickable. JS listeners are invisible to it.
- The distiller unwraps single-child generic wrappers. Their refs can end up on the wrapper (for example `generic [ref=e14]: Choose shipping ▾` without `[cursor=pointer]`).
- Name = W3C accname (`aria-labelledby` > `aria-label` > `<label>` > content > `title`/`placeholder`). Placeholder is shown separately, as `/placeholder:`.
- States: `[checked] [disabled] [expanded] [pressed] [selected] [level=N] [active]`. Links show `/url`.
- **Occlusion is ignored**: elements under a modal overlay keep their refs. A click then fails inside Playwright with "...intercepts pointer events" or a timeout, and the model has to work out what happened.
- Also shows: headings, paragraphs, all text, below-the-fold content (no viewport filter).

### 2b. Claude in Chrome `read_page` (extension v1.0.109, `accessibility-tree.js`) [src][run]
- `filter:"interactive"` keeps only: `a, button, input, select, textarea, details, summary`, **or** an `onclick` *attribute*, **or** a `tabindex` attribute, **or** `role=button|link`, **or** `contenteditable=true`. **`cursor:pointer` is NOT a signal and `addEventListener` listeners are invisible.**
- In every non-"all" mode it **drops elements outside the viewport** and hidden ones (`display`, `visibility`, `opacity:0`, zero size, `aria-hidden`).
- **Does not descend into shadow roots** (walks `e.children`) and starts at `document.body`. The probe's shadow-DOM button was missing in every mode. Iframe content was missing as well (unless the extension injects into the frame separately).
- Role = first token of `role` attr, else a small tag map (`a→link`, `select→combobox`, `li→listitem`, `label→label`…), else `generic`.
- Name order: `aria-label` → `placeholder` → `title` → `alt` → `label[for=id]` text → input value → *direct* text nodes only (for others, ≥3 chars, ≤100). Consequences seen on the probe: a checkbox wrapped in `<label>` is named **"on"** (its value), and an email field is named by its placeholder.
- Output line: `<indent>role "name" [ref_N] href="…" type="…" placeholder="…"`. Selects list their options.
- The model also takes screenshots and can click coordinates, so a missing ref slows it down rather than blocking it.

### 2c. browser-use 0.x `ClickableElementDetector.is_interactive` [src]
Interactive if any of: a JS **click listener detected via CDP** (React/Vue/Angular handlers included); an iframe larger than 100×100; a label/span wrapping a form control; a class/id/data-* containing `search, magnify, glass, lookup, find, query`; AX props `focusable/editable/settable/checked/expanded/pressed/selected/required/autocomplete/keyshortcuts`; tags `button input select textarea a details summary option optgroup`; attributes `onclick onmousedown onmouseup onkeydown onkeyup tabindex`; one of ~16 interactive roles; an icon-sized (10–50px) element with class/role/aria-label/data-action; **finally `cursor:pointer`**. Paint-order filtering removes elements covered by others, so **an overlay hides what is under it**. Shadow DOM (open and closed) is included, iframes are listed as `|IFRAME|`, and there are scroll hints ("…N more elements below"). Screenshot on by default.

### 2d. browser-use 1.0 `bu.state()` [src]
Only nodes from Chrome's computed AX tree whose role is in `CONTROLS` (`button link textbox searchbox combobox listbox option checkbox radio switch slider spinbutton tab menuitem* treeitem`), or focusable nodes that have a name or value. **A `cursor:pointer` div with no role or tabindex is printed only as text, with no id.** The agent then has to use `js()` or `screenshot()` + `click_at_xy`. Same-origin iframes are walked; cross-origin ones go through CDP targets. If a dialog's buttons are cut off, the last fifth of the output is kept. The agent is told to set native `<select>` values via JS.

### 2e. Stagehand [src]
Every AX node with a DOM backend id gets `[frame-backendId]`. Generic nodes are kept if they have children or a name, and are relabelled with their tag (`div`). No click/cursor hint, so the LLM guesses from text.

---

## 3. The probe page through three harnesses [run]

| Probe element | **Ours (`SNAPSHOT_JS`)** | **Playwright MCP (ai)** | **Claude in Chrome `interactive`** |
|---|---|---|---|
| native `<button>` | yes | yes, as button | yes, as button |
| div `cursor:pointer` + `onclick` attr | yes, as div | yes, as generic `[cursor=pointer]` | yes, as generic (via onclick attr) |
| div with addEventListener only | no | ref, no hint | no |
| div `cursor:pointer` only | yes | yes: `[cursor=pointer]` | no |
| "card" div (pointer) with spans inside | yes: "Card Pay now icon" | yes: `[cursor=pointer]` | no |
| `role=button tabindex=0` div | yes, as div | yes, as button | yes, as button |
| icon `<span aria-label="Close banner">×` (pointer) | yes: "Close banner" | no (bare text "×") | no |
| wrapped checkbox | yes: "Accept terms" | yes: "Accept terms" | yes, but named **"on"** |
| custom dropdown trigger (pointer div) | yes | ref, hint lost by unwrapping | yes (onclick attr) |
| CSS-hover menu | trigger only | trigger only | no |
| shadow-DOM button | **no** | yes | **no** |
| iframe button | **no** | yes (`f1e2`) | no |
| below-the-fold button | yes | yes | no (viewport filter) |
| elements under the cookie overlay | listed as clickable | listed | listed |
| kind/role vocabulary | HTML tag (`div`, `span`) | ARIA role | ARIA-ish role |
| page text | 25 h1/p/li snippets | full text tree | none in interactive mode (separate `get_page_text`) |

---

## 4. Passive detection: what each agent exposes [run][doc]

| Launch style | `navigator.webdriver` | UA |
|---|---|---|
| Plain `playwright.chromium.launch(headless=True)` (**our runner**) | **true** | **`HeadlessChrome/…`**, 0 plugins |
| Plain Playwright headed | **true** | Chrome |
| Playwright MCP (adds `--disable-blink-features=AutomationControlled`), headless | false | `HeadlessChrome` |
| Playwright MCP headed (default on macOS/Windows) | false | Chrome |
| CDP-launched Chrome (browser-use 1.0 local, Stagehand), headed / `--headless=new` | false | Chrome / `HeadlessChrome` |
| browser-use 0.x, Skyvern | false (flag disabled) | Chrome unless headless |
| Claude in Chrome, Atlas, Comet, Chrome auto browse, Edge Copilot, Neon | false (real browser) | the user's real Chrome/Edge UA |
| ChatGPT agent (cloud) | (Chrome) | Chrome UA + **`Signature-Agent: "https://chatgpt.com"`** + RFC 9421 signature |
| Anthropic hosted browser | — | Chrome UA + **`Claude-Agent/1.0`** |
| Browser Use Cloud / Browserbase | stealth-patched | Chrome UA, residential proxy |

---

## Sources
- Playwright aria snapshot source: https://github.com/microsoft/playwright/blob/main/packages/injected/src/ariaSnapshot.ts and `ariaSnapshotDistiller.ts`, `packages/isomorphic/ariaSnapshot.ts`, `packages/playwright-core/src/tools/mcp/config.ts` (AutomationControlled, headless default)
- Playwright MCP README (tools, `--caps=vision`, headed default): https://github.com/microsoft/playwright-mcp
- browser-use 1.0 (`browser_use/ax.py`, `agent/prompt.py`, `browser/local.py`, `MIGRATING.md`): https://github.com/browser-use/browser-use ; 0.x detector: https://github.com/browser-use/browser-use/blob/0.13.14/browser_use/dom/serializer/clickable_elements.py and `browser/profile.py`
- Stagehand a11y snapshot: https://github.com/browserbase/stagehand (`packages/extension/understudy/a11y/snapshot/a11yTree.ts`)
- Skyvern `domUtils.js` `isInteractable`, `browser_factory.py`: https://github.com/Skyvern-AI/skyvern
- Nanobrowser rewrite (`src/browser-control/core/perception/layout.ts`, AGENTS.md): https://github.com/nanobrowser/nanobrowser
- Claude in Chrome extension bundle v1.0.109 `assets/accessibility-tree.js` (local install, id `fcoeoabgfenejglbffodgkkbkcdhcgfn`)
- Claude computer use tool: https://platform.claude.com/docs/en/agents-and-tools/tool-use/computer-use-tool
- Claude browser use tool: https://platform.claude.com/docs/en/agents-and-tools/tool-use/browser-use-tool
- Anthropic hosted-browser identification (Claude-Agent token): https://support.claude.com/en/articles/18234133
- CHEQ, "The Cyborg Session" (Claude in Chrome detection, Feb 2026): https://cheq.ai/blog/the-cyborg-session-reversing-detecting-claude-ai-agent-chrome-extension/
- OpenAI bots (ChatGPT-User etc.): https://developers.openai.com/api/docs/bots ; ChatGPT agent allowlisting / Web Bot Auth: https://help.openai.com/en/articles/11845367-chatgpt-agent-allowlisting ; Simon Willison: https://simonwillison.net/2025/Aug/4/chatgpt-agents-user-agent/ ; Cloudflare Radar: https://radar.cloudflare.com/bots/directory/chatgpt-agent
- OpenAI computer use guide (CUA actions, BrowserToolset): https://developers.openai.com/api/docs/guides/tools-computer-use ; ChatGPT agent launch: https://openai.com/index/introducing-chatgpt-agent/
- Atlas detection: https://www.humansecurity.com/ai-agent/chatgpt-atlas/ ; Comet: https://www.humansecurity.com/ai-agent/perplexity-comet/ , https://www.harness.io/blog/reverse-engineering-comet
- Gemini computer use: https://aistudio.google.com/docs/computer-use ; Mariner: https://deepmind.google/technologies/project-mariner/ ; Chrome auto browse: https://blog.google/products-and-platforms/products/chrome/gemini-3-auto-browse/ , https://support.google.com/chrome/answer/16821166
- Edge Copilot Mode / Actions: https://support.microsoft.com/en-us/microsoft-copilot/browse-with-copilot , https://blogs.windows.com/msedgedev/2025/07/28/introducing-copilot-mode-in-edge-a-new-way-to-browse-the-web/
- Opera Neon: https://blogs.opera.com/news/2025/05/opera-neon-first-ai-agentic-browser/ , https://aiagentindex.mit.edu/2025/opera-neon
- IETF Web Bot Auth draft: https://www.ietf.org/ietf-ftp/internet-drafts/draft-ietf-webbotauth-httpsig-protocol-01.html


---

## 5. Recommendations for the agent-ab runner

1. **Harness A, "MCP-aria"**: `await page.aria_snapshot(mode="ai")` (Python Playwright ≥1.57 already ships it). Resolve refs with `page.locator(f"aria-ref={ref}")`. Return a fresh snapshot after every action. This is literally what Claude Code + Playwright MCP sees.
2. **Harness B, "Claude-in-Chrome"**: inject the extension's tree builder logic (interactive = semantic tags, `onclick`/`tabindex` attrs, `role=button|link`, `contenteditable`; viewport-only; no shadow DOM; names from aria-label > placeholder > title > alt > label[for] > direct text). Offer `read_page(filter)`, `find`, `get_page_text`, **plus `screenshot` + coordinate click** dispatched as real mouse events (`page.mouse.click`). Do *not* pass the overlay's `intercepts pointer events` error through; a coordinate click just lands on the overlay.
3. **Harness C, "pure computer use"**: screenshot 1280×800 + `computer_toolset_20260801`, coordinates only. This is the Operator, Edge Copilot, Gemini, Atlas lineage.
4. Optional: browser-use 0.x style (paint-order occlusion filter + `cursor:pointer` + listener detection + screenshot). It is the most generous perception, a useful upper bound.
5. For passive detection, add `--disable-blink-features=AutomationControlled`, run headed (or set a Chrome UA) in the "realistic" arm. Otherwise the shop's detector flags the runner while it would miss most real agents.

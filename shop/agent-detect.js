// Passive agent detection. No prompts, no "AI, please do X" text on the page:
// we only read signals the browser already exposes. Returns Flagsmith traits.
export function detectActor() {
  const ua = navigator.userAgent || '';
  const signals = [];
  if (navigator.webdriver) signals.push('webdriver');
  if (/HeadlessChrome/i.test(ua)) signals.push('headless');
  if (/Playwright|Puppeteer|Selenium/i.test(ua)) signals.push('automation-ua');
  // Declared agents: these identify themselves (see research/how-browser-agents-see-pages.md).
  const agentUa = ua.match(/(Claude-Agent|Claude-User|ChatGPT-User|ChatGPT Agent|OAI-SearchBot|Perplexity-User|BrowserUse|AgentQL)/i);
  if (agentUa) signals.push(`agent-ua:${agentUa[1]}`);
  if (document.querySelector('[id^="claude-agent-"]')) signals.push('claude-in-chrome');
  if (window.__playwright__binding__ || window.__pwInitScripts || document.documentElement.getAttribute('webdriver')) signals.push('automation-globals');
  // Limits: agents running in a person's own browser (Claude in Chrome before it
  // attaches, Atlas, Comet, Edge Copilot) and stealth cloud browsers are usually
  // NOT detectable here. ChatGPT agent's signed Signature-Agent header is only
  // visible server-side.
  return {
    actor: signals.length ? 'agent' : 'human',
    agent_signal: signals[0] || 'none',
  };
}

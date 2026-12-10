import { readFile } from "node:fs/promises";
import { createRequire } from "node:module";
import { fileURLToPath } from "node:url";

const [summaryPath] = process.argv.slice(2);
if (!summaryPath) throw new Error("Supply summary.md from the local billing-regression run");

const summary = await readFile(summaryPath, "utf8");
const title = summary.match(/^## (AI QA Hub · PR evidence)$/m);
const decision = summary.match(/^\*\*(hold)\*\* · exit `(1)` · subject `support-routing`$/m);
const playwright = summary.match(/^\| conventional \| passed \| (\d+) \| 0 \| 0 \|$/m);
const promptfoo = summary.match(/^\| ai-agent \| failed \| (\d+) \| (1) \| 0 \|$/m);
const failure = summary.match(
  /^- Promptfoo reported \d+ checks \(runner exit 100\)\. Failed check\(s\) `(billing-route)`\.$/m,
);
if (!title || !decision || !playwright || !promptfoo || !failure) {
  throw new Error("Expected the synthetic support-routing hold summary");
}

const require = createRequire(new URL("../examples/ci/package.json", import.meta.url));
process.env.PLAYWRIGHT_BROWSERS_PATH = "0";
const { firefox } = require("playwright");
const output = fileURLToPath(new URL("assets/ai-qa-hub-pr-summary.png", import.meta.url));

const browser = await firefox.launch();
try {
  const page = await browser.newPage({
    viewport: { width: 560, height: 370 },
    deviceScaleFactor: 2,
  });
  await page.setContent(`<!doctype html>
    <html lang="en">
    <meta charset="UTF-8">
    <title>AI QA Hub PR evidence</title>
    <style>
      :root {
        --canvas: #14211e;
        --signal: #1d2e29;
        --outline: #405b52;
        --ink: #f5f3e9;
        --muted: #bfcec5;
        --pass: #a5ddc3;
        --fail: #ffb09a;
        font: 26px/1.16 "Helvetica Neue", Arial, sans-serif;
        color: var(--ink);
      }
      *, *::after { box-sizing: border-box; }
      body { margin: 0; }
      main {
        width: 560px;
        padding: 18px 20px 20px;
        border: 1px solid var(--outline);
        background: var(--canvas);
      }
      header {
        display: flex;
        align-items: baseline;
        justify-content: space-between;
        margin: 0 0 15px;
        padding: 0 2px;
        font-weight: 650;
      }
      .source { color: var(--muted); font-size: 23px; font-weight: 500; }
      .map {
        --browser-height: 84px;
        --agent-height: 153px;
        display: grid;
        grid-template: "browser routes decision" var(--browser-height)
                       "agent   routes decision" var(--agent-height) / 248px 76px 1fr;
        row-gap: 12px;
      }
      .signal {
        padding: 10px 13px;
        border: 1px solid var(--outline);
        border-radius: 6px;
        background: var(--signal);
      }
      .browser { grid-area: browser; }
      .agent { grid-area: agent; }
      h2, p { margin: 0; }
      h2 { margin-bottom: 4px; font-size: 27px; font-weight: 660; }
      .counts { font-size: 24px; font-variant-numeric: tabular-nums; }
      .passed { color: var(--pass); }
      .failed, .assertion code { color: var(--fail); font-weight: 700; }
      .assertion {
        margin-top: 8px;
        padding-top: 7px;
        border-top: 1px solid var(--outline);
        color: var(--muted);
        font-size: 21px;
      }
      .assertion code { display: block; margin-top: 2px; font: 700 24px/1.12 ui-monospace, monospace; }
      .routes { grid-area: routes; position: relative; }
      .wire { position: absolute; left: 0; right: 50%; }
      .wire.browser-wire {
        top: calc(var(--browser-height) / 2);
        bottom: calc(50% - 1px);
        border-top: 3px solid var(--pass);
        border-right: 3px solid var(--pass);
        border-top-right-radius: 14px;
      }
      .wire.agent-wire {
        top: calc(50% - 2px);
        bottom: calc(var(--agent-height) / 2);
        border-bottom: 3px solid var(--fail);
        border-right: 3px solid var(--fail);
        border-bottom-right-radius: 14px;
      }
      .routes::after {
        content: "";
        position: absolute;
        top: calc(50% - 1px);
        left: calc(50% - 2px);
        right: 2px;
        border-top: 3px solid var(--fail);
      }
      .junction, .arrow { position: absolute; z-index: 1; }
      .junction {
        top: 50%;
        left: calc(50% - 1px);
        width: 12px;
        height: 12px;
        transform: translate(-50%, -50%);
        border: 2px solid var(--canvas);
        border-radius: 50%;
        background: var(--fail);
      }
      .arrow {
        top: calc(50% - 5px);
        right: 3px;
        width: 11px;
        height: 11px;
        transform: rotate(45deg);
        border-top: 3px solid var(--fail);
        border-right: 3px solid var(--fail);
      }
      .decision {
        grid-area: decision;
        align-self: center;
        padding: 18px 17px;
        margin-left: 5px;
        border-radius: 6px;
        background: #f3ead8;
        color: #80362a;
      }
      h1 {
        margin: 0 0 8px;
        font-size: 62px;
        line-height: .95;
        letter-spacing: -3px;
      }
      .exit { font: 24px/1.16 ui-monospace, monospace; color: #634d43; }
    </style>
    <main>
      <header><span>${title[1]}</span><span class="source">Synthetic run</span></header>
      <section class="map" aria-label="Run results and decision">
        <div class="signal browser">
          <h2>Playwright</h2>
          <p class="counts passed">${playwright[1]} passed</p>
        </div>
        <div class="signal agent">
          <h2>Promptfoo</h2>
          <p class="counts"><span class="passed">${promptfoo[1]} passed</span> · <span class="failed">${promptfoo[2]} failed</span></p>
          <p class="assertion">Failed assertion <code>${failure[1]}</code></p>
        </div>
        <div class="routes" aria-hidden="true">
          <span class="wire browser-wire"></span>
          <span class="wire agent-wire"></span>
          <span class="junction"></span>
          <span class="arrow"></span>
        </div>
        <div class="decision">
          <h1>${decision[1]}</h1>
          <p class="exit">exit ${decision[2]}</p>
        </div>
      </section>
    </main>
  `);
  await page.locator("main").screenshot({ path: output, timeout: 15000 });
} finally {
  await browser.close();
}

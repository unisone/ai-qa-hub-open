import { readFile } from "node:fs/promises";
import { createRequire } from "node:module";
import { fileURLToPath } from "node:url";

const [summaryPath] = process.argv.slice(2);
if (!summaryPath) throw new Error("Supply summary.md from the local billing-regression run");

const summary = await readFile(summaryPath, "utf8");
const decision = summary.match(/^\*\*(hold)\*\* · exit `(1)` · subject `support-routing`$/m);
const playwright = summary.match(/^\| conventional \| passed \| (\d+) \| 0 \| 0 \|$/m);
const promptfoo = summary.match(/^\| ai-agent \| failed \| (\d+) \| (1) \| 0 \|$/m);
const failure = summary.match(
  /^- Promptfoo reported \d+ checks \(runner exit 100\)\. Failed check\(s\) `(billing-route)`\.$/m,
);
if (!decision || !playwright || !promptfoo || !failure) {
  throw new Error("Expected the synthetic support-routing hold summary");
}

const require = createRequire(new URL("../examples/ci/package.json", import.meta.url));
process.env.PLAYWRIGHT_BROWSERS_PATH = "0";
const { firefox } = require("playwright");
const output = fileURLToPath(new URL("assets/ai-qa-hub-pr-summary.png", import.meta.url));

const browser = await firefox.launch();
try {
  const page = await browser.newPage({
    viewport: { width: 560, height: 320 },
    deviceScaleFactor: 2,
  });
  await page.setContent(`<!doctype html>
    <html lang="en">
    <meta charset="UTF-8">
    <title>AI QA Hub PR evidence</title>
    <style>
      :root {
        color: #282c27;
        --muted: #59564e;
        --failure: #883729;
        --rule: #d5cdbf;
        font: 26px/1.18 "Helvetica Neue", Arial, sans-serif;
      }
      body { margin: 0; }
      main {
        box-sizing: border-box;
        width: 560px;
        padding: 17px 26px 16px;
        border: 1px solid #cfc6b8;
        background: #f8f4eb;
      }
      header, section, footer {
        display: flex;
        align-items: baseline;
        justify-content: space-between;
      }
      header { font-weight: 650; }
      .source, .exit, footer { color: var(--muted); }
      .source { font-size: 23px; font-weight: 500; }
      section { margin: 7px 0 10px; }
      h1 { margin: 0; color: var(--failure); font-size: 57px; line-height: .97; letter-spacing: -2px; }
      .exit, code { font: 24px/1.18 ui-monospace, monospace; }
      table { width: 100%; border-collapse: collapse; }
      tr { border-top: 1px solid var(--rule); }
      th, td { padding: 8px 0; }
      th { text-align: left; font-weight: 620; }
      td { text-align: right; font-variant-numeric: tabular-nums; }
      .failed, code { color: var(--failure); font-weight: 700; }
      footer { border-top: 1px solid var(--rule); padding-top: 10px; font-size: 24px; }
    </style>
    <main>
      <header><span>PR evidence</span><span class="source">Synthetic run</span></header>
      <section><h1>${decision[1]}</h1><span class="exit">exit ${decision[2]}</span></section>
      <table aria-label="Check results">
        <tr><th scope="row">Playwright</th><td>${playwright[1]} passed</td></tr>
        <tr><th scope="row">Promptfoo</th><td>${promptfoo[1]} passed · <span class="failed">${promptfoo[2]} failed</span></td></tr>
      </table>
      <footer><span>Failed assertion</span><code>${failure[1]}</code></footer>
    </main>
  `);
  await page.locator("main").screenshot({ path: output, timeout: 15000 });
} finally {
  await browser.close();
}

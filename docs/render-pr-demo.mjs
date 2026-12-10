import { execFileSync } from "node:child_process";
import { createRequire } from "node:module";
import { mkdtemp, readFile, rm } from "node:fs/promises";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { fileURLToPath } from "node:url";

const [passing, failing] = process.argv.slice(2);
if (!passing || !failing) throw new Error("Supply the proceed and hold evidence directories");
const assets = fileURLToPath(new URL("assets/", import.meta.url));
const require = createRequire(new URL("../examples/ci/package.json", import.meta.url));
process.env.PLAYWRIGHT_BROWSERS_PATH = "0";
const { firefox } = require("playwright");

async function readSummary(directory, result) {
  const record = JSON.parse(await readFile(join(directory, "readiness.json"), "utf8"));
  const agent = JSON.parse(await readFile(join(directory, "agent-eval.json"), "utf8"));
  const counts = ["conventional", "ai-agent"].map((track) => record.tracks[track].counts);
  const failed = agent.cases.filter((test) => test.status === "failed").map((test) => test.id);
  if (record.recommendation !== result || record.subject !== "support-routing" ||
      agent.subject !== record.subject ||
      counts.some(({ passed, failed }) => !Number.isInteger(passed) || !Number.isInteger(failed)) ||
      failed.join() !== (result === "hold" ? "billing-route" : "")) {
    throw new Error("Use the reports from the documented synthetic controls");
  }
  return { result, counts, failed };
}

function markup({ result, counts, failed }) {
  const note = failed.length ? "Failed check · billing-route" : "Both required tracks passed";
  const labels = ["Playwright", "Promptfoo"];
  const rows = counts.map(({ passed, failed }, index) => `
    <tr><th>${labels[index]}</th><td>${passed} passed</td><td class="${failed ? "failed" : ""}">${failed} failed</td></tr>
  `).join("");
  return `<!doctype html>
    <html lang="en"><meta charset="UTF-8"><title>AI QA Hub PR evidence</title>
    <style>
      * { box-sizing: border-box; }
      body { margin: 0; background: #ded9cd; color: #272c28; font: 24px system-ui, sans-serif; }
      main { margin: 9px; padding: 25px 36px; height: 362px; background: #f8f3e9; border-radius: 14px; }
      header { display: flex; justify-content: space-between; align-items: center; padding-bottom: 15px;
        border-bottom: 1px solid #bfb8a8; font-size: 23px; font-weight: 620; }
      .source { color: #575346; font-size: 20px; }
      .identity { display: flex; align-items: center; gap: 10px; }
      .mark { display: grid; grid-template-columns: repeat(2, 7px); grid-auto-rows: 7px; gap: 3px; transform: rotate(-7deg); }
      i { background: #425d4e; border-radius: 2px; }
      i:last-child { background: #ab684e; }
      section { display: flex; align-items: baseline; justify-content: space-between; padding: 18px 0 10px; }
      h1 { font: 670 61px/1 system-ui, sans-serif; letter-spacing: -3px; margin: 0; color: #195638; }
      main[data-decision="hold"] h1, .failed { color: #8b362a; }
      .exit { color: #575346; font: 24px ui-monospace, monospace; }
      table { width: 100%; border-bottom: 1px solid #bfb8a8; border-collapse: collapse; }
      tr + tr { border-top: 1px solid #dfd6c5; }
      th, td { padding: 10px 0; font-size: 29px; }
      th { width: 52%; text-align: left; font-weight: 550; }
      td { text-align: right; font-family: ui-monospace, monospace; font-size: 26px; }
      td:first-of-type { color: #315f46; }
      td.failed { font-weight: 700; }
      footer { padding-top: 18px; font-size: 26px; color: #575346; }
      main[data-decision="hold"] footer { color: #8b362a; font-weight: 620; }
    </style>
    <main data-decision="${result}">
      <header><span class="identity"><span class="mark" aria-hidden="true"><i></i><i></i><i></i><i></i></span>AI QA Hub / PR evidence</span>
      <span class="source">support-routing</span></header>
      <section><h1>${result}</h1><span class="exit">exit ${result === "hold" ? 1 : 0}</span></section>
      <table>${rows}</table>
      <footer>${note}</footer>
    </main>
  `;
}

const work = await mkdtemp(join(tmpdir(), "qa-hub-pr-demo-"));
const still = join(assets, "ai-qa-hub-pr.png");
const gif = join(assets, "ai-qa-hub-pr.gif");
try {
  const browser = await firefox.launch();
  try {
    const page = await browser.newPage({ viewport: { width: 840, height: 380 } });
    for (const [record, path] of [
      [await readSummary(passing, "proceed"), join(work, "proceed.png")],
      [await readSummary(failing, "hold"), still],
    ]) {
      await page.setContent(markup(record));
      await page.screenshot({ path, timeout: 15000 });
    }
  } finally {
    await browser.close();
  }

  execFileSync("ffmpeg", [
    "-hide_banner", "-loglevel", "error", "-y",
    "-loop", "1", "-framerate", "12", "-t", "3", "-i", join(work, "proceed.png"),
    "-loop", "1", "-framerate", "12", "-t", "4", "-i", still,
    "-filter_complex",
    "[0:v]format=yuv444p[a];[1:v]format=yuv444p[b];" +
    "[a][b]xfade=transition=fade:duration=0.333:offset=2.667,format=rgb24,split[p][q];" +
    "[p]palettegen=max_colors=96[pal];[q][pal]paletteuse=dither=none",
    "-map_metadata", "-1", "-loop", "-1", gif,
  ]);
} finally {
  await rm(work, { recursive: true, force: true });
}

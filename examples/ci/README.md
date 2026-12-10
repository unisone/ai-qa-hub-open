# Run QA Hub on pull requests

A small support form routes shipping questions to an article and billing
questions to a specialist. Playwright exercises the form in Chromium and writes
JUnit XML. Promptfoo calls a local adapter around the same routing function and
checks both responses with exact assertions. AI QA Hub reads the two reports and
writes a recommendation to the Actions summary.

The local provider is deterministic. These checks show how evidence moves
through a PR. They measure routing behavior in the example, with no model
quality or live-agent claims.

## Run it locally

Use Python 3.11+ and Node 22.24.0 (pinned in [.node-version](.node-version)).
From the repository root on macOS or Linux:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install --no-deps \
  https://codeload.github.com/unisone/ai-qa-hub-open/tar.gz/a8b5c73d464a6891e95d7049bc8ba77e053ec1c0
(cd examples/ci && npm ci --ignore-scripts && \
  PLAYWRIGHT_BROWSERS_PATH=0 ./node_modules/.bin/playwright install --only-shell chromium)

.venv/bin/python examples/ci/run.py --output examples/ci/.evidence/proceed
QA_DEMO_BILLING_REGRESSION=1 .venv/bin/python examples/ci/run.py --output examples/ci/.evidence/hold
.venv/bin/python examples/ci/run.py --omit-eval --output examples/ci/.evidence/missing
```

Run the three assessments separately in your shell. For repeated runs, give
each a fresh output directory. On Linux, add `--with-deps` to the Playwright
install command if system libraries are missing. The form listens on
`127.0.0.1:4173` while the browser tests run.

| Control | Observed result | Exit |
| --- | --- | ---: |
| Both producers run successfully | Two Playwright tests and two Promptfoo assertions pass · `proceed` | 0 |
| The local provider misroutes billing | Browser tests pass, `billing-route` fails in Promptfoo · `hold` | 1 |
| The eval is explicitly omitted | Browser tests pass, required agent evidence is missing · `insufficient_evidence` | 3 |

An evaluator setup error, incomplete export, or unknown report format also
leaves that track without usable evidence. The runner treats those cases
differently from a completed assertion failure. Read `summary.md` first, then
open the matching [browser test](tests/routing.spec.ts) or
[eval assertion](eval/promptfooconfig.yaml).

## Copy it to a GitHub repository

Copy the tracked files from a QA Hub checkout into your repository. Run this
command with `QA_HUB_CHECKOUT` set to the path of the QA Hub checkout and
`$PWD` set to the root of your destination repository.

```sh
git -C "$QA_HUB_CHECKOUT" archive HEAD examples/ci .github/workflows/pr-evidence.yml |
  tar -xf -
```

Commit the copied files and open a pull request. The
[workflow](../../.github/workflows/pr-evidence.yml) installs the pinned CLI,
checks out the PR head, and runs the synthetic gate. Open the **PR evidence**
check in **Actions**. The summary links to the exact checks and to the evidence
download. Sign in to GitHub to view the job summary and download its artifact.

For your own app, replace the Playwright tests and evaluator, update the
expected case IDs in [run.py](run.py), and send the resulting reports as
[JUnit and agent evidence](https://github.com/unisone/ai-qa-hub-open/blob/main/docs/evidence.md). The adapter only accepts
the two named browser cases and the two named eval cases in the shipped
example. When changing the evaluator, test its failed assertion and error
paths before making the check required.

### What GitHub retains

The job uses read-only repository permissions and publishes its summary in
Actions on pull requests and pushes to `main`. The artifact lasts seven days
and includes `readiness.json`, the normalized `agent-eval.json` when available,
and `summary.md`. Temporary source reports, prompts, responses, browser
traces, and runner output stay out of the upload. The example sets telemetry
and update checks off where supported and disables eval sharing and cached
responses. Initial setup still downloads public packages and Chromium.

## Draft browser coverage with Codex or Claude Code

From the repository root, run one of these commands in a copy where you can
review the generated files. They use the Playwright already installed above.

```sh
./examples/ci/node_modules/.bin/playwright init-agents \
  --config examples/ci/playwright.config.ts --loop=codex --prompts
```

```sh
./examples/ci/node_modules/.bin/playwright init-agents \
  --config examples/ci/playwright.config.ts --loop=claude --prompts
```

Use the generated seed to open the form and ask the planner to propose a
scenario with observable assertions. Review the Markdown plan. Ask the
generator to turn the approved plan into Playwright tests and review the
diff before bringing the new cases back to [routing.spec.ts](tests/routing.spec.ts).
Keep the seed and generated agent configuration in the drafting checkout.
Update the expected case IDs with the new tests. The
[shipping and billing plan](specs/support-routing.md) is a small worked
example of that handoff.

Keep the healer out of the gate. Run checked-in tests as written. Fix app
regressions or review a separate test change when the expected behavior changes.
The preview gate disables retries, rejects focused tests, and treats skips
as incomplete evidence. The setup commands generate agent definitions. Using
a coding agent to explore the app requires your usual agent environment.
[Playwright Test Agents](https://playwright.dev/docs/test-agents)

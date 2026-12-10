# AI QA Hub

**One release recommendation from browser tests and agent evaluations.**

For engineers reviewing a change that ships an app and an AI workflow together.
AI QA Hub reads JUnit XML and agent-evaluation JSON, then returns a decision,
track counts, and SHA-256 digests of the inputs. The developer preview runs
locally on Python 3.11+.

[Try the CLI](#quickstart) · [Connect a pull request](examples/ci/README.md) · [Read the docs](docs/README.md)

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/assets/ai-qa-hub-pr.png">
  <img src="docs/assets/ai-qa-hub-pr.gif" width="840" height="380" alt="AI QA Hub PR evidence changes from proceed to hold when the billing-route assertion fails. Both Playwright tests still pass.">
</picture>

In the support routing example, two Playwright tests pass. Promptfoo catches
a billing regression and QA Hub returns `hold` with the failed check identified
in the PR workflow summary.
[Static view](docs/assets/ai-qa-hub-pr.png) · [Replay the demo](docs/demo.md)

## Quickstart

Try the bundled reports with the Python standard library.

```sh
git clone https://github.com/unisone/ai-qa-hub-open.git
cd ai-qa-hub-open
python3 -m ai_qa_hub assess --subject demo-v1 \
  --junit examples/tests.xml \
  --agent-eval examples/agent-eval.json
```

```text
demo-v1  /  hybrid
conventional  passed (3 passed, 0 failed, 0 skipped)
ai-agent      failed (2 passed, 1 failed, 0 skipped)
recommendation: hold
```

This fixture exits `1`. Swap in `examples/agent-eval-passing.json` for
`proceed` and exit `0`. Add `--json` to save the readiness record.
[Install the CLI](docs/install.md) · [Watch the terminal walkthrough](docs/demo.md#terminal-walkthrough)

## Connect a pull request

[Copy the GitHub Actions example](examples/ci/README.md) to run Playwright
and a local Promptfoo provider. The job summary links to the browser tests,
eval assertions, and a download with the assessment and normalized evidence.
The example uses synthetic input and requires no model credentials.

| Decision | Required tracks | Exit |
| --- | --- | ---: |
| `proceed` | All pass | 0 |
| `hold` | All are resolved and at least one failed | 1 |
| `insufficient_evidence` | At least one is missing, invalid, or incomplete | 3 |

Bring reports from your own runners using the [evidence formats](docs/evidence.md).
QA Hub assesses the supplied reports. The release owner decides whether to ship.

[Changelog](CHANGELOG.md) · [Contribute](CONTRIBUTING.md) · [Security](SECURITY.md) · [MIT](LICENSE)

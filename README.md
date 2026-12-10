# AI QA Hub

Turn JUnit XML and agent-evaluation JSON into a release recommendation.

<img src="docs/assets/ai-qa-hub-pr-summary.png" width="560" alt="Hold, exit 1. Two Playwright checks passed. Promptfoo passed one check and failed the billing-route assertion.">

[Local billing-regression run](examples/ci/README.md#run-it-locally) · [Hosted passing run](https://github.com/unisone/ai-qa-hub-open/actions/runs/48636181947) · [Watch the animation](docs/demo.md#pull-request-evidence)

## Quickstart

Try the developer preview with Python 3.11+. [Copy the CI example](examples/ci/README.md#copy-it-to-a-github-repository) · [Read the docs](docs/README.md)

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

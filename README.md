# AI QA Hub

**Make a release recommendation from the checks you already run.**

AI QA Hub reads JUnit test reports and agent-evaluation results, then produces a
local readiness record with per-track outcomes and SHA-256 input digests. Use the
terminal summary for review or the JSON record in CI. The preview runs offline
with Python 3.11 or later and requires no provider credentials.

[Quickstart](#quickstart) · [Evidence inputs](#evidence-inputs) · [Decision policy](#decision-policy) · [Contributing](CONTRIBUTING.md)

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/assets/ai-qa-hub-demo.png">
  <img src="docs/assets/ai-qa-hub-demo.gif" width="900" height="486" alt="A synthetic release review combines three passing JUnit tests with three agent checks. One agent check fails, so the CLI recommends hold.">
</picture>

The demo reviews two synthetic reports. All three conventional tests pass. One
of the three agent checks fails, so the recommendation is `hold`.
[Static image](docs/assets/ai-qa-hub-demo.png) · [Replay the demo](docs/demo.md)

## Quickstart

Run the same assessment from the repository root.

```sh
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

This command exits `1` because the fixture includes a failed check. Run the passing
fixture with `--json` to get a full record and exit `0`.

```sh
python3 -m ai_qa_hub assess --subject demo-v1 \
  --junit examples/tests.xml \
  --agent-eval examples/agent-eval-passing.json --json
```

The checkout also installs as `qa-hub` with `python -m pip install .` in an active
virtual environment. Use `qa-hub assess --help` to see the available options.

## Evidence inputs

| Track | Input | What AI QA Hub retains in the record |
| --- | --- | --- |
| Conventional | [JUnit XML](examples/tests.xml) | Counts taken from individual test cases and the input digest |
| AI agent | [Agent-evaluation JSON](examples/agent-eval.json) | Counts from reported case outcomes and the input digest |

The default `hybrid` profile requires both tracks. Select
`--profile conventional-only` or `--profile agent-only` for one track. The
[format reference](docs/evidence.md) covers supported JUnit structure, the agent
JSON envelope, subject binding, and error codes.

## Decision policy

| Recommendation | Required evidence | Exit |
| --- | --- | ---: |
| `proceed` | Every required track has passing checks and no failures or skips | `0` |
| `hold` | Every required track is resolved and at least one has a failed check | `1` |
| `insufficient_evidence` | A required track is missing, invalid, or incomplete | `3` |

An incomplete required track takes precedence over a failure elsewhere. Both
track states stay visible. The record describes the supplied files and provides
advice for a release owner. Your existing tools run the checks and supply the results. The release owner
reviews the recommendation and makes the release decision.

## Development

Run the checks with `python3 -m unittest discover -s tests -v`. Start with
[CONTRIBUTING.md](CONTRIBUTING.md) for changes,
[AGENTS.md](AGENTS.md) for Codex and Claude Code, and
[SECURITY.md](SECURITY.md) for private vulnerability reporting.

AI QA Hub is available under the [MIT License](LICENSE).

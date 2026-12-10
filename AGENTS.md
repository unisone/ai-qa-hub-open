# AI QA Hub contributor instructions

AI QA Hub gives local readiness advice from imported evidence. Preserve the
standard-library-only runtime and the boundary between reading evidence and
running tests or agents. Use synthetic inputs in version control.

## Entry points and contracts

- `ai_qa_hub/cli.py` owns command-line options, summary rendering, and the process exit.
- `ai_qa_hub/assessment.py` owns profiles, recommendation precedence, exit-code mappings, and the JSON record.
- `ai_qa_hub/evidence.py` owns the accepted formats, input limits, and safe diagnostics.
- `docs/evidence.md` explains the interfaces. Keep it, `README.md`, and the fixtures synchronized with behavior.
- `tests/test_workflow.py` exercises both the parsers and the actual CLI.
- `examples/ci/` owns the report producers and the portable PR example.
  Keep its installs, credentials, and runner data separate from the Python CLI.

## Verify changes

Run these checks from the repository root with Python 3.11 or later.

```sh
python3 -m unittest discover -s tests -v
python3 -m ai_qa_hub assess --help
```

Run the README quickstart when the evidence workflow changes. The failing fixture
returns `hold` and exits 1. The passing fixture returns `proceed` and exits 0.
Regenerate the [README demo](docs/demo.md) if its command or output changes.
When changing the PR example, follow its [local recipe](examples/ci/README.md)
and verify the passing, failed-assertion, and missing-evidence outcomes.

Keep evidence contents and local paths out of output and committed fixtures.
Preserve deterministic JSON, stable diagnostic codes, and the distinction
between missing, invalid, incomplete, and failed evidence. Obtain explicit
authorization before posting, publishing, or adding external service calls.

## Project Learnings

- Show how real runner results lead to a decision in the opening graphic, then put the runnable quickstart directly below. Check both and the image proportions at desktop and mobile widths on GitHub.
- Always run browser checks in the example checkout with the pinned headless browser.

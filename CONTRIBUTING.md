# Contributing

Use Python 3.11 or later. The CLI and the tests run from the repository checkout
with the standard library.

```sh
python3 -m ai_qa_hub assess --help
python3 -m unittest discover -s tests -v
```

For changes to Playwright, Promptfoo, or the PR summary, run the
[CI example](examples/ci/README.md) through all three outcomes and run the
adapter tests from the repository root.

```sh
python3 -m unittest discover -s examples/ci -p 'test_reports.py' -v
```

Open an [issue](https://github.com/unisone/ai-qa-hub-open/issues/new/choose)
for a reproducible bug or an evidence workflow the CLI cannot handle. Include
the command, version or commit, and a small synthetic input. Use the private
channel in [SECURITY.md](SECURITY.md) for vulnerabilities.

For a pull request, describe the change and the checks you ran. When changing
an input or output contract, update the [format reference](docs/evidence.md)
and the relevant tests. Follow [AGENTS.md](AGENTS.md) if you use a coding agent.
Commit examples authored for the project and document the source and terms of
any proposed third-party material.

## Preview changes

Record user-visible changes under Unreleased in [CHANGELOG.md](CHANGELOG.md).
When cutting a new preview, verify the source install, the GitHub Actions
workflow, and the documented exits against the exact revision. Update the
version and dated notes together before publishing a tag.

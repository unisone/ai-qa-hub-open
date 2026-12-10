# Install AI QA Hub

Use Python 3.11 or newer. The CLI has no runtime dependencies or model keys.
The copyable [GitHub Actions example](../examples/ci/README.md) adds Node and
Chromium for its report producers.

## From a checkout

From the repository root on macOS or Linux, create a virtual environment and
install the package into it.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install --no-deps .
.venv/bin/qa-hub assess --help
```

From a checkout you can also run `python3 -m ai_qa_hub assess --help`.

## Pin the published preview

Use a full Git commit in automation so upgrades are reviewable. The published
`0.1.0.dev0` source release is pinned below. Creating a new virtual environment
keeps it separate from a checkout install.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install --no-deps \
  https://codeload.github.com/unisone/ai-qa-hub-open/tar.gz/a8b5c73d464a6891e95d7049bc8ba77e053ec1c0
.venv/bin/qa-hub assess --help
```

Pip may download the build backend from its configured index. Once installed,
`qa-hub assess` reads only local files. For repeatable offline installs, build a
wheel in your normal build environment and distribute that wheel internally.

## Troubleshooting

- **Module or command missing.** Run the checkout command from the repository
  root or use the virtual environment's Python or `qa-hub` executable.
- **Process exits 1 or 3.** Read the recommendation. Exit 1 means a completed
  required track failed. Exit 3 means a required track could not be resolved.
  The [format reference](evidence.md) explains common diagnostics.
- **Upgrading.** Choose a new Git commit, review the [change log](../CHANGELOG.md)
  and replace the pinned source URL. Run the example against the new CLI
  before changing a required CI check.

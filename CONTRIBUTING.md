# Contributing

Use Python 3.11 or later. The CLI and the tests run from the repository checkout
with the standard library.

```sh
python3 -m ai_qa_hub assess --help
python3 -m unittest discover -s tests -v
```

Open a GitHub issue for an improvement or a reproducible bug. Include the
command, Python version, and a small synthetic input that reproduces the result.
Use the private channel in [SECURITY.md](SECURITY.md) for vulnerabilities.

For a pull request, describe the change and the checks you ran. When changing
an input or output contract, update the [format reference](docs/evidence.md)
and the relevant tests. Follow [AGENTS.md](AGENTS.md) if you use a coding agent.
Commit examples authored for the project and document the source and terms of
any proposed third-party material.

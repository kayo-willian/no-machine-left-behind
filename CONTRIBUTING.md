# Contributing to NMLB

[Português do Brasil](docs/pt-BR/contributing.md)

NMLB is a personal, open-source GNU/Linux project for understanding and repurposing computers. Contributions are welcome, especially from people testing older hardware, documenting real reuse experiences or improving the quality of the offline knowledge base.

## What to contribute

- Reproducible bugs in collection, assessment, rendering or report handling.
- Hardware facts with exact model identifiers and manufacturer documentation.
- Physical tests on different distributions, architectures and older computers.
- Corrections to application scenarios, distribution requirements and upstream references.
- Small code improvements, tests, accessibility, English/Brazilian Portuguese translations and documentation.

Open an issue before proposing a large redesign, a new dependency, privileged collection or a schema change. Do not submit unsourced bulk hardware databases or speculative compatibility claims.

## Development workflow

1. Check existing [issues](https://github.com/kayo-willian/no-machine-left-behind/issues) and [pull requests](https://github.com/kayo-willian/no-machine-left-behind/pulls).
2. Fork the repository and start a focused branch from the current `main` in your fork. The upstream project uses `main` as its development branch.
3. In a trusted checkout on GNU/Linux, use Python 3.11 or newer:

   ```sh
   python3 -m venv .venv
   .venv/bin/python -m pip install '.[dev]'
   .venv/bin/ruff check .
   .venv/bin/ruff format --check nmlb tests
   .venv/bin/python -m pytest -q
   .venv/bin/python -B -m nmlb --help
   ```

4. Add regression tests and update both languages for affected user-facing text and documentation. Keep code, identifiers and commit messages in English.
5. Open a pull request against upstream `main`. Describe the change, motivation, actual validation and limitations. Keep changes small and unrelated edits out of the PR.

GitHub Actions runs lint, formatting, tests and an isolated wheel installation on Python 3.11–3.15, plus a Python 3.10 unsupported-runtime launcher check. Passing CI does not establish physical hardware compatibility. Do not disable checks to obtain a passing run.

## Evidence and safety

Use the [architecture](docs/en/architecture.md) and [reuse catalog](docs/en/reuse-catalog.md) as the product contract. Clearly separate manufacturer specifications, documented requirements, physical observations and local planning heuristics. Include a source URL, relevant product/version/image, date checked, units and redistribution basis for new knowledge records; follow the applicable schema. No invented facts, guessed hardware IDs or unreviewed dataset imports. Record the exact distribution, kernel, device, workload and result for physical tests. Mark untested claims explicitly.

Runtime remains offline, standard-library based and read-only with respect to system configuration. Fastfetch and vainfo are optional. Do not automatically install packages, elevate privileges, upload reports, enable active SMART queries or execute Penguin Scripts. Protect report schema compatibility, input validation and safe file publication. Unknown facts must not become false or positive verdicts.

Review any output before sharing. Use `nmlb --no-color info > hardware.txt` for a text inventory without local IP display; remove serials, MACs, credentials, hostnames, paths and any other identifying data from all attachments. Use the hardware issue form for sanitized evidence, and [SECURITY.md](SECURITY.md) for vulnerabilities.

## Review and licensing

The maintainer reviews contributions and decides what enters upstream `main`. AI assistance is welcome if reviewed by the contributor; disclose substantial assistance and never present generated test results as actual execution. See [AGENTS.md](AGENTS.md) and [CODEX.md](CODEX.md).

Submit only material you have the right to contribute under the repository's [GPL-3.0 license](LICENSE). Respect source licenses and attribution. Follow the [Code of Conduct](CODE_OF_CONDUCT.md). Contributions are voluntary and there is no guaranteed response or acceptance time.

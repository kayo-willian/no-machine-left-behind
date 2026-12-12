# Agent instructions for NMLB

These instructions apply to the entire repository. Read [CONTRIBUTING.md](CONTRIBUTING.md), [architecture](docs/en/architecture.md) and the affected code/tests before editing. [CODEX.md](CODEX.md) is a task checklist, not a separate policy.

## Scope and workflow

- NMLB is a personal open-source GNU/Linux hardware inventory, assessment and reuse toolkit. Preserve its purpose and the existing terminal identity.
- Upstream development is on `main`. Only push or merge there with explicit maintainer authorization. External contributors use forks and pull requests. Do not create, remove or force-update branches without authorization.
- Make focused changes; no unrelated refactors, dependency additions, releases, tags or license changes without approval.
- Use English for code, identifiers, commits and the primary README. Keep EN and PT-BR user-facing messages, documentation and golden fixtures synchronized. Avoid decorative emojis in CLI and docs.
- Do not claim actions, tests, hardware observations or upstream verification that did not occur.

## Technical contracts

- Python 3.11+ and standard-library runtime. Preserve the unsupported-runtime launcher behavior. Optional executables must remain optional, bounded, and safe when absent or failing.
- `nmlb` presents a compact inventory and opens the menu only in an interactive terminal; redirected output exits. `nmlb info` prints a grouped inventory; sources are reserved for verbose output. Keep the established menu hierarchy and the compatibility aliases unless explicitly asked to change them.
- Keep the native scan and supplementary live inventory distinct. Imported reports must not acquire current-host data. Never put local IPs, MACs, serial numbers or hostnames into saved reports. Keep raw command output and unique identifiers out of public fixtures and logs.
- Maintain the versioned machine and assessment schemas (packaged copies and `schemas/`), input validation, safe output publication and meaningful exit codes. Explain compatibility implications of schema changes.
- No automatic installation, privilege escalation, destructive operation, external network request or upload at runtime. Active SMART queries remain disabled until physically validated and explicitly approved. Never execute Penguin Scripts from NMLB; links require exact supported distribution, version and architecture.
- Keep documented requirements separate from planning budgets, detected observations and manufacturer specifications. Missing data stays unknown. Do not turn a resource estimate into a performance or compatibility guarantee.
- Use official or otherwise traceable sources, date/version/units and license information for knowledge changes. Do not copy entire third-party datasets without rights review.

## Validation

Run from a trusted checkout:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install '.[dev]'
.venv/bin/ruff check .
.venv/bin/ruff format --check nmlb tests
.venv/bin/python -m pytest -q
.venv/bin/python -B -m nmlb --help
```

Use existing synthetic fixtures; add regressions for corrected behavior. For CLI changes, consider English/PT-BR, narrow terminals, noninteractive output, NO_COLOR, missing optional tools and privacy. For packaging changes, test a wheel installed outside the checkout. Never weaken a meaningful test merely to pass CI.

Report actual commands and outcomes, affected files, commit/PR and CI status when available. Clearly distinguish synthetic tests, container tests and physical validation. If tests could not run, say so. Keep [verification records](docs/verification.md) accurate.

# Codex workflow

This file is a practical task checklist for Codex and other coding assistants working on NMLB. [AGENTS.md](AGENTS.md) is the repository-wide instruction source; follow it first.

## Before editing

1. Read the task, current `main`, relevant documentation, implementation and tests.
2. Inspect `git status --short` and preserve unrelated changes. Do not reset the working tree or overwrite user edits.
3. Define a focused change and the expected observable behavior. Ask before changing scope, report formats, privileges, dependencies or branch policy.

## During implementation

- Make the smallest coherent change, with a regression test where applicable.
- Prefer native, bounded Linux reads; use optional tools through the existing interfaces.
- Keep terminal output concise and grouped; move details into the relevant submenu or verbose view.
- Update English and Brazilian Portuguese together. Keep the privacy and offline guarantees intact.
- For service and hardware knowledge, record evidence and distinguish measured facts from heuristics. Never fabricate sources, measurements or successful execution.

## Before handing off

Run the checks in [AGENTS.md](AGENTS.md). Review the diff for secrets, private hardware identifiers, accidental formatting churn and changes outside the task. Document what was actually tested and what still needs physical verification.

Provide a concise summary, test results, limitations and relevant commit or PR references. Do not commit, push, merge, publish a release or remove branches unless authorized. Do not represent CI as green until its result is confirmed.

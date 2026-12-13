# NMLB architecture

[Português do Brasil](../pt-BR/architecture.md)

Current development contract for `main` (package version 0.1.0). This is not a guarantee of hardware or workload compatibility.

## Product and interface

NMLB is an offline GNU/Linux toolkit for inventory, hardware assessment and reuse. `nmlb` displays a compact hardware overview and broad reuse roles, then opens the menu when stdin and stdout are interactive. Redirected output exits without prompting. The main menu separates reuse, detailed inventory, upgrades, operating systems, saved reports, contributions and language. The detailed inventory opens one component at a time or all components through its first option. `nmlb info` prints all sections without the logo; verbose output includes provenance. Keep the yellow visual identity, readable terminal widths, NO_COLOR support and EN/PT-BR parity. `menu` and `fetch` are compatibility aliases.

## Boundaries and components

| Layer | Location | Responsibility |
| --- | --- | --- |
| CLI and localization | `cli.py`, `i18n/` | Commands, menus, translations and exit codes |
| Versioned collection | `scan.py`, `collectors/`, `model.py` | Read-only Linux facts and structured unknowns |
| Live inventory | `live.py`, `fetch.py`, `inventory.py` | Supplementary system details, optional Fastfetch/vainfo and grouped display |
| Knowledge | `knowledge/`, `rules/`, `catalog.py` | Source-backed records, distribution comparisons and reuse scenarios |
| Assessment | `assess.py`, `assessment.py`, `findings.py` | Deterministic report evaluation and evidence |
| Reuse planning | `reuse.py`, `reuse_capacity.py` | Application scenarios, resource budgets, bottlenecks and optional references |
| Reports and rendering | `reports.py`, `io.py`, `summary.py`, `render.py`, `report_text.py` | Validated inputs, safe publication, human-readable output |
| Contracts and tests | `schemas/`, packaged schemas, `tests/` | Schema validation, synthetic hardware fixtures and regressions |

Module paths above are relative to `nmlb/` except the top-level schema and test directories.

## Evidence and safety

The versioned MachineReport and AssessmentReport are separate from supplemental live inventory. A machine report may include a bounded `inventory_snapshot` of display rows in the capture language; the structured machine facts remain the assessment input. Imported reports must not borrow current-host facts. Local IP display is limited to eligible local terminal sessions; redirected inventory and saved reports omit it. Never store serials, MACs, hostnames or secrets. Optional subprocesses must remain bounded and fail gracefully; runtime uses the Python standard library and does not modify system configuration, install software, elevate privileges or upload data. Active SMART is disabled pending physical validation.

Knowledge records distinguish manufacturer specifications, documented requirements, observations and heuristics. Preserve source links, dates, units and redistribution terms. The 157 reuse profiles in ten areas and 29 groups use local planning budgets; they are not official requirements or measured performance. Selected workloads have calculators. Distribution recommendations depend on recorded requirements and available evidence. Penguin Scripts links are optional and restricted to exact supported targets; NMLB never executes them.

## Validation and development

Upstream development is on `main`. Contributions use the [contribution guide](../../CONTRIBUTING.md). Test changes with Ruff, Pytest and isolated wheel installation; see [verification](../verification.md). Preserve old report readability, schemas, privacy and safety. Physical coverage remains incomplete, including SMART, DIMMs, graphical APIs and legacy machines. Missing facts are not inferred as confirmed.

Research leads include official distribution and manufacturer documentation, PCI/USB identifiers and the Linux kernel documentation. Review licensing before incorporating any third-party data. Do not automatically upload hardware probes.

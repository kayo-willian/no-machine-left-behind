# NMLB architecture: hardware knowledge and reuse

Status: experimental design, not a release specification. Keep the stable main branch and all existing report compatibility until an explicit merge decision.

## Product contract

Running `nmlb` should immediately display a readable hardware inventory, useful reuse suggestions, compatible Linux options and the highest-priority limitations. It must then exit by default. Interactive actions can be offered through an explicit `nmlb menu`, with existing commands retained. No forced menu or repeated evidence paragraphs. The interface is bilingual (English and Brazilian Portuguese), uses a narrow vertical N/M/L/B wordmark beside four separated groups, respects terminal width and NO_COLOR, and never assumes that an unavailable fact is false.

## Boundaries

- Collection: use native read-only Linux collectors, plus optional Fastfetch C executable with bounded output and runtime. Prefer stable hardware identifiers and precise provenance. No privileged subprocess or installation at runtime. No automatic SMART queries until the physical validation issue is resolved.
- Knowledge: version-controlled JSON source records in a packaged knowledge directory; SQLite may be generated locally when scale requires it, rather than becoming a mandatory runtime service. Each record has a stable ID, subject, facts, source URL, retrieval date, redistribution basis and evidence class (manufacturer specification, documented requirement, observed compatibility or local heuristic). Never import entire third-party datasets without reviewing their license. Unknown or stale records do not establish compatibility.
- Evaluation: pure deterministic functions. Match CPU/GPU/device IDs when evidence is strong; distinguish detected facts from external specifications. Compare verified requirements by OS image, architecture, supported lifetime, workload and actual available resources. Capacity, filesystem free space, CPU instruction flags and graphics capabilities are different facts. Do not rank CPU performance by core count alone or imply that a driver proves game compatibility.
- Presentation: short grouped output. Display details, sources and reasons only on demand. Keep exported reports versioned, sanitized and compatible; no IPs, serial numbers, MAC addresses or hostnames in saved reports. An optional local-only RFC1918 IPv4 or IPv6 ULA display does not prove internet connectivity and must not trigger network traffic.

## First implementation milestone

1. Repair the existing experimental CI and run the full suite. Do not weaken tests to obtain a green run.
2. Replace the current fetch layout with four compact sections: system; CPU/GPU/RAM; storage/firmware; network/peripherals. Render a narrow vertical wordmark beside the groups at 80+ columns; use full-width plain text on smaller terminals. Avoid repeated CPU/GPU rows, long lines, and the default eight-option menu.
3. Provide a deeper inventory command (`nmlb info`), preserving `scan`, `assess`, `manual`, `check`, and `fetch`. Add `nmlb menu` for interactive actions. Missing motherboard, DIMM, power supply and hardware model facts must be reported as unknown, never guessed or fetched with root. Allow private local addresses only as a display-only observation.
4. Create the initial public knowledge schema and validation tests. Migrate or reference existing Debian records rather than silently changing their meaning. Add a small set of individually verified distribution requirements from official upstream documentation, with explicit supported architectures and dates; distinguish research-only entries. Consider Linux Mint, Lubuntu, Fedora, antiX and MX Linux; do not activate entries until requirements and support are checked. Prefer the appropriate 64-bit image when supported.
5. Group use cases by actionable outcome (candidate, needs verification, limited), not a long flat list of arbitrary thresholds. Provide a concise reason per group; keep full criteria in the detail view. Distinguish documented software requirements from local screening heuristics. Preserve the safety of existing JSON reports.
6. Validate on the current Fedora host, a narrow terminal, redirected output and synthetic old-machine fixtures. Test the Debian host separately when available. Document actual tests and unknowns.

## Candidate sources for review

- Official distribution install/release documentation; the current catalog contains Debian source links.
- PCI ID Repository: https://pci-ids.ucw.cz/
- USB IDs: https://usb-ids.gowdy.us/
- Linux Hardware Project: https://linux-hardware.org/
- Linux Kernel Driver Database: https://cateee.net/lkddb/
- Intel product specifications: https://www.intel.com/content/www/us/en/ark.html

These are research leads, not a permission to redistribute their contents or proof of compatibility. Record license and evidence scope before any ingestion. Do not upload hardware probes automatically.

## Acceptance

Full lint and tests green, clean output on Fedora, no regressions to report safety or legacy commands, explicit source provenance and missing-data handling. Keep work on experimental/fastfetch-core; no main merge or release without review. Prioritize a coherent working slice over additional unvalidated features.

# Local overview and detailed inventory

[Português do Brasil](../pt-BR/fetch.md) · [Assessment](assess.md)

Run `nmlb` or `nmlb fetch` for a single local overview. Neither waits for input or saves a report. UTF-8 terminals at 60 columns or more display filled vertical N/M/L/B letters beside the four hardware groups. Compact ASCII is used from 48 to 59 columns and on non-UTF-8 streams; smaller terminals use the full width for text. The actual terminal size takes precedence over the COLUMNS environment variable. Redirected output uses 80 columns, without color or IP addresses. Use `NO_COLOR=1` or `--no-color` to disable terminal colors.

- `nmlb info` shows the deeper inventory, data sources and all 22 local workload screens. `nmlb --verbose` adds technical evidence, image requirements and references.
- `nmlb menu` opens interactive actions. Choose 1 to analyze, 2 to choose a reuse area with examples, local capacity budgets and next tests, 3 to name and save the current inventory, 4 to open a saved or external file, 5 for the public hardware contribution form, 6 for language or 0 to exit. Enter alone does not exit. Importing does not initiate a local scan. A local snapshot is collected on demand and reused until you choose 1. The overview summarizes all 22 profiles in five areas; option 2 expands only the chosen area without repeating the inventory. Manual entry remains available through `nmlb manual`; the [recovery guide](recovery.md) remains in the documentation. Full technical evidence requires `--verbose`.
- `nmlb check`, `scan`, `manual` and `assess` keep their existing output options. See [report handling](scan.md).

## Reading the overview

The examples grouped by outcome use [local screening budgets](../../nmlb/workloads.py). They are starting points for trials. A limitation names a resource below budget. Verify means evidence is missing. A candidate still needs a real workload test. Screened network uses need a bound driver and an active link, which can be Wi-Fi. This does not prove Internet access. A CPU virtualization flag does not establish firmware or hypervisor readiness. Game and graphics API compatibility requires application-specific checks. A critical disk finding blocks workload suggestions.

Image comparisons use separate documented criteria. The overview favors the 64-bit Debian installer when it qualifies for the same modes. Disk capacities are never summed. Root filesystem space available to this process may be unrelated to the intended installation disk.

## Privacy and sources

On a terminal, the overview and inventory may show local RFC1918 primary IPv4 and IPv6 ULA addresses associated with physical interfaces in the current process's network namespace. Virtual bridges are excluded; addresses on VPNs or virtual LANs may be omitted. The IPv4 query uses a local interface ioctl and IPv6 uses procfs; no packets or external IP services are used. The reader is skipped for redirected stdout and known SSH sessions. Terminal recording, screen sharing or an undetected remote session can still reveal these values. Use redirected output before sharing. These observations never enter a report.

The native view combines the Linux inventory with selected sysfs board, USB vendor/product and CPU0 frequency attributes plus filesystem statistics. No device serial or USB contents are requested by the supplementary native reader. Unavailable inventory fields are omitted from the live overview and info view; unknown facts remain in versioned reports and technical evidence. Safety-relevant uncertainty remains in the attention section. PSU model identification is not implemented, so no placeholder is shown.

[Fastfetch](https://github.com/fastfetch-cli/fastfetch) is an optional, separately installed [MIT-licensed executable](https://github.com/fastfetch-cli/fastfetch/blob/2.72.0/LICENSE). No code or ID dataset is bundled. NMLB runs it as a regular user with a fixed configuration and isolated temporary home. The limit is eight seconds and 1 MiB of combined stdout and stderr. It may read additional metadata internally. Only selected values are displayed. Missing, failed or privileged invocations fall back to native collection. Neither Fastfetch nor the live view changes the versioned hardware inventory or verdicts. SMART queries stay disabled.

The main view retains system, CPU, memory, firmware and driver fields, with vertical letters at 48 columns and above. Raw USB IDs remain in the detail view. The initial processor catalog contains independently encoded Intel specifications; these are display-only, not detected machine capabilities or evidence of motherboard upgrade support. All workload names are retained in grouped results.

English is the default regardless of system locale. Use `nmlb --lang pt-BR` or explicitly set `NMLB_LANG=pt-BR`. The pipx experimental suffix is reflected in the overview footer. Workload examples identify possible software to investigate, not verified installation compatibility; local resource budgets are still heuristics. Virtualization, backup/NAS and media workloads require additional verification. For example, Pi-hole publishes its own [hardware and operating-system prerequisites](https://docs.pi-hole.net/main/prerequisites/), which must be checked separately.

The device-name catalog resolves exact bus/vendor/product IDs to known hardware families. The display falls back to the observed IDs when no record exists. A known name does not certify link speed or driver compatibility.

Opening a saved report from the menu uses the same grouped overview and reuse estimates, with the report nickname and collection time. No current-host Fastfetch, filesystem, network address or hardware observations are merged into an imported report.

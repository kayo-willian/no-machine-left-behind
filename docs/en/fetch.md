# Local overview and detailed inventory

Run `nmlb` for the local inventory, a compact summary and the interactive menu. With redirected input or output it prints the summary and exits. Use `nmlb info` for hardware inventory only and `nmlb check` for a noninteractive assessment. Fastfetch is optional. Private IPs can appear on a local terminal. Redirect output before sharing.

## Interactive menu

- **1** Explore reuse options
- **2** Detailed hardware inventory
- **3** Hardware improvements
- **4** Operating system recommendations
- **5** Save hardware report
- **6** Open saved report
- **7** Contribute hardware information
- **8** Change language
- **0** Exit

The first screen contains only hardware, broad light-use roles and concise limitations. Select a category, group and application to view a scenario assessment. Upgrade suggestions and OS advice are separate actions. The initial hardware overview is collected once per interactive session. Saving a report through option 5 performs a fresh collection; reuse and upgrade views can also consult current resource observations. The legacy `nmlb menu` alias behaves like `nmlb`; `nmlb fetch` prints a one-shot summary. Neither alias is needed for normal use. Use `--verbose` for detailed evidence.

## Privacy and sources

On a terminal, the overview and inventory may show local RFC1918 primary IPv4 and IPv6 ULA addresses associated with physical interfaces in the current process's network namespace. Virtual bridges are excluded; addresses on VPNs or virtual LANs may be omitted. The IPv4 query uses a local interface ioctl and IPv6 uses procfs; no packets or external IP services are used. The reader is skipped for redirected stdout and known SSH sessions. Terminal recording, screen sharing or an undetected remote session can still reveal these values. Use redirected output before sharing. These observations never enter a report.

The native view combines the Linux inventory with selected sysfs board, USB vendor/product and CPU0 frequency attributes plus filesystem statistics. No device serial or USB contents are requested by the supplementary native reader. Unavailable fields are omitted from the live overview; the detailed inventory explicitly notes unavailable motherboard model and memory module information; unknown facts remain in versioned reports and technical evidence. Safety-relevant uncertainty remains in the attention section. PSU model identification is not implemented, so no placeholder is shown.

[Fastfetch](https://github.com/fastfetch-cli/fastfetch) is an optional, separately installed [MIT-licensed executable](https://github.com/fastfetch-cli/fastfetch/blob/2.72.0/LICENSE). No code or ID dataset is bundled. NMLB runs it as a regular user with a fixed configuration and isolated temporary home. The limit is eight seconds and 1 MiB of combined stdout and stderr. It may read additional metadata internally. Only selected values are displayed. Missing, failed or privileged invocations fall back to native collection. Selected Fastfetch observations can enter the optional saved inventory snapshot, but do not change the structured assessment facts or verdicts. SMART queries stay disabled.

The main view retains system, CPU, memory, firmware and driver fields, with vertical letters at 48 columns and above. Raw USB IDs remain in the detail view. The initial processor catalog contains independently encoded Intel specifications; these are display-only, not detected machine capabilities or evidence of motherboard upgrade support. Application assessments are available in the reuse catalog.

English is the default regardless of system locale. Use `nmlb --lang pt-BR` or explicitly set `NMLB_LANG=pt-BR`. Workload examples identify possible software to investigate, not verified installation compatibility; local resource budgets are still heuristics. Virtualization, backup/NAS and media workloads require additional verification. For example, Pi-hole publishes its own [hardware and operating-system prerequisites](https://docs.pi-hole.net/main/prerequisites/), which must be checked separately.

The device-name catalog resolves exact bus/vendor/product IDs to known hardware families. The display falls back to the observed IDs when no record exists. A known name does not certify link speed or driver compatibility.

Opening a new saved report shows its nickname, collection time and component inventory menu. Older reports use the compact overview. No current-host Fastfetch, filesystem, network address or hardware observations are merged into an imported report.

## Extended hardware inventory

Select **2** in the interactive menu, then **1** for everything or a specific component (2–12). `nmlb info` prints all sections without the logo or menu. Only `nmlb info --verbose` includes source annotations and manufacturer references. The inventory groups CPU features and caches, motherboard/firmware, memory, storage, graphics, network, virtualization, battery, thermal sensors and PCI/USB devices. Local RAM/swap usage, root occupancy, shell version and physical monitor size are shown when available. Optional Fastfetch supplies memory module/slot details, monitor dimensions and GPU memory; OpenGL/Vulkan are probed only in the detailed view. Optional `vainfo` advertises VA-API profiles; this is not an encoding or decoding benchmark. No tool is installed automatically.

For sharing or an AI-assisted review, run `nmlb --no-color info > hardware.txt`. Redirected output excludes private IP addresses. Usernames, hostnames, serial numbers, MAC addresses and UUIDs are intentionally not collected for display; review the file before sharing it. Saving a new report captures a bounded, privacy-filtered snapshot of the detailed inventory. Missing sensors, firmware fields or device capabilities are not invented. CPU manufacturer specifications are not measured power; KVM permissions are not a virtualization test. Disk SMART queries remain disabled pending physical validation, so SMART temperature, power-on hours and health may be unavailable. No sudo is requested.

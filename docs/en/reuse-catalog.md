# Application reuse catalog (preview)

The catalog is organized into ten areas and 29 groups. Open `nmlb menu`, select 2, then choose an area, a group and an application. The screen displays one application at a time. The overview summarizes hardware screening, not verified compatibility.

- Plan: the declared preliminary hardware checks do not reveal an unresolved issue; the workload and software version still need sizing.
- Verify: at least one relevant hardware observation is missing, including a target disk when storage matters.
- Limited: a detected observation is below a local screening target, not necessarily an upstream minimum.
- Storage alert: a critical storage finding exists; investigate before use.

The 64-bit and two-Ethernet checks are local target assumptions, not universal software requirements. Graphics driver presence does not prove API or codec support. CPU virtualization flags do not prove access to a working hypervisor. Current root free space is an observation, not a selected installation target. The catalog does not activate SMART or run benchmarks.

Each profile records workload factors in English and Brazilian Portuguese. Some closely related tools share a planning profile; their individual version requirements are not verified. The Prometheus calculator estimates compacted sample data using the official 1-2 bytes/sample guidance; WAL, index, head block and operating margin are excluded. Official documentation is linked for selected priority applications. Penguin Scripts links are references only; nothing is downloaded or installed.

Recommended builds are planning checklists, not aggregate resource estimates. Existing JSON machine and assessment schemas remain unchanged. The legacy verbose assessment remains available pending migration.

Additional workload calculators cover Zabbix value rate, PostgreSQL partial memory allocation, Jellyfin direct-play bandwidth and identical VM allocation. Inputs are user-selected scenarios, not upstream minimums or measured capacity.

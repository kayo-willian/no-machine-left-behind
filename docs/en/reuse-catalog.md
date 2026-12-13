# Scenario-based reuse assessment

[Português do Brasil](../pt-BR/reuse-catalog.md) · [Menu and usage](usage.md) · [Assessment](assess.md)

Open `nmlb`, select 1, then an area, group and application. Each of the 157 existing profiles has a stated light-use scenario and an independently authored local planning budget for total usable host RAM (including a host allowance), physical cores and free space on the current root. Selected file/media services also have a link-speed target. These are not vendor minimums, benchmarks, or guarantees. The budget is for one scenario at a time; build profiles are explicit combined scenarios, not automatic sums. Actual OS, dependencies and software version still matter.

The compact machine overview names broad light-use roles; individual applications, upgrades and OS candidates are available in separate menu actions. No new OS should be installed merely because the host is old. Arch Linux and other distributions can be assessed without Penguin Scripts.

- Suitable: measured resources meet the stated scenario; check disk integrity and software availability separately.
- Suitable with checks: resources meet the scenario, but an additional relevant capability/dependency needs validation.
- Limited: a known resource or local target is below the scenario budget.
- Inconclusive: necessary capacity measurement is missing.
- Storage alert: an existing critical storage finding takes priority.

Root free space is not total disk capacity and does not prove data volume suitability. No SMART query, network throughput test, driver/API probe or benchmark is enabled here. A 100 Mb/s link has a theoretical upper bound of 12.5 MB/s before overhead. GPU/codec, hypervisor, application version and dependent service checks remain conditional. Saved reports do not borrow local live free space.

Official references are optional menu actions. Grouped profiles may link one representative project's documentation; some groups have no link. Penguin Scripts is offered only for entries with an existing script and exact documented targets: Debian 13, Ubuntu 26.04 LTS and Fedora 45 on x86-64. Distribution derivatives and rolling releases are not inferred from ID_LIKE. The user can consult upstream instructions on other systems. NMLB never downloads or executes scripts.

Calculators for Prometheus, Zabbix, PostgreSQL, Jellyfin and VMs remain available as scenario helpers; they are not full production sizing. Official references are stored in the catalog, with verified priority documentation for Samba, Nginx, Prometheus, Zabbix, PostgreSQL and Jellyfin. Other reference URLs and local budgets still need a version-by-version audit. Machine and assessment JSON schemas remain unchanged.

<div align="center">

<img src="assets/nmlb-banner.png" width="100%" alt="NMLB: a vintage computer with Tux, power symbol and repair tools in yellow, black and red">

# NO MACHINE LEFT BEHIND

**Not dead. Just forgotten.**

<a href="docs/en/scan.md"><img src="assets/badges/platform.svg" alt="GNU/Linux"></a>
<a href="pyproject.toml"><img src="assets/badges/python.svg" alt="Python 3.11+"></a>
<a href="LICENSE"><img src="assets/badges/license.svg" alt="GPL-3.0"></a>
<img src="assets/badges/runtime.svg" alt="Offline runtime">

[![CI](https://github.com/kayo-willian/no-machine-left-behind/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/kayo-willian/no-machine-left-behind/actions/workflows/ci.yml)

[English](README.md) · [Português do Brasil](README.pt-BR.md)

</div>

## About

A personal GNU/Linux toolkit for hardware detection, system assessment and repurposing legacy computers. NMLB inspects hardware, evaluates potential uses and saves reports. It runs offline, without third-party runtime dependencies or automatic system installation.

## Quick start

On GNU/Linux with Python 3.11+, Git and pipx installed:

```bash
pipx install git+https://github.com/kayo-willian/no-machine-left-behind.git@main
nmlb
```

To reinstall the latest development revision:

```bash
pipx uninstall nmlb
pipx install git+https://github.com/kayo-willian/no-machine-left-behind.git@main
```

Use `pipx install .` from a trusted local checkout if developing. Installation may require network access; runtime works offline.

Run `nmlb` for the local inventory, a compact summary and the interactive menu. With redirected input or output it prints the summary and exits. Use `nmlb info` (or menu option 2) for the full technical hardware inventory and `nmlb check` for a noninteractive assessment. Fastfetch is optional. Private IPs can appear on a local terminal. Redirect output before sharing.

[Overview and privacy](docs/en/fetch.md) · [Knowledge records](nmlb/knowledge/sources.json)

[Installation and hardware collection](docs/en/scan.md) · [Assessment](docs/en/assess.md) · [Manual input](docs/en/manual.md) · [Recovery workflows](docs/en/recovery.md) · [Verification](docs/verification.md)

[Application reuse catalog](docs/en/reuse-catalog.md)

## What NMLB offers

- Compact hardware overview and a detailed inventory organized by component.
- 157 reuse profiles in 10 areas and 29 groups, including servers, networking, monitoring and virtualization.
- Scenario-based capacity estimates, hardware improvements and operating system recommendations.
- Offline manual hardware entry, versioned reports and local report library.
- Optional upstream documentation and Penguin Scripts references on supported systems.

The estimates are planning guidance, not performance benchmarks or compatibility guarantees. Active SMART is disabled pending physical verification. No software or operating system is installed by NMLB.

## Commands

| Command | Purpose |
| --- | --- |
| `nmlb` | Overview and interactive menu |
| `nmlb info` | Complete hardware inventory |
| `nmlb info --verbose` | Inventory with sources |
| `nmlb check` | Noninteractive assessment |
| `nmlb scan` | Save machine JSON |
| `nmlb assess machine.json` | Evaluate a saved machine |
| `nmlb manual` | Enter hardware manually |
| `nmlb --help` | Command help |

Use `nmlb --lang pt-BR` for Brazilian Portuguese. For a shareable text inventory, run `nmlb --no-color info > hardware.txt` and review it before sharing.

## Contributing

Public contributions are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md), [architecture](docs/en/architecture.md), [Code of Conduct](CODE_OF_CONDUCT.md) and [Security policy](SECURITY.md). Coding assistants should follow [AGENTS.md](AGENTS.md) and [CODEX.md](CODEX.md).

Report bugs, hardware observations and feature proposals through [GitHub Issues](https://github.com/kayo-willian/no-machine-left-behind/issues/new/choose). Upstream development is on `main`. See [verification](docs/verification.md) for actual test coverage and remaining limitations.

## Inspiration

Old hardware. Kanye West. *Kill Bill*.

<div align="center"><sub>Work in progress · GNU/Linux only</sub></div>

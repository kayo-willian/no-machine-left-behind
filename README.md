<div align="center">

<img src="assets/nmlb-banner.png" width="100%" alt="NMLB: a vintage computer with Tux, power symbol and repair tools in yellow, black and red">

# NO MACHINE LEFT BEHIND

**Not dead. Just forgotten.**

<a href="docs/en/usage.md"><img src="assets/badges/platform.svg" alt="GNU/Linux"></a>
<a href="pyproject.toml"><img src="assets/badges/python.svg" alt="Python 3.11+"></a>
<a href="LICENSE"><img src="assets/badges/license.svg" alt="GPL-3.0"></a>
<img src="assets/badges/runtime.svg" alt="Offline runtime">

<a href="https://github.com/kayo-willian/no-machine-left-behind/releases/tag/v0.1.0"><img src="assets/badges/release.svg" alt="Release v0.1.0"></a>
<a href="docs/verification.md"><img src="assets/badges/tested.svg" alt="Tested on Fedora 45 and Debian 13"></a>

<a href="README.pt-BR.md"><img src="assets/badges/lang-pt.svg" alt="Português do Brasil"></a>

</div>

[Quick start](#quick-start) · [Documentation](#documentation) · [Contributing](#contributing)

## About

No Machine Left Behind (NMLB) is a personal open-source GNU/Linux toolkit for understanding and repurposing old computers. It identifies hardware, highlights limitations and suggests practical uses, from lightweight desktops to home servers, networking and monitoring.

NMLB reads Linux hardware information and compares it with documented requirements and planning estimates. It runs offline as a regular user, with no third-party Python runtime dependencies. It never installs operating systems or applications for you.

<div align="center">

<img src="assets/screenshots/nmlb-fedora-overview.png" width="100%" alt="NMLB running on Fedora Linux 45">

<sub>Local hardware overview on Fedora 45.</sub>

</div>

<div align="center">

<img src="assets/screenshots/nmlb-reuse-menu.png" alt="NMLB interactive menu and practical reuse categories">

<sub>Interactive menu and reuse options.</sub>

</div>

### Tested on real hardware

<div align="center">

<img src="assets/screenshots/nmlb-debian-overview.jpg" width="34%" alt="NMLB inventory and menu on Debian 13"> <img src="assets/screenshots/nmlb-debian-laptop.png" width="60%" alt="Older Positivo laptop running NMLB on Debian 13">

<sub>Positivo laptop with an Intel Atom x5-Z8350 and 2 GB of RAM, running Debian 13.</sub>

</div>

## Quick start

Open a terminal on the computer you want to examine. You need **Python 3.11 or newer**. Choose only the commands for your distribution.

**Debian 12/13 or Ubuntu 24.04 LTS and newer:**

```bash
sudo apt update
sudo apt install python3 python3-venv git pipx
```

**Fedora:**

```bash
sudo dnf install python3 git pipx
```

Check the Python version:

```bash
python3 --version
```

If it is 3.11 or newer, install the [stable release](https://github.com/kayo-willian/no-machine-left-behind/releases/tag/v0.1.0) as your regular user:

```bash
pipx install "git+https://github.com/kayo-willian/no-machine-left-behind.git@v0.1.0"
pipx ensurepath
```

Close and reopen the terminal, then run:

```bash
nmlb
```

Fastfetch is optional. Installation needs Internet access; normal use works offline. If Python is too old, pipx is unavailable, or you prefer to run without installing NMLB, see the [complete installation guide](docs/en/usage.md).

## What you can do

- Inspect hardware in 11 categories and identify practical reuse options.
- Explore hardware upgrades and operating system recommendations.
- Save detailed hardware reports, then reopen or import them without scanning the receiving computer.

| Command | Purpose |
| --- | --- |
| `nmlb` | Interactive menu |
| `nmlb info` | Complete hardware inventory |
| `nmlb check` | Noninteractive assessment |
| `nmlb scan` | Save a JSON report |
| `nmlb assess machine.json` | Assess a saved report |
| `nmlb --lang pt-BR` | Brazilian Portuguese |

Tested on physical Fedora 45 and Debian 13 x86-64 systems. Recommendations are estimates, not compatibility guarantees; active SMART collection remains disabled. Review reports before sharing.

## Documentation

[Installation and usage](docs/en/usage.md) · [Reuse catalog](docs/en/reuse-catalog.md) · [Reports](docs/en/reports.md) · [Recovery](docs/en/recovery.md) · [Verification](docs/verification.md)

## Contributing

[Contribution guide](CONTRIBUTING.md) · [Open an issue](https://github.com/kayo-willian/no-machine-left-behind/issues/new/choose) · [Security policy](SECURITY.md)

## Inspiration

Old hardware. Kanye West. *Kill Bill*. Fastfetch.

<div align="center"><sub>GNU/Linux · GPL-3.0 · Open source</sub></div>

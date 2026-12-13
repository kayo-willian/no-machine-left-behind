# Installation and usage

[Back to README](../../README.md) · [Português do Brasil](../pt-BR/usage.md)

## 1. Check the old computer

NMLB needs a running GNU/Linux system and Python 3.11 or newer. It is not a bootable operating system or a hardware repair utility. Open a terminal on the machine you want to inspect and run:

```bash
cat /etc/os-release
uname -m
python3 --version
```

If Python is missing, proceed to the next step. Physical acceptance currently covers Fedora 45 and Debian 13 on x86-64; other distributions and architectures may work but are not yet established by physical tests.

## 2. Install the prerequisites

Choose your distribution, not both. These commands install distribution packages and require administrator access. NMLB itself does not need sudo.

Debian 12/13 and Ubuntu 24.04 LTS or newer:

```bash
sudo apt update
sudo apt install python3 python3-venv git pipx
```

Fedora:

```bash
sudo dnf install python3 git pipx
```

For other distributions, use their documented package manager to obtain Python 3.11+, virtual environment support, Git and pipx. Package availability depends on the distribution version.

Run `python3 --version` again. If the system only offers Python 3.10 or earlier, do not replace or remove its system Python. Consider a supported newer lightweight distribution if appropriate, or use a separately installed, trusted Python 3.11+ interpreter supported by your distribution. NMLB cannot run on Python 3.10 or older. If a suitable interpreter is already available as `python3.11`, for example, use `pipx install --python python3.11 "git+https://github.com/kayo-willian/no-machine-left-behind.git@v0.1.0"`, then continue with `pipx ensurepath` in step 3.

## 3. Install the stable release

```bash
pipx install "git+https://github.com/kayo-willian/no-machine-left-behind.git@v0.1.0"
pipx ensurepath
```

Close and reopen the terminal so the user executable directory enters PATH. Then check and start:

```bash
nmlb --version
nmlb
```

Do not use sudo with pipx or NMLB. pipx isolates the installed application; installation may download Python build tooling even though NMLB has no external runtime libraries. After installation, the program runs offline.

## 4. Alternatives for limited systems

### Run from source without pipx or an application installation

With Python 3.11+ and Git:

```bash
git clone --branch v0.1.0 --depth 1 https://github.com/kayo-willian/no-machine-left-behind.git
cd no-machine-left-behind
python3 -B -m nmlb
```

Without Git, download the source ZIP or tar.gz from the [release page](https://github.com/kayo-willian/no-machine-left-behind/releases/tag/v0.1.0), extract it into your home directory and open a terminal in the extracted directory containing `pyproject.toml`. Run `python3 -B -m nmlb`. You can download and transfer the archive from another computer if the old machine has no Internet access. Use a suitable Python interpreter on the target machine. No pipx, pip or build installation is needed for this source-only mode.

### Install in a virtual environment

From the extracted or cloned source directory, with venv support and Internet access for build dependencies:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install .
.venv/bin/nmlb
```

Run the command from the project directory, or activate the environment with `. .venv/bin/activate`. Do not install into the system Python with sudo pip.

## 5. First use

| Menu | Action |
| --- | --- |
| 1 | Explore reuse options |
| 2 | Detailed hardware inventory |
| 3 | Hardware improvements |
| 4 | Operating system recommendations |
| 5 | Save a hardware report |
| 6 | Open or import a saved report |
| 7 | Contribute hardware information |
| 8 | Change language |
| 0 | Exit |

In option 2 or a newly saved report, select 1 for the complete inventory or 2–12 for a category. Reports are stored under your configured Documents directory in `NMLB/reports`, falling back to `~/NMLB/reports`. Opening a saved report uses the captured data, not the receiving machine.

```bash
nmlb info
nmlb check
nmlb scan --label "Lab PC"
nmlb --lang pt-BR
nmlb --help
```

For sharing, use `nmlb --no-color info > hardware.txt`. Local interactive displays can include private IPs; redirected output and saved snapshots exclude those addresses. Review reports and labels before sharing. NMLB does not upload them.

## 6. Optional Fastfetch

[Fastfetch](https://github.com/fastfetch-cli/fastfetch) supplements the native Linux inventory with selected system, display and graphics details. It is not required. Install it only if available in your distribution's repositories, for example `sudo dnf install fastfetch` on Fedora, or consult its [official instructions](https://github.com/fastfetch-cli/fastfetch#installation). NMLB uses its native collector when the optional tool is unavailable. No optional tool is installed automatically.

## 7. Update or uninstall

To switch to a newer stable release, find its tag on the [releases page](https://github.com/kayo-willian/no-machine-left-behind/releases) and replace v0.1.0 in the install command. Remove the pipx installation first:

```bash
pipx uninstall nmlb
```

Reinstall with the desired tag using step 3. To try the development version, replace the tag with `main`; it may change before release. Removing the pipx application does not remove the separate report library. Back up reports before deleting them.

## 8. Troubleshooting

- **nmlb: command not found:** run `pipx list`, `pipx ensurepath`, then reopen the terminal.
- **Python too old:** use a supported interpreter or the source-only option with Python 3.11+. The source-only option does not bypass the Python requirement.
- **pipx unavailable:** use the source-only mode or venv alternative above.
- **No menu:** use an interactive terminal or SSH session with a TTY. Redirected input/output prints a summary instead.
- **Missing hardware details:** firmware, drivers and permissions can limit available data. Active SMART collection is disabled. Missing values are not proof of failure.

[Hardware collection](scan.md) · [Inventory and privacy](fetch.md) · [Assessment](assess.md) · [Reports](reports.md) · [Architecture](architecture.md) · [Verification](../verification.md)

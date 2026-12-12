"""Experimental, display-only integration with the upstream C Fastfetch engine."""

import json
import os
import selectors
import signal
import subprocess
import tempfile
import textwrap
import time
from pathlib import Path

from .collectors.common import description
from .summary import hardware, size, summary

LIMIT = 1024 * 1024
TIMEOUT = 8
BINARIES = (Path("/usr/bin/fastfetch"), Path("/usr/local/bin/fastfetch"))
MODULES = (
    "OS",
    "Kernel",
    "Uptime",
    "Packages",
    "Display",
    "DE",
    "WM",
    "Shell",
    "Terminal",
    "Board",
    "Bios",
    "CPU",
    {"type": "GPU", "detectionMethod": "pci", "driverSpecific": False},
    "Memory",
    {"type": "Swap", "separate": False},
    {"type": "Disk", "folders": "/", "useAvailable": True},
    "PhysicalMemory",
)

# ASCII sampling of the original NMLB artwork, including its red accents.
LOGO = (
    "                      OO",
    "               oOOoo@O++O@ooo",
    "            O@@@@@o@O ++ O@o@@@@O",
    "         oO@@@Oo  o@O oo O@ooO@@@@@o o",
    "        O@@Oo oooooO@@OO@@o     o@@@@@",
    "      o@@O  O@OoooooooOOo ooOooooo@@@@",
    "     o@@o O@@@ o@@@@@@@@@@@@@@@oO  oOOoO",
    "    o@@o @@@@@ o@@O@@O@@@O@@O@@OO    o@@O",
    "    @@o o@@Oo@ O@O@@@OOoO@@@@@@OoO    O@@o",
    "    @@  O@OOoO @@@@@@@   O@@@@@@ O     @@O",
    "    @O  OOOOoo @@@@O@O   O@O@@@@o@     O@O",
    "    @O  @@Oooo @@@@  oOOO  o@@@@o@o    O@O",
    "   oOO  @@@OOo OOOOOOoOOOoOOOOOOooo    @@o",
    "   o@@@ooO@@@OooOOOo ooO@@@@@@ooo@O  @@O@",
    "   oO@@Oo@@@O@O@O@OOOOOOOOOOO@O@@@@o@O@@",
    "     oOO@@oo@OoOoOOOoOoOOOOOOo@@o++@OO@",
    "      O@@OoOOOOOOOOOOOOOOOOOOOO++++O@@O",
    "      O@@@@@@@@O@@@@@@@@@@@@@O+++O@@@O@O",
    "     o@@@o o@@Oo@@O   O@@@ O@@ o  o@@@@@@Oo",
    "     @@@@@ @@@o@@@@Oo@@@@@O@@O    @@@OO@@@o",
    "    o@@@@@@@@OO@@@@@@@@@@o@@@    O@@@@@@@O",
    "    @@@o@@@@@o@@@o@@@O@@OO@@@OOOo@@@Oo@@@O",
    "   oO@O o@@@OO@@o oo O@@o@@@@@@@O@@@@@@@O",
    "     +++++++++++++++++++++++++++++++++++",
    "       Not dead. Just forgotten.",
)


def capture(argv, directory):
    """Limit runtime and total output; terminate the process group on failure."""
    deadline = time.monotonic() + TIMEOUT
    output = bytearray()
    budget = LIMIT
    env = {
        "PATH": "/usr/bin:/bin",
        "LC_ALL": "C",
        "HOME": os.environ.get("HOME", str(directory)),
        "XDG_CONFIG_HOME": str(directory),
        "XDG_CACHE_HOME": str(directory),
        "XDG_DATA_HOME": str(directory),
    }

    # Only local graphical-session context, never arbitrary Fastfetch config.
    for key in (
        "XDG_RUNTIME_DIR",
        "WAYLAND_DISPLAY",
        "XDG_CURRENT_DESKTOP",
        "XDG_SESSION_TYPE",
        "DESKTOP_SESSION",
        "TERM",
        "COLORTERM",
    ):
        if os.environ.get(key):
            env[key] = os.environ[key]
    if os.environ.get("DISPLAY", "").startswith(":"):
        env["DISPLAY"] = os.environ["DISPLAY"]

    def remaining():
        seconds = deadline - time.monotonic()
        if seconds <= 0:
            raise TimeoutError
        return seconds

    with (
        selectors.DefaultSelector() as poll,
        subprocess.Popen(
            argv,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            shell=False,
            start_new_session=True,
            cwd=directory,
            env=env,
        ) as process,
    ):
        try:
            poll.register(process.stdout, selectors.EVENT_READ)
            poll.register(process.stderr, selectors.EVENT_READ)
            while poll.get_map():
                events = poll.select(remaining())
                if not events:
                    raise TimeoutError
                for key, _ in events:
                    chunk = os.read(key.fd, min(budget + 1, 65536))
                    if not chunk:
                        poll.unregister(key.fd)
                        continue
                    budget -= len(chunk)
                    if budget < 0:
                        raise ValueError
                    if key.fileobj is process.stdout:
                        output.extend(chunk)
            if process.wait(timeout=remaining()):
                raise ValueError
            return bytes(output)
        except BaseException:
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            raise


def mapping(value):
    return value if isinstance(value, dict) else {}


def sequence(value):
    return value[:64] if isinstance(value, list) else []


def positive(value):
    return value if type(value) is int and 0 < value < 2**63 else None


def nonnegative(value):
    return value if type(value) is int and 0 <= value < 2**63 else None


def safe(value):
    if not isinstance(value, str):
        return ""
    try:
        return description(value)[:100]
    except ValueError:
        return ""


def parse_extra(data):
    """Extract only named display fields; never retain raw Fastfetch JSON."""
    if len(data) > LIMIT:
        raise ValueError
    doc = json.loads(data)
    if not isinstance(doc, list):
        raise ValueError
    modules = {}
    for item in sequence(doc):
        if not isinstance(item, dict) or not isinstance(item.get("type"), str):
            continue
        key = item["type"].casefold()
        if key in modules:
            raise ValueError
        if "error" not in item:
            modules[key] = item.get("result")
    rows = []
    system = mapping(modules.get("os"))
    os_name = safe(system.get("prettyName")) or safe(system.get("name"))
    if os_name:
        rows.append(("fetch_os", os_name))
    uptime = nonnegative(mapping(modules.get("uptime")).get("uptime"))
    if uptime is not None:
        minutes = uptime // 60000
        rows.append(
            (
                "fetch_uptime",
                f"{minutes // 1440}d {minutes // 60 % 24}h {minutes % 60}m",
            )
        )
    packages = mapping(modules.get("packages"))
    counts = []
    for name in (
        "rpm",
        "dpkg",
        "pacman",
        "flatpakSystem",
        "flatpakUser",
        "snap",
        "apk",
    ):
        count = positive(packages.get(name))
        if count:
            counts.append(f"{count} ({name})")
    if counts:
        rows.append(("fetch_packages", ", ".join(counts)))
    for module, key in (
        ("shell", "fetch_shell"),
        ("de", "fetch_desktop"),
        ("wm", "fetch_wm"),
        ("terminal", "fetch_terminal"),
    ):
        item = mapping(modules.get(module))
        name = safe(item.get("prettyName")) or safe(item.get("processName"))
        text = " ".join(
            filter(
                None, (name, safe(item.get("version")), safe(item.get("protocolName")))
            )
        )
        if text:
            rows.append((key, text))
    for item in sequence(modules.get("display"))[:8]:
        item = mapping(item)
        pixels = mapping(item.get("output"))
        width = positive(pixels.get("width"))
        height = positive(pixels.get("height"))
        if width and height:
            hz = pixels.get("refreshRate")
            rate = f" @ {hz:g} Hz" if type(hz) in (int, float) and 0 < hz < 1000 else ""
            name = safe(item.get("name"))
            rows.append(("fetch_display", f"{name} {width}x{height}{rate}".strip()))
    kernel = mapping(modules.get("kernel"))
    board = mapping(modules.get("board"))
    bios = mapping(modules.get("bios"))
    for key, values in (
        ("fetch_kernel", (kernel.get("release"), kernel.get("architecture"))),
        ("fetch_board", (board.get("vendor"), board.get("name"))),
        ("fetch_bios", (bios.get("type"), bios.get("vendor"), bios.get("version"))),
    ):
        text = " · ".join(filter(None, map(safe, values)))
        if text:
            rows.append((key, text))
    frequency = mapping(mapping(modules.get("cpu")).get("frequency"))
    maximum = positive(frequency.get("max"))
    if maximum:
        rows.append(("fetch_cpu_frequency", f"{maximum} MHz"))
    for gpu in sequence(modules.get("gpu"))[:8]:
        gpu = mapping(gpu)
        text = " · ".join(
            filter(
                None,
                (
                    safe(gpu.get("vendor")),
                    safe(gpu.get("name")),
                    safe(gpu.get("driver")),
                    safe(gpu.get("type")),
                ),
            )
        )
        if text:
            freq = positive(gpu.get("frequency"))
            if freq:
                text += f" · {freq} MHz"
            rows.append(("fetch_gpu", text))
    memory = mapping(modules.get("memory"))
    swap = modules.get("swap")
    if isinstance(swap, list):
        parts = [mapping(part) for part in sequence(swap)]
        totals = [nonnegative(part.get("total")) for part in parts]
        used = [nonnegative(part.get("used")) for part in parts]
        if all(v is not None for v in totals + used):
            swap = {"total": sum(totals), "used": sum(used)}
    swap = mapping(swap)
    for key, value in (("fetch_memory", memory), ("fetch_swap", swap)):
        used = nonnegative(value.get("used"))
        total = nonnegative(value.get("total"))
        if used is not None and total is not None and used <= total:
            rows.append((key, (used, total)))
    for item in sequence(modules.get("disk")):
        item = mapping(item)
        if item.get("mountpoint") != "/":
            continue
        capacity = mapping(item.get("bytes"))
        free = nonnegative(capacity.get("free"))
        total = positive(capacity.get("total"))
        if free is not None and total is not None and free <= total:
            rows.append(("fetch_root", (free, total)))
            filesystem = safe(item.get("filesystem"))
            if filesystem:
                rows.append(("fetch_filesystem", filesystem))
        break
    for item in sequence(modules.get("physicalmemory"))[:16]:
        item = mapping(item)
        capacity = positive(item.get("size"))
        if capacity is not None and item.get("installed") is not False:
            rows.append(("fetch_dimm", (capacity, safe(item.get("type")))))
    return rows


def collect_extra():
    # Do not run a third-party collector with elevated privileges.
    if os.geteuid() == 0:
        return None
    binary = next((p for p in BINARIES if p.is_file() and os.access(p, os.X_OK)), None)
    if binary is None:
        return None
    try:
        with tempfile.TemporaryDirectory(prefix="nmlb-fetch-") as name:
            directory = Path(name)
            config = directory / "config.jsonc"
            config.write_text(json.dumps({"modules": MODULES}), encoding="utf-8")
            output = capture(
                [str(binary), "--config", str(config), "--format", "json"], directory
            )
            return parse_extra(output) or None
    except (OSError, ValueError, RecursionError, subprocess.SubprocessError):
        return None


def extra_lines(rows, msg):
    if not rows:
        return [msg["fetch_unavailable"]]
    lines = [msg["fetch_source"]]
    for key, value in rows:
        if key == "fetch_dimm":
            amount, kind = value
            text = " ".join(filter(None, (size(amount, msg), kind)))
        elif isinstance(value, tuple):
            text = " / ".join(size(part, msg) for part in value)
        else:
            text = value
        lines.append(f"{msg[key]} · {text}")
    return lines


def fetch_view(machine, report, msg, rows, width=100, color=False):
    """Separate the system overview from the existing assessment."""
    logo_width = max(map(len, LOGO))
    beside = width >= 104
    content_width = width - logo_width - 3 if beside else width
    rows = rows or []
    keys = {key for key, _ in rows}
    skip = set()
    for extra, native in (
        ("fetch_os", "os_label"),
        ("fetch_gpu", "display_label"),
        ("fetch_memory", "usable"),
    ):
        if extra in keys:
            skip.add(msg[native])
    overview = []
    for line in hardware(machine, msg):
        label, sep, value = line.partition(" · ")
        if sep and label not in skip:
            overview.append(f"{label}: {value}")
    for line in extra_lines(rows, msg)[1:]:
        overview.append(line.replace(" · ", ": ", 1))

    def colored(text, code):
        return f"\033[{code}m{text}\033[0m" if color else text

    def style_line(line):
        label, sep, value = line.partition(": ")
        return colored(label, "1;33") + sep + value if sep else line

    lines = [
        colored("NO MACHINE LEFT BEHIND", "1;33"),
        "-" * 23,
    ]
    for row in overview:
        for part in textwrap.wrap(row, width=max(24, content_width)):
            lines.append(style_line(part))
    art = []
    for index, row in enumerate(LOGO):
        row = row.ljust(logo_width)
        if color:
            if index == len(LOGO) - 1:
                row = colored(row, "1;33")
            else:
                row = "".join(
                    colored(ch, "1;31" if ch == "+" else "33") if ch != " " else ch
                    for ch in row
                )
        art.append(row)
    if beside:
        output = []
        for index in range(max(len(art), len(lines))):
            left = art[index] if index < len(art) else " " * logo_width
            right = lines[index] if index < len(lines) else ""
            output.append((left + "   " + right).rstrip())
        top = "\n".join(output)
    else:
        top = "\n".join(art) + "\n\n" + "\n".join(lines)
    note = msg["fetch_source"] if rows else msg["fetch_unavailable"]
    assessment = summary(
        machine, report, msg, {}, width, include_hardware=False
    ).decode()
    return top + "\n\n" + note + "\n\n" + assessment

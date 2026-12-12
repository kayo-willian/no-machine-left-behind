"""Experimental, display-only integration with the upstream C Fastfetch engine."""

import json
import os
import selectors
import signal
import subprocess
import tempfile
import time
from pathlib import Path

from .collectors.common import description
from .summary import size, summary

LIMIT = 1024 * 1024
TIMEOUT = 8
BINARIES = (Path("/usr/bin/fastfetch"), Path("/usr/local/bin/fastfetch"))
MODULES = (
    "Kernel",
    "Board",
    "Bios",
    "CPU",
    {"type": "GPU", "detectionMethod": "pci", "driverSpecific": False},
    "Memory",
    {"type": "Swap", "separate": False},
    {"type": "Disk", "folders": "/", "useAvailable": True},
    "PhysicalMemory",
)

# Original text art: CRT, Tux and the NMLB wordmark. No raster image required.
LOGO = (
    r"          .-''''-.",
    r"     ____/   |    \____",
    r"    /    \___|___/     \ ",
    r"   |  .--------------. |",
    r"   |  |     .--.     | |",
    r"   |  |    (o_o)     | |",
    r"   |  |    / V \     | |",
    r"   |  |   /|   |\    | |",
    r"   |  |  (_/   \_)   | |",
    r"   |  |   /_/ \_\    | |",
    r"   |  '--------------' |",
    r"   |_____[__]__________|",
    r"     /_______________\ ",
    r"    /_=_=_=_=_=_=_=_=_\ ",
    "",
    r"   _  _ __  __ _    ___ ",
    r"  | \| |  \/  | |  | _ )",
    r"  | .  | |\/| | |__| _ \ ",
    r"  |_|\_|_|  |_|____|___/",
    r"  =====================",
    " Not dead. Just forgotten.",
)


def capture(argv, directory):
    """Limit runtime and total output; terminate the process group on failure."""
    deadline = time.monotonic() + TIMEOUT
    output = bytearray()
    budget = LIMIT
    env = {
        "PATH": "/usr/bin:/bin",
        "LC_ALL": "C",
        "HOME": str(directory),
        "XDG_CONFIG_HOME": str(directory),
        "XDG_CACHE_HOME": str(directory),
        "XDG_DATA_HOME": str(directory),
    }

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
    base = positive(frequency.get("base"))
    maximum = positive(frequency.get("max"))
    if base or maximum:
        rows.append(
            ("fetch_cpu_frequency", f"{base or '?'} / {maximum or '?'} MHz")
        )
    for gpu in sequence(modules.get("gpu"))[:8]:
        gpu = mapping(gpu)
        text = " · ".join(
            filter(None, (safe(gpu.get("name")), safe(gpu.get("driver"))))
        )
        if text:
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
    """Keep the assessment engine unchanged; render ASCII next to the report."""
    logo_width = max(map(len, LOGO))
    beside = width >= 100
    content_width = width - logo_width - 3 if beside else width
    content = summary(
        machine, report, msg, {}, content_width, extra_hardware=extra_lines(rows, msg)
    ).decode()
    art = []
    for line in LOGO:
        line = line.ljust(logo_width)
        if color and line.strip():
            code = "31" if line.strip().startswith("===") else "33"
            line = f"\033[1;{code}m{line}\033[0m"
        art.append(line)
    if not beside:
        return "\n".join(line.rstrip() for line in art) + "\n\n" + content
    lines = content.splitlines()
    output = []
    for index in range(max(len(art), len(lines))):
        left = art[index] if index < len(art) else " " * logo_width
        right = lines[index] if index < len(lines) else ""
        output.append((left + "   " + right).rstrip())
    return "\n".join(output) + "\n"

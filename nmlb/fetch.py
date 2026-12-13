"""Experimental, display-only integration with the upstream C Fastfetch engine."""

import json
import math
import os
import re
import selectors
import signal
import subprocess
import tempfile
import textwrap
import time
import unicodedata
from pathlib import Path

from .assess import comparisons
from .collectors.common import description
from .device_names import device_name
from .live import SHELL_NAMES
from .model import _check_depth, _unique
from .processors import processor_spec
from .reuse import compact_overview
from .summary import hardware, size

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
    "Terminal",
    "Shell",
    "Host",
    "Board",
    "Bios",
    "CPU",
    {"type": "GPU", "detectionMethod": "pci", "driverSpecific": False},
    "Memory",
    {"type": "Swap", "separate": False},
    {"type": "Disk", "folders": "/", "useAvailable": True},
    {"type": "PhysicalMemory", "showEmptySlots": True},
)

LOGO = (
    "N   N",
    "NN  N",
    "N N N",
    "N  NN",
    "M   M",
    "MM MM",
    "M M M",
    "M   M",
    "L    ",
    "L    ",
    "L    ",
    "LLLLL",
    "BBBB ",
    "B   B",
    "BBBB ",
    "B___B",
)


# Filled letters for UTF-8 terminals; retain compact ASCII for narrower output.
BLOCK_LOGO = (
    "██      ██",
    "████    ██",
    "██ ██   ██",
    "██  ██  ██",
    "██   ██ ██",
    "██    ████",
    "██      ██",
    "██      ██",
    "███    ███",
    "████  ████",
    "██ ████ ██",
    "██  ██  ██",
    "██      ██",
    "██      ██",
    "██        ",
    "██        ",
    "██        ",
    "██        ",
    "██        ",
    "██        ",
    "██████████",
    "████████  ",
    "██      ██",
    "██      ██",
    "████████  ",
    "██      ██",
    "██      ██",
    "████████  ",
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
    _check_depth(data)
    duplicates = []

    def fastfetch_object(pairs):
        # Some Fastfetch versions emit deviceId twice in Vulkan GPU objects.
        # Permit only two identical integer IDs, and verify their location below.
        ids = [value for key, value in pairs if key == "deviceId"]
        if len(ids) != 2:
            return _unique(pairs)
        if not (
            all(type(value) is int and 0 <= value <= 0xFFFFFFFF for value in ids)
            and ids[0] == ids[1]
        ):
            raise ValueError("Invalid duplicate Vulkan deviceId")
        result = _unique([(key, value) for key, value in pairs if key != "deviceId"])
        result["deviceId"] = ids[0]
        duplicates.append(result)
        return result

    doc = json.loads(data, object_pairs_hook=fastfetch_object)

    if not isinstance(doc, list):
        raise ValueError
    allowed = {
        id(gpu)
        for module in doc
        if isinstance(module, dict)
        and isinstance(module.get("type"), str)
        and module["type"].casefold() == "vulkan"
        and "error" not in module
        for gpu in sequence(mapping(module.get("result")).get("gpus"))
        if isinstance(gpu, dict)
    }
    if any(id(obj) not in allowed for obj in duplicates):
        raise ValueError("Unexpected duplicate keys")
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
    shell = mapping(modules.get("shell"))
    shell_name = safe(shell.get("prettyName")) or safe(shell.get("processName"))
    if shell_name.casefold() in SHELL_NAMES:
        rows.append(
            (
                "fetch_shell",
                " ".join(filter(None, (shell_name, safe(shell.get("version"))))),
            )
        )
    for item in sequence(modules.get("display"))[:8]:
        item = mapping(item)
        pixels = mapping(item.get("output"))
        width = positive(pixels.get("width"))
        height = positive(pixels.get("height"))
        if width and height:
            hz = pixels.get("refreshRate")
            rate = (
                f" @ {hz:g} Hz"
                if type(hz) in (int, float) and 0 < hz < 1000 and math.isfinite(hz)
                else ""
            )
            name = safe(item.get("name"))
            physical = mapping(item.get("physical"))
            mm_width = positive(physical.get("width"))
            mm_height = positive(physical.get("height"))
            dimensions = ""
            if (
                mm_width
                and mm_height
                and max(mm_width, mm_height) < 10000
                and not re.search(r'\d+(?:\.\d+)?\s*"', name)
            ):
                dimensions = f' · {math.hypot(mm_width, mm_height) / 25.4:.1f}"'
            display_type = item.get("type")
            if display_type in ("Builtin", "External"):
                dimensions += " · " + display_type
            rows.append(
                ("fetch_display", f"{name} {width}x{height}{rate}{dimensions}".strip())
            )
    kernel = mapping(modules.get("kernel"))
    host = mapping(modules.get("host"))
    model = safe(host.get("name"))
    if model:
        rows.append(
            ("computer", " ".join(filter(None, (safe(host.get("vendor")), model))))
        )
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
            memory = mapping(gpu.get("memory"))
            for memory_type, key in (
                ("dedicated", "inv_gpu_dedicated"),
                ("shared", "inv_gpu_shared"),
            ):
                capacity = positive(mapping(memory.get(memory_type)).get("total"))
                if capacity is not None:
                    rows.append(
                        (key, f"{safe(gpu.get('name'))}: {capacity / 2**30:.2f} GiB")
                    )
    memory = mapping(modules.get("memory"))
    swap = modules.get("swap")
    if isinstance(swap, list):
        parts = [mapping(part) for part in sequence(swap)]
        totals = [nonnegative(part.get("total")) for part in parts]
        used = [nonnegative(part.get("used")) for part in parts]
        if parts and all(v is not None for v in totals + used):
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
    dimms = sequence(modules.get("physicalmemory"))[:32]
    for item in dimms:
        item = mapping(item)
        capacity = positive(item.get("size"))
        if capacity is not None and item.get("installed") is not False:
            rows.append(("fetch_dimm", (capacity, safe(item.get("type")))))
        if item.get("installed") is False:
            locator = safe(item.get("locator"))
            if locator:
                rows.append(("inv_empty_slot", locator))
        if capacity is not None and item.get("installed") is not False:
            fields = [
                safe(item.get("locator")),
                safe(item.get("formFactor")),
                safe(item.get("vendor")),
                safe(item.get("partNumber")),
            ]
            running = positive(item.get("runningSpeed"))
            maximum = positive(item.get("maxSpeed"))
            if running and running <= 20000:
                fields.append(f"{running} MT/s")
            if maximum and maximum <= 20000:
                fields.append(f"max {maximum} MT/s")
            if item.get("ecc") is True:
                fields.append("ECC")
            if any(fields):
                rows.append(("inv_dimm_details", " · ".join(filter(None, fields))))
    opengl = mapping(modules.get("opengl"))
    for key, field in (("inv_opengl", "version"), ("inv_gl_renderer", "renderer")):
        label = safe(opengl.get(field))
        if label:
            rows.append((key, label))
    vulkan = mapping(modules.get("vulkan"))
    version = safe(vulkan.get("apiVersion"))
    if version:
        rows.append(("inv_vulkan", version))
        driver = safe(vulkan.get("driver"))
        if driver:
            rows.append(("inv_vulkan_driver", driver))
        for gpu in sequence(vulkan.get("gpus"))[:8]:
            label = safe(mapping(gpu).get("name"))
            if label:
                rows.append(("inv_vulkan_device", label))
    return rows


def collect_extra(modules=MODULES):
    # Do not run a third-party collector with elevated privileges.
    if os.geteuid() == 0:
        return None
    binary = next((p for p in BINARIES if p.is_file() and os.access(p, os.X_OK)), None)
    if binary is None:
        return None
    try:
        if binary.stat().st_mode & 0o6022:
            return None
        with tempfile.TemporaryDirectory(prefix="nmlb-fetch-") as name:
            directory = Path(name)
            config = directory / "config.jsonc"
            config.write_text(json.dumps({"modules": modules}), encoding="utf-8")
            output = capture(
                [str(binary), "--config", str(config), "--format", "json"], directory
            )
            return parse_extra(output) or None
    except (OSError, ValueError, RecursionError, subprocess.SubprocessError):
        return None


def configured_shell_version(name):
    """Read a known system shell's version, without loading startup files."""
    patterns = {
        "bash": r"GNU bash, version (\d+(?:\.\d+){1,3})",
        "zsh": r"zsh (\d+(?:\.\d+){1,3})",
        "fish": r"fish, version (\d+(?:\.\d+){1,3})",
    }
    if name not in patterns or os.geteuid() == 0:
        return name
    binary = Path("/usr/bin") / name
    try:
        if not binary.is_file() or not os.access(binary, os.X_OK):
            return name
        if binary.stat().st_mode & 0o6022:
            return name
        with tempfile.TemporaryDirectory(prefix="nmlb-shell-") as folder:
            raw = capture([str(binary), "--version"], Path(folder))
        match = re.match(patterns[name], raw.decode("utf-8", errors="replace"))
        if match:
            return f"{name} {match[1]}"
    except (OSError, ValueError, subprocess.SubprocessError):
        pass
    return name


def video_profiles(data):
    """Extract advertised VA-API profiles only, never raw driver output."""
    if len(data) > LIMIT:
        return []
    values = set()
    for line in data.decode("utf-8", errors="replace").splitlines():
        match = re.fullmatch(
            r"\s*(VAProfile[A-Za-z0-9_]{1,50})\s*:\s*"
            r"(VAEntrypoint(?:VLD|EncSlice|EncSliceLP|EncPicture|VideoProc))\s*",
            line,
        )
        if match:
            values.add(f"{match[1]}: {match[2]}")
    return [("inv_va_profile", value) for value in sorted(values)[:64]]


def collect_video_profiles():
    binary = Path("/usr/bin/vainfo")
    if os.geteuid() == 0 or not binary.is_file() or not os.access(binary, os.X_OK):
        return []
    try:
        if binary.stat().st_mode & 0o6022:
            return []
        with tempfile.TemporaryDirectory(prefix="nmlb-video-") as name:
            return video_profiles(capture([str(binary)], Path(name)))
    except (OSError, ValueError, subprocess.SubprocessError):
        return []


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


def wrap(text, width):
    """Bound terminal cells, including wide glyphs and combining marks."""

    def cells(c):
        return (
            0
            if unicodedata.combining(c)
            else 2
            if unicodedata.east_asian_width(c) in "WF"
            else 1
        )

    text = re.sub(r"(?<=\d) (?=(?:[KMGTPE]i?B|MHz|GHz|Mb/s|Hz)\b)", "\u00a0", text)
    for line in textwrap.wrap(text, width=width, break_on_hyphens=False):
        line = line.replace("\u00a0", " ")
        start = used = 0
        for i, c in enumerate(line):
            n = cells(c)
            if used + n > width:
                yield line[start:i]
                start, used = i, 0
            used += n
        if line[start:]:
            yield line[start:]


COMPONENT_KEYS = {
    "fetch_board": "platform",
    "boot_mode": "platform",
    "fetch_bios": "platform",
    "fetch_gpu": "graphics",
    "gpu_id": "graphics",
    "fetch_display": "graphics",
    "fetch_memory": "memory",
    "usable": "memory",
    "fetch_dimm": "memory",
    "fetch_swap": "memory",
    "cpu_memory_limit": "memory",
    "battery_label": "power",
    "usb_ids": "expansion",
}


def groups(
    machine, msg, rows, native, addresses, detail, *, component=False, sources=None
):
    extra = {}
    for key, value in rows or []:
        if key.startswith("inv_"):
            continue
        if key == "fetch_dimm":
            value = " ".join(filter(None, (size(value[0], msg), value[1])))
        elif isinstance(value, tuple):
            used, total = value
            value = " / ".join(size(v, msg) for v in value)
            if key in ("fetch_memory", "fetch_swap") and total:
                value += f" ({used / total:.0%})"
        extra.setdefault(key, []).append(value)
    local = {}
    for line in hardware(machine, msg):
        key, sep, value = line.partition(" · ")
        if sep:
            # hardware() also serves the versioned report views and may emit
            # translated placeholders for absent CPU, RAM or disk facts.
            placeholder = re.escape(msg["unknown_fact"])
            value = re.sub(r"(?<!\w)" + placeholder + r"(?!\w)", "", value)
            value = value.strip(" ·,")
            value = re.sub(r"\s*,\s*,\s*", ", ", value)
            if value:
                local.setdefault(key, []).append(value)
    unknown = msg["unknown_fact"]
    sections = [[], [], [], []]
    split = {}
    if sources is None:
        sources = detail

    def put(section, key, *values, source=""):
        # Live inventory lists observations, not empty schema fields.
        text = " · ".join(dict.fromkeys(v for v in values if v and v != unknown))
        if text:
            suffix = f" [{source}]" if sources and source else ""
            line = f"{msg[key]}: {text}{suffix}"
            if component:
                group = COMPONENT_KEYS.get(
                    key, ("system", "cpu", "storage", "network")[section]
                )
                split.setdefault(group, []).append(line)
            else:
                sections[section].append(line)

    def field(section, key, fallback=None):
        values = extra.get(key, [])
        source = "Fastfetch"
        if key in native:
            value = native[key]
            if key in ("fetch_memory", "fetch_swap"):
                used, total = value
                value = " / ".join(size(v, msg) for v in value)
                if total:
                    value += f" ({used / total:.0%})"
            values = [value]
            source = "Linux"
        if not values and fallback:
            values = local.get(msg[fallback], [])
            source = "Linux"
        put(section, key, *values, source=source)

    if machine["machine"]["model"]["value"] is None and "computer" in extra:
        field(0, "computer")
    else:
        put(
            0,
            "computer",
            *local.get(msg["computer"], []),
            source="Linux",
        )
    field(0, "fetch_os", "os_label")
    field(0, "fetch_board")
    shell = extra.get("fetch_shell", [""])[0]
    if shell and shell.split()[0].casefold() in SHELL_NAMES:
        put(0, "fetch_shell", shell, source="Fastfetch")
    elif native:
        field(0, "fetch_shell")
    field(0, "inv_locale")
    if "fetch_kernel" not in extra:
        put(
            0,
            "fetch_kernel",
            *(
                safe(machine["os"][k]["value"])
                for k in ("kernel_release", "kernel_arch")
            ),
            source="Linux",
        )
    for key in (
        "fetch_kernel",
        "fetch_uptime",
        "fetch_packages",
        "fetch_desktop",
        "fetch_wm",
        "fetch_terminal",
    ):
        field(0, key)
    field(1, "processor", "processor")
    field(1, "fetch_gpu", "display_label")
    field(
        1,
        "fetch_memory"
        if "fetch_memory" in extra or "fetch_memory" in native
        else "usable",
        "usable",
    )
    for key in ("fetch_cpu_frequency", "fetch_dimm", "fetch_swap"):
        field(1, key)
    cpu = machine["cpu"]
    arch = cpu["architecture"]["value"]
    capable = cpu["cpu_64bit_capable"]["value"]
    put(
        1,
        "cpu_arch",
        arch,
        ("64 bit" if capable else "32 bit") if capable is not None else "",
        source="Linux",
    )
    spec = processor_spec(cpu["model_name"]["value"])
    if spec:
        facts = spec["facts"]
        put(
            1,
            "cpu_spec",
            f"{facts['generation']} ({facts['year']})",
            f"{facts['base_mhz'] / 1000:g} / {facts['max_mhz'] / 1000:g} GHz",
            source="Intel",
        )
        put(
            1,
            "cpu_memory_limit",
            f"{facts['max_memory_gb']} GB ({facts['memory_type']})",
            source="Intel",
        )
        if detail:
            put(1, "inv_cpu_socket", facts.get("socket", ""), source="Intel")
            if "tdp_w" in facts:
                put(1, "inv_cpu_tdp", f"{facts['tdp_w']} W", source="Intel")
            if "sdp_w" in facts:
                put(1, "inv_cpu_sdp", f"{facts['sdp_w']} W", source="Intel")
            if "cache_mb" in facts:
                put(
                    1,
                    "inv_cpu_catalog_cache",
                    f"{facts['cache_mb']} MB",
                    source="Intel",
                )
            if sources:
                put(1, "spec_source", spec["url"])
    if detail and not component:
        field(1, "cpu0_freq")
    field(2, "disks", "disks")
    firmware = machine["firmware"]
    mode = firmware["boot_mode"]["value"]
    bits = firmware["uefi_bitness"]["value"]
    put(
        2,
        "boot_mode",
        mode.upper() if mode else "",
        f"{bits} bit" if bits else "",
        source="Linux",
    )
    if "root_available" in native:
        put(
            2,
            "root_available",
            " / ".join(size(v, msg) for v in native["root_available"]),
            source="Linux",
        )
    else:
        field(2, "fetch_root")
    if "root_used" in native:
        used, total = native["root_used"]
        if total:
            put(
                2,
                "inv_root_used",
                f"{size(used, msg)} ({used / total:.0%})",
                source="Linux",
            )
    field(2, "fetch_bios")
    field(2, "fetch_filesystem")
    for disk in machine["storage"]["devices"][:4]:
        put(
            2,
            "disk_model",
            safe(disk["model"]["value"]),
            source="Linux",
        )
    field(3, "network_label", "network_label")
    put(3, "private_ip", *addresses, source="Linux")
    field(3, "fetch_display")
    if detail and not component:
        field(3, "usb_ids")
    battery = machine["battery"]["present"]["value"]
    if battery is not None:
        put(3, "battery_label", msg["yes" if battery else "no"], source="Linux")
    for group, key, index in (
        ("network", "network_id", 3),
        ("graphics", "gpu_id", 1),
    ):
        if group == "graphics" and not detail:
            continue
        for item in machine[group]["adapters"][:8]:
            vendor, device = (item[k]["value"] for k in ("vendor_id", "device_id"))
            pair = f"{vendor}:{device}" if vendor and device else ""
            name = device_name(item)
            put(
                index,
                key,
                name or pair,
                pair if name and detail else "",
                safe(item["driver"]["value"]),
                source="Linux",
            )
    return split if component else sections


def options(report, msg):
    selected = {}
    for item in comparisons(report):
        if not item["active"] or item["verdict"] not in ("candidate", "limited"):
            continue
        name = item["name"] + " " + item["image"]
        reasons = []
        params = item["params"]
        if params["ram"] in ("low", "below"):
            reasons.append(msg["short_ram_" + params["ram"]])
        if params["disk"] == "below":
            reasons.append(
                msg["target_capacity"].format(amount=params["disk_requirement"])
            )
        selected.setdefault((name, item["verdict"], ", ".join(reasons)), []).append(
            item["mode"]
        )
    for (name, status, reason), modes in selected.items():
        if name == "Debian 12 i386" and any(
            n == "Debian 13 amd64" and v == "candidate" and set(modes) <= set(other)
            for (n, v, _), other in selected.items()
        ):
            continue
        yield " · ".join(
            (
                name,
                msg["both_modes" if len(modes) == 2 else modes[0]],
                msg["workload_status_" + status] + (f" ({reason})" if reason else ""),
            )
        )


def fetch_view(
    machine,
    report,
    msg,
    rows,
    width=100,
    color=False,
    *,
    native=None,
    addresses=(),
    detail=False,
    unicode_logo=True,
    command="nmlb",
    inventory_only=False,
    saved=False,
    show_hint=True,
    extended=None,
):
    width = max(2, width)
    beside = width >= 48
    filled = beside and width >= 60 and unicode_logo
    logo = BLOCK_LOGO if filled else LOGO
    height = 7 if filled else 4
    logo_width = 10 if filled else 5
    margin = logo_width + 3 if beside else 0

    def paint(value, code):
        return f"\033[{code}m{value}\033[0m" if color else value

    lines = []

    def emit(text, code=None):
        indent = min(len(text) - len(text.lstrip()), max(0, width - margin - 2))
        for part in wrap(text.strip(), width - margin - indent):
            value = paint(part, code) if code else part
            lines.append(" " * (margin + indent) + value)

    emit("NO MACHINE LEFT BEHIND", "1;33")
    if saved:
        emit(msg["saved_view"], "2")
        nickname = safe(machine.get("label"))
        if nickname:
            emit(msg["nickname"] + ": " + nickname)
        emit(machine["generated_at"], "2")
    sections = groups(machine, msg, rows, native or {}, addresses, detail)
    for i, section in enumerate(sections):
        lines.append("")
        start = len(lines)
        emit(msg["group_" + str(i)].upper(), "1;33")
        for text in section:
            emit(text)
        if beside:
            # Center the letter vertically against its own section. Pad only
            # short groups, never truncate text to fit the artwork.
            count = max(height, len(lines) - start)
            while len(lines) < start + count:
                lines.append("")
            offset = (count - height) // 2
            for index, letter in enumerate(logo[i * height : (i + 1) * height]):
                row = start + offset + index
                lines[row] = (
                    paint(letter.ljust(logo_width), "1;33")
                    + "   "
                    + lines[row][margin:]
                ).rstrip()
    if beside:
        underline = "━" * logo_width if filled else "=" * logo_width
        lines.append(paint(underline, "1;31"))
    emit("Not dead. Just forgotten.", "2")
    lines.append("")
    margin = 0
    if not saved and (not rows or detail):
        emit(msg["fetch_source" if rows else "fetch_unavailable"])
    for item in report["findings"]:
        if (
            item["message_key"] in ("wear", "normal", "uninterpreted")
            and item["evidence"][0]["fact"]["value"] is not None
        ):
            params = dict(item["params"])
            params["indicator"] = {"life_a": "A", "life_b": "B", "pre_eol": "pre-EOL"}[
                params["indicator"]
            ]
            emit(msg[item["message_key"]].format(**params))
    if extended:
        # Technical detail is separated by component, not mixed into the logo.
        for group in (
            "platform",
            "cpu",
            "memory",
            "storage",
            "graphics",
            "network",
            "virtualization",
            "power",
            "thermal",
            "expansion",
        ):
            extra_rows = extended.get(group, ())
            if extra_rows:
                lines.append("")
                emit(msg["inv_group_" + group], "1;33")
                for line in extra_rows:
                    emit(line)
    if inventory_only:
        return "\n".join(lines) + "\n"
    lines.append("")
    emit(msg["machine_summary"], "1;33")
    for text in compact_overview(machine, report, msg, native or {}):
        if text == msg["main_limitations"]:
            lines.append("")
            emit(text, "1;33")
        else:
            emit(text)
    if not saved and show_hint:
        lines.append("")
        emit(msg["overview_hint"].replace("nmlb ", command + " "))
    return "\n".join(lines) + "\n"

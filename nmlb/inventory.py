"""Read-only extended inventory for live views and filtered saved snapshots."""

import ipaddress
import os
import re
import stat
import struct
import time
from pathlib import Path

from .collectors.common import description
from .collectors.reader import Reader
from .device_names import records
from .findings import emmc
from .live import PRIVATE, physical_interfaces, read
from .summary import size

CPU_FEATURES = (
    "lm",
    "sse",
    "sse2",
    "pni",
    "ssse3",
    "sse4_1",
    "sse4_2",
    "avx",
    "avx2",
    "avx512f",
    "aes",
    "fma",
    "bmi1",
    "bmi2",
    "sha_ni",
    "vmx",
    "svm",
    "ept",
    "npt",
    "nx",
    "neon",
    "asimd",
    "sve",
    "sve2",
    "crc32",
    "atomics",
)
PCI = re.compile(r"[0-9a-fA-F]{4}:[0-9a-fA-F]{2}:[0-9a-fA-F]{2}\.[0-7]")
DISK = re.compile(r"(?:[shv]d[a-z]+|xvd[a-z]+|nvme\d+n\d+|mmcblk\d+|pmem\d+)")
USB = re.compile(r"\d+-\d+(?:\.\d+)*")


def text(reader, path):
    try:
        return description(read(reader, path))
    except ValueError:
        return ""


def entries(reader, path, limit=64):
    try:
        return reader.entries(path)[:limit]
    except (OSError, ValueError):
        return []


def integer(reader, path, maximum=2**63 - 1):
    value = read(reader, path)
    if re.fullmatch(r"[0-9]{1,19}", value) and int(value) <= maximum:
        return int(value)
    return None


def driver(reader, path):
    try:
        return description(reader.resolve(path + "/driver").name)
    except (OSError, ValueError):
        return ""


def meminfo(reader):
    values = {}
    for line in read(reader, "proc/meminfo").splitlines():
        match = re.fullmatch(
            r"(MemTotal|MemAvailable|SwapTotal|SwapFree):\s*(\d{1,16})\s+kB", line
        )
        if match:
            values[match[1]] = int(match[2]) * 1024
    return values


def cpu_features(reader):
    try:
        data = reader.read("proc/cpuinfo", 4 * 1024 * 1024)
    except (OSError, ValueError):
        return []
    sets = [
        set(line.partition(":")[2].split())
        for line in data.splitlines()
        if line.partition(":")[0].strip() in ("flags", "Features")
    ]
    common = set.intersection(*sets) if sets else set()
    return [flag for flag in CPU_FEATURES if flag in common]


def private_prefixes(reader):
    """Local physical interface prefixes only, never public IPs or MACs."""
    names = physical_interfaces(reader)
    addresses = []
    if reader.root == Path("/"):
        import fcntl
        import socket

        for name in names:
            try:
                with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
                    request = struct.pack("256s", name.encode("ascii"))
                    ip = socket.inet_ntoa(
                        fcntl.ioctl(sock.fileno(), 0x8915, request)[20:24]
                    )
                    mask = socket.inet_ntoa(
                        fcntl.ioctl(sock.fileno(), 0x891B, request)[20:24]
                    )
                    prefix = ipaddress.IPv4Network("0.0.0.0/" + mask).prefixlen
                    addresses.append((name, ipaddress.ip_address(ip), prefix))
            except (OSError, ValueError):
                continue
    for line in read(reader, f"proc/{os.getpid()}/net/if_inet6").splitlines():
        fields = line.split()
        if len(fields) == 6 and fields[5] in names:
            try:
                address = ipaddress.IPv6Address(int(fields[0], 16))
                prefix = int(fields[2], 16)
                if 0 <= prefix <= 128:
                    addresses.append((fields[5], address, prefix))
            except ValueError:
                continue
    return [
        f"{name}: {ip}/{prefix}"
        for name, ip, prefix in addresses
        if any(ip in block for block in PRIVATE)
    ][:16]


PCI_CLASSES = {
    "0600": "Host bridge",
    "0601": "ISA bridge",
    "0604": "PCI bridge",
    "0106": "SATA controller",
    "0108": "NVMe controller",
    "0200": "Ethernet controller",
    "0280": "Network controller",
    "0300": "Display controller",
    "0302": "3D controller",
    "0403": "Audio controller",
    "0c03": "USB controller",
    "0c05": "SMBus controller",
    "0780": "Communication controller",
}


def local_device_names(reader, bus):
    """Resolve local installed ID files; no downloads or bundled bulk data."""
    result = {
        f"{vendor}:{device}": name
        for (kind, vendor, device), name in records().items()
        if kind == bus
    }
    for folder in ("usr/share/hwdata", "usr/share/misc", "usr/share"):
        try:
            data = reader.read(f"{folder}/{bus}.ids", 8 * 1024 * 1024)
        except (OSError, ValueError):
            continue
        vendor = None
        for line in data.splitlines():
            match = re.fullmatch(r"([0-9a-fA-F]{4})\\s+.+", line)
            if match:
                vendor = match[1].lower()
                continue
            if not line.startswith("\t"):
                vendor = None
            match = re.fullmatch(r"\t([0-9a-fA-F]{4})[ \t]+(.+)", line)
            if vendor and match:
                try:
                    label = description(match[2])
                except ValueError:
                    continue
                result.setdefault(f"{vendor}:{match[1].lower()}", label)
        break
    return result


def extended_inventory(root, machine, msg, *, private=False, verbose=False):
    reader = Reader(root, time.monotonic() + 4)
    groups = {}

    def add(group, key, *parts):
        values = [str(part) for part in parts if part is not None and part != ""]
        if values:
            suffix = " [Linux]" if verbose else ""
            groups.setdefault(group, []).append(
                f"{msg[key]}: " + " · ".join(values) + suffix
            )

    for key, attr in (
        ("inv_board_version", "board_version"),
        ("inv_bios_vendor", "bios_vendor"),
        ("inv_bios_version", "bios_version"),
    ):
        add("platform", key, text(reader, "sys/class/dmi/id/" + attr))
    # The general description filter rejects slashes, including valid BIOS dates.
    # Reuse the dedicated, already validated date field from the machine report.
    bios_date = machine["firmware"]["bios_date"]["value"]
    if isinstance(bios_date, str) and re.fullmatch(r"[0-9./-]{6,10}", bios_date):
        add("platform", "inv_bios_date", bios_date)
    features = cpu_features(reader)
    add("cpu", "inv_cpu_flags", ", ".join(features))
    cpu0 = "sys/devices/system/cpu/cpu0/"
    for name in entries(reader, cpu0 + "cache", 16):
        if not re.fullmatch(r"index\d+", name):
            continue
        path = cpu0 + "cache/" + name + "/"
        level = integer(reader, path + "level", 8)
        kind = text(reader, path + "type")
        capacity = read(reader, path + "size")
        if (
            level
            and kind in ("Data", "Instruction", "Unified")
            and re.fullmatch(r"[0-9]{1,8}[KMG]", capacity)
        ):
            add("cpu", "inv_cache", f"L{level} {kind}", capacity + " (CPU0)")
    for key, name in (
        ("inv_cpu_current", "scaling_cur_freq"),
        ("inv_cpu_min", "cpuinfo_min_freq"),
        ("inv_cpu_max", "cpuinfo_max_freq"),
    ):
        frequency = integer(reader, cpu0 + "cpufreq/" + name, 20_000_000)
        if frequency:
            add("cpu", key, f"{frequency / 1000:g} MHz")
    add("cpu", "inv_governor", text(reader, cpu0 + "cpufreq/scaling_governor"))
    if features:
        virtualization = [
            flag for flag in ("vmx", "svm", "ept", "npt") if flag in features
        ]
        add(
            "virtualization",
            "inv_virtual_flags",
            ", ".join(virtualization) or msg["inv_not_exposed"],
        )
    if root == Path("/"):
        try:
            node = os.stat("/dev/kvm", follow_symlinks=False)
            if stat.S_ISCHR(node.st_mode):
                access = os.access("/dev/kvm", os.R_OK | os.W_OK)
                add(
                    "virtualization",
                    "inv_kvm",
                    msg["inv_accessible" if access else "inv_no_access"],
                )
        except OSError:
            add("virtualization", "inv_kvm", msg["inv_not_exposed"])
    iommu = entries(reader, "sys/class/iommu")
    if iommu:
        add("virtualization", "inv_iommu", len(iommu))
    memory = meminfo(reader)
    for key, field in (
        ("inv_mem_total", "MemTotal"),
        ("inv_mem_available", "MemAvailable"),
    ):
        if field in memory:
            add("memory", key, size(memory[field], msg))
    for controller in entries(reader, "sys/devices/system/edac/mc", 16):
        if not re.fullmatch(r"mc\d+", controller):
            continue
        base = f"sys/devices/system/edac/mc/{controller}"
        for dimm in entries(reader, base, 64):
            if not re.fullmatch(r"dimm\d+", dimm):
                continue
            path = f"{base}/{dimm}/"
            capacity = integer(reader, path + "size")
            if capacity:
                add(
                    "memory",
                    "inv_edac_dimm",
                    controller + "/" + dimm,
                    f"{capacity} MiB",
                    text(reader, path + "dimm_mem_type"),
                    text(reader, path + "dimm_dev_type"),
                    text(reader, path + "dimm_edac_mode"),
                )
    for name in entries(reader, "sys/block", 32):
        if not DISK.fullmatch(name):
            continue
        path = "sys/block/" + name + "/"
        model_attr = "name" if name.startswith("mmcblk") else "model"
        model = text(reader, path + "device/" + model_attr)
        sectors = integer(reader, path + "size")
        capacity = size(sectors * 512, msg) if sectors is not None else ""
        logical = integer(reader, path + "queue/logical_block_size", 65536)
        physical = integer(reader, path + "queue/physical_block_size", 65536)
        add("storage", "inv_drive", name, model, capacity)
        if logical or physical:
            add(
                "storage",
                "inv_sectors",
                name,
                f"{logical or '?'} / {physical or '?'} B",
            )
        rotation = read(reader, path + "queue/rotational")
        if rotation in ("0", "1"):
            add(
                "storage",
                "inv_media",
                name,
                msg["inv_rotating" if rotation == "1" else "inv_nonrotating"],
            )
    for disk in machine["storage"]["devices"]:
        health = disk["health"]
        bus = disk["interface"]["value"]
        identity = disk["id"]
        if bus == "mmc":
            for indicator in ("pre_eol", "life_a", "life_b"):
                raw = health["emmc_" + indicator + "_raw"]["value"]
                key, _, params = emmc(indicator, raw)
                label = {"life_a": "A", "life_b": "B", "pre_eol": "pre-EOL"}[indicator]
                message = msg[key].format(device=identity, indicator=label, **params)
                groups.setdefault("storage", []).append(
                    message + (" [Linux]" if verbose else "")
                )
        if bus in ("mmc", "sd"):
            add("storage", "inv_smart", identity, msg["inv_smart_not_applicable"])
            continue
        status = health["smart_overall"]["value"]
        if status is not None:
            add("storage", "inv_smart", identity, status)
        else:
            add("storage", "inv_smart", identity, msg["inv_smart_pending"])
        for key in ("reallocated_sectors", "pending_sectors"):
            count = health[key]["value"]
            if count is not None:
                add("storage", "inv_" + key, identity, count)
    for name in physical_interfaces(reader)[:16]:
        path = "sys/class/net/" + name + "/"
        speed = integer(reader, path + "speed", 1_000_000)
        mtu = integer(reader, path + "mtu", 1_000_000)
        state = text(reader, path + "operstate")
        duplex = text(reader, path + "duplex")
        add("network", "inv_interface", name, state, driver(reader, path + "device"))
        add(
            "network",
            "inv_link",
            name,
            f"{speed} Mb/s" if speed else "",
            duplex,
            f"MTU {mtu}" if mtu else "",
        )
    if private:
        for address in private_prefixes(reader):
            add("network", "inv_prefix", address)
    for name in entries(reader, "sys/class/drm", 32):
        if re.fullmatch(r"card\d+", name):
            path = "sys/class/drm/" + name + "/device/"
            vram = integer(reader, path + "mem_info_vram_total")
            if vram:
                add("graphics", "inv_vram", name, size(vram, msg))
        elif re.fullmatch(r"card\d+-[A-Za-z0-9-]+", name):
            state = text(reader, "sys/class/drm/" + name + "/status")
            if state == "connected":
                add("graphics", "inv_connector", name, state)
    for name in entries(reader, "sys/class/power_supply", 16):
        if not re.fullmatch(r"[A-Za-z0-9_.-]{1,64}", name):
            continue
        path = "sys/class/power_supply/" + name + "/"
        if (
            read(reader, path + "type") != "Battery"
            or read(reader, path + "present") == "0"
        ):
            continue
        charge = integer(reader, path + "capacity", 100)
        cycles = integer(reader, path + "cycle_count", 1000000)
        add(
            "power",
            "inv_battery",
            name,
            text(reader, path + "status"),
            f"{charge}%" if charge is not None else "",
        )
        if cycles is not None:
            add("power", "inv_cycles", name, cycles)
        for family, unit in (("energy", "Wh"), ("charge", "Ah")):
            full = integer(reader, path + family + "_full")
            design = integer(reader, path + family + "_full_design")
            if full is not None and design:
                add(
                    "power",
                    "inv_battery_capacity",
                    name,
                    f"{full / 1e6:.2f} / {design / 1e6:.2f} {unit}",
                )
                if full <= design * 1.5:
                    add(
                        "power",
                        "inv_battery_retention",
                        name,
                        f"{full / design * 100:.1f}%",
                    )
                break
    for name in entries(reader, "sys/class/hwmon", 32):
        if not re.fullmatch(r"hwmon\d+", name):
            continue
        path = "sys/class/hwmon/" + name + "/"
        sensor = text(reader, path + "name") or name
        for field in entries(reader, path, 128):
            if not re.fullmatch(r"temp\d+_input", field):
                continue
            value = read(reader, path + field)
            if re.fullmatch(r"-?\d{1,7}", value) and -50000 <= int(value) <= 200000:
                label = text(reader, path + field.replace("_input", "_label"))
                add(
                    "thermal",
                    "inv_temperature",
                    sensor,
                    label or field,
                    f"{int(value) / 1000:.1f} °C",
                )
    pci_names = local_device_names(reader, "pci")
    usb_names = local_device_names(reader, "usb")
    for name in entries(reader, "sys/bus/pci/slots", 64):
        if re.fullmatch(r"[A-Za-z0-9_.-]{1,32}", name):
            address = read(reader, f"sys/bus/pci/slots/{name}/address")
            if re.fullmatch(r"[0-9a-fA-F]{4}:[0-9a-fA-F]{2}:[0-9a-fA-F]{2}", address):
                add("expansion", "inv_pci_slot", name, address)
    for name in entries(reader, "sys/bus/pci/devices", 96):
        if not PCI.fullmatch(name):
            continue
        path = "sys/bus/pci/devices/" + name + "/"
        vendor = read(reader, path + "vendor")
        device = read(reader, path + "device")
        kind = read(reader, path + "class")
        if not all(re.fullmatch(r"0x[0-9a-fA-F]{4}", v) for v in (vendor, device)):
            continue
        identity = vendor[2:] + ":" + device[2:]
        cls = kind[2:] if re.fullmatch(r"0x[0-9a-fA-F]{6}", kind) else ""
        group = "platform" if cls.startswith(("0600", "0601")) else "expansion"
        label = pci_names.get(identity.lower()) or PCI_CLASSES.get(cls[:4], "")
        if cls.startswith("03") and identity.lower() in pci_names:
            add("graphics", "inv_gpu_catalog", pci_names[identity.lower()], identity)
        add(
            group,
            "inv_pci",
            label,
            name,
            identity,
            cls,
            driver(reader, path.rstrip("/")),
        )
        current = text(reader, path + "current_link_speed")
        width = integer(reader, path + "current_link_width", 64)
        maximum = text(reader, path + "max_link_speed")
        maxwidth = integer(reader, path + "max_link_width", 64)
        if current and width:
            add(group, "inv_pcie_link", name, current, f"x{width}")
        if maximum and maxwidth:
            add(group, "inv_pcie_max", name, maximum, f"x{maxwidth}")
    for name in entries(reader, "sys/bus/usb/devices", 64):
        if not USB.fullmatch(name):
            continue
        path = "sys/bus/usb/devices/" + name + "/"
        pair = ":".join(read(reader, path + key) for key in ("idVendor", "idProduct"))
        if re.fullmatch(r"[0-9a-fA-F]{4}:[0-9a-fA-F]{4}", pair):
            speed = read(reader, path + "speed")
            add(
                "expansion",
                "inv_usb",
                usb_names.get(pair.lower(), ""),
                name,
                pair,
                f"{speed} Mb/s"
                if re.fullmatch(r"\d{1,6}(?:\.\d{1,3})?", speed)
                else "",
            )
    return groups


def merge_extra(groups, rows, msg, *, verbose=False):
    """Only already allowlisted Fastfetch values may reach the extended view."""
    categories = {
        "inv_empty_slot": "memory",
        "inv_dimm_details": "memory",
        "inv_gpu_dedicated": "graphics",
        "inv_gpu_shared": "graphics",
        "inv_opengl": "graphics",
        "inv_gl_renderer": "graphics",
        "inv_vulkan": "graphics",
        "inv_vulkan_device": "graphics",
        "inv_vulkan_driver": "graphics",
        "inv_va_profile": "graphics",
    }
    for key, value in rows or []:
        if key in categories:
            source = "vainfo" if key == "inv_va_profile" else "Fastfetch"
            suffix = f" [{source}]" if verbose else ""
            groups.setdefault(categories[key], []).append(
                f"{msg[key]}: {value}{suffix}"
            )
    return groups


def refine_inventory(data, msg, *, verbose=False):
    """Hide equivalent normal-view observations, retaining verbose evidence."""

    def values(group, key):
        prefix = msg[key] + ": "
        return [
            line.removeprefix(prefix)
            for line in data.get(group, [])
            if line.startswith(prefix)
        ]

    def remove_matching(group, key, predicate):
        prefix = msg[key] + ": "
        data[group] = [
            line
            for line in data.get(group, [])
            if not (line.startswith(prefix) and predicate(line.removeprefix(prefix)))
        ]

    if not values("platform", "fetch_board"):
        data.setdefault("platform", []).append(
            f"{msg['fetch_board']}: {msg['inv_board_unknown']}"
        )
    module_keys = ("fetch_dimm", "inv_dimm_details", "inv_edac_dimm")
    if not any(values("memory", key) for key in module_keys):
        data.setdefault("memory", []).append(
            f"{msg['inv_dimm_details']}: {msg['inv_modules_unknown']}"
        )
    if verbose:
        return data

    firmware = {
        item
        for value in values("platform", "fetch_bios")
        for item in value.split(" · ")
    }
    for key in ("inv_bios_vendor", "inv_bios_version"):
        remove_matching("platform", key, lambda value: value in firmware)

    maximums = values("cpu", "inv_cpu_max")
    remove_matching("cpu", "fetch_cpu_frequency", lambda value: value in maximums)

    devices = [value.split(" · ") for value in values("storage", "inv_drive")]
    remove_matching(
        "storage", "disk_model", lambda value: any(value in dev[1:] for dev in devices)
    )
    totals = {
        value.split(" / ", 1)[-1].split(" (", 1)[0]
        for value in values("memory", "fetch_memory")
        if " / " in value
    }
    totals.update(values("memory", "usable"))
    remove_matching("memory", "inv_mem_total", lambda value: value in totals)
    prefixes = {
        value.partition(": ")[2].rsplit("/", 1)[0]
        for value in values("network", "inv_prefix")
    }
    remove_matching("network", "private_ip", lambda value: value in prefixes)
    return data

"""Ephemeral GNU/Linux facts. Never attached to either report."""

import fcntl
import ipaddress
import os
import re
import socket
import struct
import time
from pathlib import Path

from .collectors.common import description
from .collectors.reader import Reader

SHELL_NAMES = frozenset(
    ("bash", "sh", "dash", "zsh", "fish", "ksh", "mksh", "tcsh", "csh", "ash", "nu")
)

PRIVATE = tuple(
    map(
        ipaddress.ip_network,
        ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16", "fc00::/7"),
    )
)


def read(reader, path):
    try:
        return reader.read(path).strip()
    except (OSError, ValueError):
        return ""


def physical_interfaces(reader):
    """Classify by sysfs device linkage, never interface name prefixes."""
    result = []
    try:
        entries = reader.entries("sys/class/net")
    except (OSError, ValueError):
        return result
    for name in entries[:256]:
        if not re.fullmatch(r"[A-Za-z0-9_.-]{1,15}", name) or name == "lo":
            continue
        try:
            path = reader.resolve("sys/class/net/" + name)
            if path.parts[:3] == ("sys", "devices", "virtual"):
                continue
            reader.resolve(path / "device")
        except (OSError, ValueError):
            continue
        result.append(name)
    return result


def interface_ipv4(name):
    """Read the primary IPv4 address without transmitting packets."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            request = struct.pack("256s", name.encode("ascii"))
            reply = fcntl.ioctl(sock.fileno(), 0x8915, request)  # SIOCGIFADDR
            return socket.inet_ntoa(reply[20:24])
    except (OSError, ValueError):
        return ""


def private_addresses(root):
    # Only physical interface addresses; never probe the Internet.
    reader = Reader(root, time.monotonic() + 1)
    names = physical_interfaces(reader)
    local = [interface_ipv4(name) for name in names] if root == Path("/") else []
    folder = f"proc/{os.getpid()}/net/"
    for line in read(reader, folder + "if_inet6").splitlines():
        fields = line.split()
        if (
            len(fields) == 6
            and fields[5] in names
            and re.fullmatch("[0-9a-fA-F]{32}", fields[0])
        ):
            local.append(str(ipaddress.IPv6Address(int(fields[0], 16))))
    result = []
    for text in local:
        try:
            address = ipaddress.ip_address(text)
        except ValueError:
            continue
        if any(address in block for block in PRIVATE) and text not in result:
            result.append(text)
    return tuple(result[:8])


def observations(root):
    reader = Reader(root, time.monotonic() + 2)
    result = {}
    if root == Path("/"):
        shell = Path(os.getenv("SHELL", "")).name
        if shell in SHELL_NAMES:
            result["fetch_shell"] = shell
        locale = (
            os.getenv("LC_ALL") or os.getenv("LC_MESSAGES") or os.getenv("LANG", "")
        )
        if re.fullmatch(r"[A-Za-z0-9_.@-]{1,64}", locale):
            result["inv_locale"] = locale
        memory = {}
        for line in read(reader, "proc/meminfo").splitlines():
            match = re.fullmatch(
                r"(MemTotal|MemAvailable|SwapTotal|SwapFree):\s*(\d{1,16})\s+kB",
                line,
            )
            if match:
                memory[match[1]] = int(match[2]) * 1024
        for key, total, available in (
            ("fetch_memory", "MemTotal", "MemAvailable"),
            ("fetch_swap", "SwapTotal", "SwapFree"),
        ):
            if total in memory and 0 <= memory.get(available, -1) <= memory[total]:
                result[key] = (memory[total] - memory[available], memory[total])
    board = []
    for field in ("board_vendor", "board_name"):
        try:
            board.append(description(read(reader, "sys/class/dmi/id/" + field)))
        except ValueError:
            pass
    if board:
        result["fetch_board"] = " ".join(board)
    khz = read(reader, "sys/devices/system/cpu/cpu0/cpufreq/cpuinfo_max_freq")
    if re.fullmatch("[1-9][0-9]{2,8}", khz):
        result["cpu0_freq"] = f"{int(khz) / 1000:g} MHz"
    try:
        stats = os.statvfs(root) if root == Path("/") else None
        if (
            stats
            and stats.f_frsize
            and 0 <= stats.f_bavail <= stats.f_blocks
            and stats.f_blocks
        ):
            result["root_available"] = (
                stats.f_bavail * stats.f_frsize,
                stats.f_blocks * stats.f_frsize,
            )
            if 0 <= stats.f_bfree <= stats.f_blocks:
                result["root_used"] = (
                    (stats.f_blocks - stats.f_bfree) * stats.f_frsize,
                    stats.f_blocks * stats.f_frsize,
                )
    except OSError:
        pass
    try:
        devices = reader.entries("sys/bus/usb/devices")
    except (OSError, ValueError):
        devices = []
    ids = []
    for path in devices:
        if not re.fullmatch(r"\d+-\d+(?:\.\d+)*", path):
            continue
        pair = ":".join(
            read(reader, f"sys/bus/usb/devices/{path}/{field}")
            for field in ("idVendor", "idProduct")
        )
        if re.fullmatch("[0-9a-fA-F]{4}:[0-9a-fA-F]{4}", pair):
            ids.append(pair)
        if len(ids) >= 8:
            break
    if ids:
        result["usb_ids"] = ", ".join(ids)
    return result

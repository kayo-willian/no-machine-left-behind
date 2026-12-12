"""Ephemeral GNU/Linux facts. Never attached to either report."""

import ipaddress
import os
import re
import time
from pathlib import Path

from .collectors.common import description
from .collectors.reader import Reader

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


def private_addresses(root):
    # Read local routing-table entries in this process's namespace, never a peer.
    reader = Reader(root, time.monotonic() + 1)
    folder = f"proc/{os.getpid()}/net/"
    trie = read(reader, folder + "fib_trie")
    local = re.findall(r"\|-- ([0-9.]+)\s+/32 host LOCAL\b", trie)
    for line in read(reader, folder + "if_inet6").splitlines():
        fields = line.split()
        if len(fields) == 6 and re.fullmatch("[0-9a-fA-F]{32}", fields[0]):
            local.append(str(ipaddress.IPv6Address(int(fields[0], 16))))
    result = []
    for text in local:
        try:
            address = ipaddress.ip_address(text)
        except ValueError:
            continue
        if any(address in block for block in PRIVATE) and text not in result:
            result.append(text)
    return tuple(result[:4])


def observations(root):
    reader = Reader(root, time.monotonic() + 2)
    result = {}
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

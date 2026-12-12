"""Scenario-based capacity estimates, separate from the versioned reports."""

from .assess import comparisons, value
from .render import clean

GIB = 2**30
PENGUIN_TARGETS = {"debian": "13", "ubuntu": "26.04", "fedora": "45"}


def resources(machine, live):
    cpu = machine["cpu"]
    memory = machine["memory"]
    ram = value(memory["usable_bytes"])
    installed = value(memory["installed_bytes"])
    if ram is not None and installed is not None and ram > installed:
        ram = None
    adapters = machine["network"]["adapters"]
    wired = [a for a in adapters if value(a["kind"]) == "ethernet"]
    active = [
        a
        for a in adapters
        if value(a["driver_bound"]) is True and value(a["operstate"]) == "up"
    ]
    speeds = [
        value(a["speed_mbps"]) for a in active if value(a["kind"]) == "ethernet"
    ]
    speeds = [speed for speed in speeds if speed is not None]
    free = live.get("root_available", (None, None))[0]
    return {
        "ram": ram / GIB if ram is not None else None,
        "cores": value(cpu["physical_cores"]),
        "disk": free / GIB if free is not None else None,
        "link": max(speeds, default=None),
        "64": value(cpu["cpu_64bit_capable"]),
        "virt": value(cpu["virtualization_flag"]),
        "net": True if active else None,
        "graphics": (
            True
            if any(
                value(a["driver_bound"]) is True
                for a in machine["graphics"]["adapters"]
            )
            else None
        ),
        "ethernet2": (
            True
            if len(wired) >= 2
            else False
            if machine["network"]["enumeration"] == "complete"
            else None
        ),
    }


def capacity(app, facts, report):
    """Evaluate a stated local scenario, not upstream software compatibility."""
    target = app["target"]
    comparisons = [
        ("ram", facts["ram"], target["ram_gib"]),
        ("cores", facts["cores"], target["cores"]),
        ("disk", facts["disk"], target["disk_gib"]),
    ]
    if target.get("link_mbps"):
        comparisons.append(("link", facts["link"], target["link_mbps"]))
    low = [
        key for key, actual, goal in comparisons if actual is not None and actual < goal
    ]
    missing = [key for key, actual, _ in comparisons if actual is None]
    pending = []
    for key in app["checks"]:
        if key == "storage":
            # Capacity and integrity are different. No health claim about root.
            pending.append("storage")
        elif facts[key] is False:
            low.append(key)
        elif facts[key] is None:
            pending.append(key)
    qualifier = target.get("qualifier")
    if qualifier and qualifier != "file":
        pending.append(qualifier)
    if "graphics" in app["checks"] and "graphics" not in pending:
        pending.append("graphics_api")
    if "virt" in app["checks"] and "virtual" not in pending:
        pending.append("hypervisor")
    if any(
        item["severity"] == "critical" and item["category"] == "storage"
        for item in report["findings"]
    ):
        status = "blocked"
    elif low:
        status = "limited"
    elif missing:
        status = "unknown"
    elif any(key != "storage" for key in pending):
        status = "conditional"
    else:
        status = "suitable"
    return (
        status,
        comparisons,
        list(dict.fromkeys(low)),
        missing,
        list(dict.fromkeys(pending)),
    )


def penguin_supported(app, machine):
    """Exact tested targets; ID_LIKE, CPU family and distro aliases do not count."""
    os = machine["os"]
    distro = value(os["id"])
    return bool(
        app.get("penguin")
        and distro in PENGUIN_TARGETS
        and value(os["version_id"]) == PENGUIN_TARGETS[distro]
        and value(os["kernel_arch"]) in ("x86_64", "amd64")
        and value(machine["cpu"]["architecture"]) == "x86"
        and value(machine["cpu"]["cpu_64bit_capable"]) is True
    )


def os_advice(machine, report, msg):
    os = machine["os"]
    name = value(os["id"])
    version = value(os["version_id"])
    if name:
        current = clean(" ".join(filter(None, (name, version))))
        yield msg["catalog_current_os"].format(os=current)
    choices = {}
    for item in comparisons(report):
        if item["active"] and item["verdict"] == "candidate":
            choices.setdefault(item["mode"], []).append(
                item["name"] + " " + item["image"]
            )
    for mode, key in (("no_desktop", "server_os"), ("desktop", "desktop_os")):
        available = list(dict.fromkeys(choices.get(mode, [])))
        if available:
            # A maintained 64-bit candidate is preferable to legacy i386.
            modern = [name for name in available if "amd64" in name]
            yield (
                msg["catalog_" + key] + ": " + " / ".join((modern or available)[:2])
            )
    if not choices:
        yield msg["catalog_no_os"]
    yield msg["catalog_os_note"]


def improvements(facts, report, msg):
    """Machine-wide bottlenecks, not guesses about upgrade compatibility."""
    ram, disk, link = (facts[k] for k in ("ram", "disk", "link"))
    if any(
        item["severity"] == "critical" and item["category"] == "storage"
        for item in report["findings"]
    ):
        yield msg["catalog_upgrade_health"]
    if ram is not None and ram < 4:
        yield msg["catalog_upgrade_ram"]
    elif ram is not None and ram < 8:
        yield msg["catalog_upgrade_ram_lab"]
    if facts["cores"] is not None and facts["cores"] < 2:
        yield msg["catalog_upgrade_cpu"]
    if disk is not None and disk < 128:
        yield msg["catalog_upgrade_disk"].format(free=f"{disk:.1f}")
    if link is not None and link < 1000:
        yield msg["catalog_upgrade_link"].format(
            speed=link, ceiling=f"{link / 8:g}"
        )
    if disk is None:
        yield msg["catalog_check_free"]
    if ram is None:
        yield msg["catalog_check_ram"]
    yield msg["catalog_health_note"]

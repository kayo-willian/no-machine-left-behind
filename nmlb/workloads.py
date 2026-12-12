"""Conservative workload screening for the overview.

These are local heuristic starting budgets, not application requirements or
benchmarks. They do not change the versioned assessment report.
"""

from .assess import select_disk, value

GIB = 2**30
# id, minimum RAM (GiB), physical cores, nominal target disk (GiB),
# additional required evidence.
PROFILES = (
    ("office", 2, 2, 16, ()),
    ("web", 4, 2, 16, ("network",)),
    ("media", 2, 2, 16, ("graphics", "media_compatibility")),
    ("coding", 4, 2, 24, ()),
    ("network_lab", 4, 2, 24, ("network",)),
    ("containers", 4, 2, 32, ("64bit",)),
    ("virtualization", 8, 4, 64, ("64bit", "virtualization", "hypervisor")),
    ("home_server", 2, 2, 16, ("network",)),
    ("file_server", 2, 2, 64, ("network", "storage_health")),
    ("monitoring", 4, 2, 32, ("network",)),
    ("media_server", 4, 2, 64, ("network", "media_compatibility")),
    ("retro_games", 2, 2, 16, ("graphics", "application")),
    ("modern_games", 8, 4, 64, ("graphics", "application")),
    ("multitasking", 8, 4, 32, ()),
    ("dns_server", 1, 1, 4, ("network",)),
    ("ssh_server", 1, 1, 4, ("network",)),
    ("web_server", 1, 1, 8, ("network",)),
    ("database_lab", 2, 2, 16, ()),
    ("network_capture", 2, 2, 8, ("network",)),
    ("backup", 2, 2, 32, ("network", "storage_health")),
    ("print_server", 1, 1, 8, ("network",)),
    ("offline_docs", 1, 1, 8, ()),
)


def evaluate_workloads(machine, report):
    cpu = machine["cpu"]
    ram = value(machine["memory"]["usable_bytes"])
    installed = value(machine["memory"]["installed_bytes"])
    if ram is not None and installed is not None and ram > installed:
        ram = None
    cores = value(cpu["physical_cores"])
    network = any(
        value(adapter["driver_bound"]) is True and value(adapter["operstate"]) == "up"
        for adapter in machine["network"]["adapters"]
    )
    graphics = any(
        value(adapter["driver_bound"]) is True
        for adapter in machine["graphics"]["adapters"]
    )
    evidence = {
        "network": True if network else None,
        "graphics": True if graphics else None,
        "64bit": value(cpu["cpu_64bit_capable"]),
        "virtualization": value(cpu["virtualization_flag"]),
        "application": None,
        "hypervisor": None,
        "storage_health": None,
        "media_compatibility": None,
    }
    critical = any(
        finding["severity"] == "critical" and finding["category"] == "storage"
        for finding in report["findings"]
    )
    results = []
    for name, memory, count, disk, needs in PROFILES:
        missing = []
        below = []
        for key, actual, minimum in (
            ("ram", ram, memory * GIB),
            ("cores", cores, count),
        ):
            if actual is None:
                missing.append(key)
            elif actual < minimum:
                below.append(key)
        _, disk_state, _ = select_disk(machine["storage"], disk * GIB)
        if disk_state == "unknown":
            missing.append("disk")
        elif disk_state == "below":
            below.append("disk")
        for key in needs:
            if evidence[key] is None:
                missing.append(key)
            elif evidence[key] is False:
                below.append(key)
        if critical:
            status, reasons = "blocked", ["health"]
        elif below:
            status, reasons = "limited", below + missing
        elif missing:
            status, reasons = "unknown", missing
        else:
            status, reasons = "candidate", []
        results.append((name, status, reasons, memory, count, disk))
    return results


def workload_lines(machine, report, msg):
    lines = [msg["workload_note"]]
    for profile, result in zip(
        PROFILES, evaluate_workloads(machine, report), strict=True
    ):
        name, status, reasons, memory, cores, disk = result
        budget = f"{memory} GiB RAM / {cores} {msg['cores']} / {disk} GiB"
        detail = ", ".join(msg["workload_reason_" + key] for key in reasons)
        text = f"{msg['workload_' + name]}: {msg['workload_status_' + status]}"
        criteria = " · ".join(
            filter(
                None,
                (
                    budget,
                    ", ".join(msg["workload_reason_" + key] for key in profile[4]),
                ),
            )
        )
        lines.append(f"{text} ({criteria})" + (f" — {detail}" if detail else ""))
    return lines


def grouped(machine, report, msg):
    """Cover every profile, grouping by verdict instead of discarding examples."""
    results = evaluate_workloads(machine, report)
    for status in ("blocked", "candidate", "unknown", "limited"):
        group = [row for row in results if row[1] == status]
        if not group:
            continue
        yield msg["workload_status_" + status] + ":"
        if status == "blocked":
            return
        for row in group:
            name = row[0]
            text = "  " + msg["workload_" + name]
            example = msg.get("workload_example_" + name)
            if example:
                text += " (" + example + ")"
            if row[2]:
                text += ": " + ", ".join(
                    msg["workload_reason_" + key] for key in row[2]
                )
            yield text
    yield msg["workload_note_short"]

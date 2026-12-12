"""Conservative workload screening for the interactive overview.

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
    ("media", 2, 2, 16, ("graphics",)),
    ("coding", 4, 2, 24, ()),
    ("network_lab", 4, 2, 24, ("network",)),
    ("containers", 4, 2, 32, ("64bit",)),
    ("virtualization", 8, 4, 64, ("64bit", "virtualization")),
    ("home_server", 2, 2, 16, ("network",)),
    ("file_server", 2, 2, 64, ("network",)),
    ("monitoring", 4, 2, 32, ("network",)),
    ("media_server", 4, 2, 64, ("network",)),
    ("retro_games", 2, 2, 16, ("graphics", "application")),
    ("modern_games", 8, 4, 64, ("graphics", "application")),
    ("multitasking", 8, 4, 32, ()),
)


def evaluate_workloads(machine, report):
    cpu = machine["cpu"]
    ram = value(machine["memory"]["usable_bytes"])
    installed = value(machine["memory"]["installed_bytes"])
    if ram is not None and installed is not None and ram > installed:
        ram = None
    cores = value(cpu["physical_cores"])
    network = any(
        value(adapter["driver_bound"]) is True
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
    for name, status, reasons, memory, cores, disk in evaluate_workloads(
        machine, report
    ):
        budget = f"{memory} GiB RAM / {cores} {msg['cores']} / {disk} GiB"
        detail = ", ".join(msg["workload_reason_" + key] for key in reasons)
        text = f"{msg['workload_' + name]}: {msg['workload_status_' + status]}"
        criteria = " · ".join(
            filter(
                None,
                (
                    budget,
                    ", ".join(
                        msg["workload_reason_" + key]
                        for key in next(p[4] for p in PROFILES if p[0] == name)
                    ),
                ),
            )
        )
        lines.append(f"{text} ({criteria})" + (f" — {detail}" if detail else ""))
    return lines


def grouped(machine, report, msg):
    """Show examples sharing the same decision and a common reason."""
    results = evaluate_workloads(machine, report)
    for status in ("blocked", "candidate", "unknown", "limited"):
        group = [row for row in results if row[1] == status]
        if not group:
            continue
        if status == "blocked":
            yield msg["workload_status_blocked"]
            return
        reason = group[0][2][:1]
        examples = [msg["workload_" + row[0]] for row in group if row[2][:1] == reason][
            :2
        ]
        detail = msg["workload_reason_" + reason[0]] if reason else msg["budget_met"]
        yield f"{msg['workload_status_' + status]} · {', '.join(examples)} — {detail}"

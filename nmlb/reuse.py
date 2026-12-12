"""Offline application catalog and conservative reuse planning."""

import json
import sys
from importlib.resources import files

from .reuse_capacity import capacity, penguin_supported, resources
from .summary import palette


def catalog():
    return json.loads(files("nmlb").joinpath("knowledge", "reuse.json").read_bytes())[
        "areas"
    ]


def localized(record, key, msg):
    return record[key][msg["catalog_language"]]


def applications(area):
    return [app for group in area["groups"] for app in group["apps"]]


def compact_overview(machine, report, msg, live):
    facts = resources(machine, live)
    roles = []
    for area in catalog():
        if area["id"] == "builds":
            continue
        if any(
            capacity(app, facts, report)[0] == "suitable" for app in applications(area)
        ):
            roles.append(msg["role_" + area["id"]])
    if roles:
        yield msg["compact_possible"].format(roles=", ".join(roles[:4]))
    else:
        yield msg["compact_uncertain"]
    yield msg["main_limitations"]
    if any(
        item["severity"] == "critical" and item["category"] == "storage"
        for item in report["findings"]
    ):
        yield msg["catalog_upgrade_health"]
        return
    if facts["ram"] is not None and facts["ram"] < 4:
        yield msg["compact_ram"].format(amount=f"{facts['ram']:.1f}")
    if facts["link"] is not None and facts["link"] < 1000:
        yield msg["compact_link"].format(speed=facts["link"])
    if facts["disk"] is not None and facts["disk"] < 128:
        yield msg["compact_disk"].format(amount=f"{facts['disk']:.1f}")
    elif facts["disk"] is None:
        yield msg["compact_disk_unknown"]
    yield msg["compact_health"]


def heading(text, color):
    return f"\033[1;33m{text}\033[0m" if color else text


def choose(title, items, msg, warn, color, *, first_separator=False):
    while True:
        print()
        print(heading(title.upper(), color))
        print(heading("-" * 28, color))
        for index, label in enumerate(items, 1):
            print(f"{heading(f'{index:2}', color)}  {label}")
            if index == 1 and first_separator:
                print(heading("-" * 28, color))
        print(f"{heading(' 0', color)}  {msg['catalog_back']}")
        answer = input(msg["choose"] + " ").strip().casefold()
        if answer in ("0", "q", "/q"):
            return None
        if not answer:
            continue
        if answer.isascii() and answer.isdecimal() and len(answer) <= 3:
            index = int(answer) - 1
            if 0 <= index < len(items):
                return index
        warn("retry")


def resource_lines(rows, msg):
    units = {"ram": "GiB", "cores": "", "disk": "GiB", "link": "Mb/s"}
    for key, actual, target in rows:
        unit = units[key]
        observed = msg["unknown_fact"] if actual is None else f"{actual:.1f}"
        result = "unknown" if actual is None else "fail" if actual < target else "pass"
        yield (
            f"{msg['catalog_resource_' + key]}: {observed} / {target:g} {unit}"
            f" | {msg['catalog_' + result]}"
        )


def prometheus_storage(targets, series, interval, days):
    """Return sample rate and compacted sample data range, excluding overhead."""
    rate = targets * series / interval
    samples = rate * 86400 * days
    return rate, samples / 2**30, samples * 2 / 2**30


def number(prompt, msg, warn, maximum):
    while True:
        answer = input(prompt + " ").strip()
        if answer.casefold() in ("0", "q", "/q", ""):
            return None
        if answer.isascii() and answer.isdecimal() and len(answer) <= 9:
            result = int(answer)
            if 1 <= result <= maximum:
                return result
        warn("retry")


def size_prometheus(msg, warn):
    fields = (
        ("targets", 100000),
        ("series", 1000000),
        ("interval", 86400),
        ("days", 3650),
    )
    values = []
    for key, maximum in fields:
        answer = number(
            f"{msg['catalog_' + key]} (1-{maximum}; 0 = {msg['catalog_back']}):",
            msg,
            warn,
            maximum,
        )
        if answer is None:
            return
        values.append(answer)
    rate, low, high = prometheus_storage(*values)
    print(f"{msg['catalog_rate']}: {rate:,.2f}")
    print(f"{msg['catalog_sample_disk']}: {low:,.3f}-{high:,.3f} GiB")
    print(msg["catalog_overhead"])


def inputs(fields, msg, warn):
    values = []
    for key, maximum in fields:
        answer = number(
            f"{msg['catalog_' + key]} (1-{maximum}; 0 = {msg['catalog_back']}):",
            msg,
            warn,
            maximum,
        )
        if answer is None:
            return None
        values.append(answer)
    return values


def size_zabbix(msg, warn):
    values = inputs(
        (("hosts", 100000), ("items", 1000000), ("interval", 86400)), msg, warn
    )
    if values is not None:
        hosts, items, interval = values
        print(f"{msg['catalog_value_rate']}: {hosts * items / interval:,.2f}")
        print(msg["catalog_zabbix_note"])


def size_postgresql(msg, warn):
    values = inputs(
        (
            ("shared_buffers", 1048576),
            ("work_mem", 1048576),
            ("work_ops", 100000),
        ),
        msg,
        warn,
    )
    if values is not None:
        shared, work, operations = values
        memory = (shared + work * operations) / 1024
        print(f"{msg['catalog_memory_budget']}: {memory:,.2f} GiB")
        print(msg["catalog_pg_note"])


def size_jellyfin(msg, warn):
    values = inputs((("streams", 10000), ("bitrate", 100000)), msg, warn)
    if values is not None:
        streams, bitrate = values
        print(f"{msg['catalog_bandwidth']}: {streams * bitrate:,.0f} Mb/s")
        print(msg["catalog_jellyfin_note"])


def size_vm(msg, warn):
    values = inputs(
        (
            ("guests", 10000),
            ("guest_ram", 1048576),
            ("host_ram", 1048576),
            ("guest_disk", 1048576),
        ),
        msg,
        warn,
    )
    if values is not None:
        guests, ram, host, disk = values
        memory = (guests * ram + host) / 1024
        print(f"{msg['catalog_memory_budget']}: {memory:,.2f} GiB")
        print(f"{msg['catalog_guest_storage']}: {guests * disk:,.0f} GiB")
        print(msg["catalog_vm_note"])


def show_app(app, machine, report, live, msg, warn, color):
    facts = resources(machine, live)
    status, rows, low, missing, pending = capacity(app, facts, report)
    target = app["target"]
    print()
    print(heading(app["name"].upper(), color))
    print(heading("-" * 28, color))
    print(f"{msg['catalog_status']}: {msg['catalog_' + status]}")
    print()
    print(heading(msg["catalog_scenario"], color))
    print("  " + localized(target, "scenario", msg))
    print()
    print(heading(msg["catalog_checks"], color))
    for line in resource_lines(rows, msg):
        print("  " + line)
    print("  " + msg["catalog_budget_note"])
    if low or missing or pending or status == "blocked":
        print()
        print(heading(msg["catalog_bottlenecks"], color))
        if status == "blocked":
            print("  " + msg["catalog_upgrade_health"])
        for key in low:
            print("  " + msg["catalog_fix_" + key])
        for key in missing:
            print("  " + msg["catalog_missing_" + key])
        for key in pending:
            print("  " + msg["catalog_pending_" + key])
    if target.get("link_mbps") and facts["link"] is not None:
        speed = facts["link"]
        print("  " + msg["catalog_link_ceiling"].format(ceiling=f"{speed / 8:g}"))
        if speed < 1000:
            print("  " + msg["catalog_link_upgrade"])
    print()
    print(heading(msg["catalog_recommendation"], color))
    print("  " + msg["catalog_conclusion_" + status])
    if target.get("qualifier", "").startswith("dedicated"):
        print("  " + msg["catalog_dedicated_os"])
    calculators = {
        "prometheus": ("calculate", size_prometheus),
        "zabbix_server": ("calc_zabbix", size_zabbix),
        "postgresql": ("calc_postgresql", size_postgresql),
        "jellyfin": ("calc_jellyfin", size_jellyfin),
        "kvm": ("calc_vm", size_vm),
        "proxmox": ("calc_vm", size_vm),
        "virtualbox": ("calc_vm", size_vm),
    }
    actions = [("technical", None)]
    if app.get("source"):
        actions.append(("official", None))
    if penguin_supported(app, machine):
        actions.append(("penguin", None))
    if app["id"] in calculators:
        actions.append(calculators[app["id"]])
    while True:
        index = choose(
            msg["catalog_actions"],
            [msg["catalog_" + key] for key, _ in actions],
            msg,
            warn,
            color,
        )
        if index is None:
            return
        key, calculate = actions[index]
        if key == "technical":
            print(heading(msg["catalog_scope"], color))
            print("  " + localized(app, "scope", msg))
            print("  " + msg["catalog_note"])
            print("  " + msg["catalog_platform_note"])
        elif key == "official":
            print(app["source"])
        elif key == "penguin":
            base = (
                "https://github.com/kayo-willian/penguin-scripts/blob/main/standalone/"
            )
            print(base + app["penguin"])
            print(msg["catalog_penguin_note"])
        else:
            calculate(msg, warn)


def explore(local, live, msg, warn, options):
    color = bool(palette(sys.stdout, options.no_color))
    areas = catalog()
    while True:
        index = choose(
            msg["reuse_title"],
            [localized(area, "title", msg) for area in areas],
            msg,
            warn,
            color,
        )
        if index is None:
            return
        area = areas[index]
        groups = area["groups"]
        while True:
            index = choose(
                localized(area, "title", msg),
                [
                    f"{localized(group, 'title', msg)} ({len(group['apps'])})"
                    for group in groups
                ],
                msg,
                warn,
                color,
            )
            if index is None:
                break
            group = groups[index]
            machine, report, *_ = local()
            current = live()
            facts = resources(machine, current)
            while True:
                index = choose(
                    localized(group, "title", msg),
                    [
                        f"{app['name']} | {msg['catalog_' + capacity(app, facts, report)[0]]}"
                        for app in group["apps"]
                    ],
                    msg,
                    warn,
                    color,
                )
                if index is None:
                    break
                show_app(
                    group["apps"][index],
                    machine,
                    report,
                    current,
                    msg,
                    warn,
                    color,
                )

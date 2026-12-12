"""Offline application catalog and conservative reuse planning."""

import json
import sys
from importlib.resources import files

from .assess import value
from .render import clean
from .summary import palette, size


def catalog():
    return json.loads(files("nmlb").joinpath("knowledge", "reuse.json").read_bytes())[
        "areas"
    ]


def localized(record, key, msg):
    return record[key][msg["catalog_language"]]


def applications(area):
    return [app for group in area["groups"] for app in group["apps"]]


def evidence(machine):
    cpu = machine["cpu"]
    adapters = machine["network"]["adapters"]
    wired = [a for a in adapters if value(a["kind"]) == "ethernet"]
    active = any(
        value(a["driver_bound"]) is True and value(a["operstate"]) == "up"
        for a in adapters
    )
    graphics = any(
        value(a["driver_bound"]) is True for a in machine["graphics"]["adapters"]
    )
    return {
        "64": value(cpu["cpu_64bit_capable"]),
        "virt": value(cpu["virtualization_flag"]),
        "net": True if active else None,
        "graphics": True if graphics else None,
        "ethernet2": (
            True
            if len(wired) >= 2
            else False
            if machine["network"]["enumeration"] == "complete"
            else None
        ),
        # A target filesystem and its health must be selected independently.
        "storage": None,
    }


def verdict(app, facts, report):
    if any(
        item["severity"] == "critical" and item["category"] == "storage"
        for item in report["findings"]
    ):
        return "blocked"
    checks = [facts[key] for key in app["checks"]]
    if False in checks:
        return "limited"
    if None in checks:
        return "verify"
    return "plan"


def overview(machine, report, msg):
    facts = evidence(machine)
    for area in catalog():
        apps = applications(area)
        states = [verdict(app, facts, report) for app in apps]
        counts = [
            f"{msg['catalog_' + status]}: {states.count(status)}"
            for status in ("plan", "verify", "limited", "blocked")
            if status in states
        ]
        yield f"  {localized(area, 'title', msg)} · " + " / ".join(counts)
    yield msg["catalog_note"]


def heading(text, color):
    return f"\033[1;33m{text}\033[0m" if color else text


def choose(title, items, msg, warn, color):
    while True:
        print()
        print(heading(title.upper(), color))
        print(heading("-" * 28, color))
        for index, label in enumerate(items, 1):
            print(f"{heading(f'{index:2}', color)}  {label}")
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


def hardware_lines(machine, live, msg):
    cpu = machine["cpu"]
    memory = machine["memory"]
    model = clean(value(cpu["model_name"]) or msg["unknown_fact"])
    cores = value(cpu["physical_cores"])
    threads = value(cpu["logical_cores"])
    unknown = msg["unknown_fact"]
    yield f"{msg['catalog_cpu']}: {model} ({cores or unknown}C/{threads or unknown}T)"
    yield f"{msg['catalog_ram']}: {size(value(memory['usable_bytes']), msg)}"
    if "root_available" in live:
        free, _ = live["root_available"]
        yield f"{msg['catalog_root']}: {size(free, msg)}"
    speeds = [
        value(a["speed_mbps"])
        for a in machine["network"]["adapters"]
        if value(a["kind"]) == "ethernet" and value(a["operstate"]) == "up"
    ]
    known = [speed for speed in speeds if speed is not None]
    if known:
        yield f"{msg['catalog_link']}: {max(known)} Mb/s"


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
    facts = evidence(machine)
    status = verdict(app, facts, report)
    print()
    print(heading(app["name"].upper(), color))
    print(heading("-" * 28, color))
    print(f"{msg['catalog_status']}: {msg['catalog_' + status]}")
    print(msg["catalog_note"])
    print()
    print(heading(msg["catalog_detected"], color))
    for line in hardware_lines(machine, live, msg):
        print("  " + line)
    if app["checks"]:
        print()
        print(heading(msg["catalog_checks"], color))
        for key in app["checks"]:
            state = facts[key]
            label = "pass" if state is True else "fail" if state is False else "verify"
            print(f"  {msg['catalog_check_' + key]}: {msg['catalog_' + label]}")
    print()
    print(heading(msg["catalog_scope"], color))
    print("  " + localized(app, "scope", msg))
    if app.get("source"):
        print()
        print(heading(msg["catalog_docs"], color))
        print("  " + app["source"])
    if app.get("penguin"):
        print()
        print(heading(msg["catalog_penguin"], color))
        base = "https://github.com/kayo-willian/penguin-scripts/blob/main/standalone/"
        print("  " + base + app["penguin"])
        print("  " + msg["catalog_penguin_note"])
    calculators = {
        "prometheus": ("calculate", size_prometheus),
        "zabbix_server": ("calc_zabbix", size_zabbix),
        "postgresql": ("calc_postgresql", size_postgresql),
        "jellyfin": ("calc_jellyfin", size_jellyfin),
        "kvm": ("calc_vm", size_vm),
        "proxmox": ("calc_vm", size_vm),
        "virtualbox": ("calc_vm", size_vm),
    }
    if app["id"] in calculators:
        title, calculate = calculators[app["id"]]
        while True:
            action = choose(
                msg["catalog_actions"], [msg["catalog_" + title]], msg, warn, color
            )
            if action is None:
                return
            calculate(msg, warn)
    else:
        input(msg["catalog_return"] + " ")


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
            facts = evidence(machine)
            while True:
                index = choose(
                    localized(group, "title", msg),
                    [
                        f"{app['name']} | {msg['catalog_' + verdict(app, facts, report)]}"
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
                    live(),
                    msg,
                    warn,
                    color,
                )

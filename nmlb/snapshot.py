"""Bounded, privacy-filtered presentation snapshots; never assessment evidence."""

import re

GROUPS = (
    "system",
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
)
MAX_ROWS = 256
MAX_LENGTH = 512
MAX_BYTES = 512 * 1024

# Defense in depth after the existing field allowlists. A date, PCI address,
# hardware ID, or the ordinary " / " separator is not a personal path.
PRIVATE = re.compile(
    r"(?<![\w])(?:\d{1,3}\.){3}\d{1,3}(?![\w])"
    r"|(?<![0-9a-f])(?:[0-9a-f]{2}[:-]){5}[0-9a-f]{2}(?![0-9a-f])"
    r"|::|(?:[0-9a-f]{1,4}:){3}"
    r"|[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-"
    r"|(?:^|[\s(])~?/[^\s]|[a-z]+://"
    r"|\b[\w.+-]+@[\w.-]+\.[a-z]{2,}\b"
    r"|\b(?:serial|wwn|uuid|ssid|mac address|hostname|username)\s*:",
    re.I,
)


def allowed(row):
    return (
        isinstance(row, str)
        and 0 < len(row) <= MAX_LENGTH
        and row.isprintable()
        and not PRIVATE.search(row)
    )


def make_snapshot(data, language):
    rows = {}
    omitted = 0
    budget = MAX_BYTES
    for group in GROUPS:
        rows[group] = []
        for row in dict.fromkeys(data.get(group, ())):
            if not allowed(row):
                omitted += 1
                continue
            length = len(row.encode("utf-8"))
            if len(rows[group]) >= MAX_ROWS or length > budget:
                omitted += 1
                continue
            rows[group].append(row)
            budget -= length
    return dict(version=1, language=language, groups=rows, omitted=omitted)


def validate_snapshot(snapshot):
    if any(not allowed(row) for rows in snapshot["groups"].values() for row in rows):
        raise ValueError("Unsafe inventory snapshot")
    if (
        sum(
            len(row.encode("utf-8"))
            for rows in snapshot["groups"].values()
            for row in rows
        )
        > MAX_BYTES
    ):
        raise ValueError("Inventory snapshot too large")

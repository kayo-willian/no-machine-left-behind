import pytest

from nmlb import cli, fetch
from nmlb.workloads import PROFILES, evaluate_workloads


def test_workload_count_and_critical_storage(report):
    results = evaluate_workloads(report, {"findings": []})
    assert len(results) == len(PROFILES) == 14
    assert len({row[0] for row in results}) == 14
    assert all(row[1] != "candidate" for row in results)
    blocked = evaluate_workloads(
        report, {"findings": [{"severity": "critical", "category": "storage"}]}
    )
    assert all(row[1] == "blocked" for row in blocked)


@pytest.mark.parametrize("width", [80, 100, 120])
def test_wordmark_next_to_system(report, width):
    from datetime import datetime, timezone

    from nmlb.assessment import assess, load_rules
    from nmlb.model import dumps

    result = assess(dumps(report), datetime.now(timezone.utc), load_rules())
    view = fetch.fetch_view(report, result, cli.messages("en"), [], width)
    first = view.splitlines()[0]
    assert "NO MACHINE LEFT BEHIND" in first
    assert first.index("NO MACHINE LEFT BEHIND") >= max(map(len, fetch.BLOCK_LOGO))
    for index in range(0, len(fetch.BLOCK_LOGO), 7):
        assert fetch.BLOCK_LOGO[index].rstrip() in view
    assert "━━━━━━━━━━" in view
    assert "Not dead. Just forgotten." in view
    assert all(len(line) <= width for line in view.splitlines())


def test_wifi_needs_a_link_not_ethernet(report, monkeypatch):
    from nmlb.model import detected

    report["memory"]["usable_bytes"] = detected(4 * 2**30, "proc:meminfo")
    report["cpu"]["physical_cores"] = detected(2, "sysfs:cpu")
    monkeypatch.setattr(
        "nmlb.workloads.select_disk", lambda *args: (None, "enough", [])
    )
    adapter = {
        "kind": detected("wifi", "sysfs:net"),
        "driver_bound": detected(True, "sysfs:net"),
    }
    report["network"]["adapters"] = [adapter]
    for state, expected in [("down", "unknown"), ("up", "candidate")]:
        adapter["operstate"] = detected(state, "sysfs:net")
        rows = {r[0]: r[1] for r in evaluate_workloads(report, {"findings": []})}
        assert rows["home_server"] == expected
        assert rows["modern_games"] != "candidate"


def test_actual_terminal_width(monkeypatch):
    import os

    monkeypatch.setenv("COLUMNS", "40")
    monkeypatch.setattr(
        os, "get_terminal_size", lambda *args: os.terminal_size((120, 40))
    )
    monkeypatch.setattr("sys.stdout.fileno", lambda: 1)
    assert cli.terminal_width() == 120

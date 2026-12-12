import pytest

from nmlb.cli import messages
from nmlb.reuse import (
    applications,
    catalog,
    evidence,
    prometheus_storage,
    size_jellyfin,
    size_postgresql,
    size_vm,
    size_zabbix,
    verdict,
)


def test_catalog_structure():
    areas = catalog()
    assert len(areas) == 10
    assert areas[0]["id"] == "servers"
    apps = [app for area in areas for app in applications(area)]
    assert len(apps) >= 150
    assert len({app["id"] for app in apps}) == len(apps)
    assert all(set(app["scope"]) == {"en", "pt-BR"} for app in apps)
    assert all(
        set(app["checks"]) <= {"64", "virt", "net", "graphics", "ethernet2", "storage"}
        for app in apps
    )


def test_storage_unknown(report):
    facts = evidence(report)
    assert facts["storage"] is None
    assert verdict({"checks": ["storage"]}, facts, {"findings": []}) == "verify"


def test_known_conflict_and_storage_alert():
    assert verdict({"checks": ["64"]}, {"64": False}, {"findings": []}) == "limited"
    result = {"findings": [{"category": "storage", "severity": "critical"}]}
    assert verdict({"checks": []}, {}, result) == "blocked"


def test_prometheus_storage_range():
    rate, low, high = prometheus_storage(10, 500, 15, 30)
    assert rate == 5000 / 15
    assert high == 2 * low
    assert 0.8 < low < 0.81


@pytest.mark.parametrize(
    ("calculator", "answers", "expected"),
    [
        (size_zabbix, ["10", "60", "60"], "10.00"),
        (size_postgresql, ["512", "16", "32"], "1.00 GiB"),
        (size_jellyfin, ["3", "8"], "24 Mb/s"),
        (size_vm, ["2", "2048", "2048", "20"], "6.00 GiB"),
    ],
)
def test_workload_calculators(calculator, answers, expected, monkeypatch, capsys):
    choices = iter(answers)
    monkeypatch.setattr("builtins.input", lambda prompt: next(choices))
    calculator(messages("en"), lambda *args: pytest.fail("unexpected warning"))
    assert expected in capsys.readouterr().out

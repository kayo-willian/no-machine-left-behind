import pytest

from nmlb.cli import messages
from nmlb.reuse import (
    applications,
    catalog,
    prometheus_storage,
    size_jellyfin,
    size_postgresql,
    size_vm,
    size_zabbix,
)
from nmlb.reuse_capacity import capacity, penguin_supported, resources


def test_catalog_structure():
    areas = catalog()
    assert len(areas) == 10
    assert areas[0]["id"] == "servers"
    apps = [app for area in areas for app in applications(area)]
    assert len(apps) >= 150
    assert len({app["id"] for app in apps}) == len(apps)
    assert all(app["target"]["basis"] == "local_planning" for app in apps)
    assert all(set(app["scope"]) == {"en", "pt-BR"} for app in apps)
    assert all(
        set(app["checks"]) <= {"64", "virt", "net", "graphics", "ethernet2", "storage"}
        for app in apps
    )


def application(app_id):
    return next(
        app
        for area in catalog()
        for app in applications(area)
        if app["id"] == app_id
    )


def test_capacity_distinguishes_free_disk_from_health(report):
    facts = resources(report, {})
    facts.update(ram=15.3, cores=4, disk=87.1, link=100, net=True)
    status, _, low, missing, pending = capacity(
        application("samba"), facts, {"findings": []}
    )
    assert status == "suitable"
    assert not low and not missing
    assert "storage" in pending
    facts["disk"] = 8
    assert capacity(application("samba"), facts, {"findings": []})[0] == "limited"
    facts["disk"] = None
    assert capacity(application("samba"), facts, {"findings": []})[0] == "unknown"


def test_known_conflict_and_storage_alert(report):
    facts = resources(report, {})
    facts.update(ram=16, cores=4, disk=100, link=100, net=True)
    facts["64"] = False
    assert capacity(application("docker"), facts, {"findings": []})[0] == "limited"
    result = {"findings": [{"category": "storage", "severity": "critical"}]}
    assert capacity(application("samba"), facts, result)[0] == "blocked"


@pytest.mark.parametrize(
    ("distro", "version", "arch", "allowed"),
    [
        ("fedora", "45", "x86_64", True),
        ("debian", "13", "x86_64", True),
        ("ubuntu", "26.04", "x86_64", True),
        ("arch", "rolling", "x86_64", False),
        ("fedora", "44", "x86_64", False),
        ("ubuntu", "24.04", "x86_64", False),
        ("linuxmint", "22", "x86_64", False),
        ("debian", "13", "aarch64", False),
    ],
)
def test_penguin_requires_exact_target(report, distro, version, arch, allowed):
    from nmlb.model import detected

    for key, val in (("id", distro), ("version_id", version), ("kernel_arch", arch)):
        report["os"][key] = detected(val, "os_release")
    report["cpu"]["architecture"] = detected("x86", "proc:cpuinfo")
    report["cpu"]["cpu_64bit_capable"] = detected(True, "proc:cpuinfo")
    assert penguin_supported(application("samba"), report) is allowed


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

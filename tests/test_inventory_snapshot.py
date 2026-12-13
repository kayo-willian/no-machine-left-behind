import json

import pytest
from jsonschema import Draft202012Validator

from nmlb import cli
from nmlb.model import SCHEMA, dumps, loads
from nmlb.snapshot import GROUPS, make_snapshot


def test_full_report_round_trip(tree, context, capsys, monkeypatch):
    monkeypatch.setattr(cli, "private_addresses", lambda *a: pytest.fail("Private IP"))
    code = cli.main(["scan", "-o", "-"], root=tree, context=context)
    assert code == 0
    data = capsys.readouterr().out.encode()
    report = loads(data)
    Draft202012Validator(SCHEMA).validate(report)
    assert set(report["inventory_snapshot"]["groups"]) == set(GROUPS)
    assert any(
        "Synthetic CPU" in row for row in report["inventory_snapshot"]["groups"]["cpu"]
    )
    for name in (
        "scan",
        "observations",
        "collect_extra",
        "extended_inventory",
        "private_addresses",
    ):
        monkeypatch.setattr(cli, name, lambda *a, **k: pytest.fail("Live collection"))
    assert (
        cli.show_saved_report(
            data,
            cli.messages("en"),
            lambda k: pytest.fail(k),
            cli.parse(["--no-color"]),
        )
        == 0
    )
    out = capsys.readouterr().out
    assert "Synthetic CPU" in out
    assert "Saved hardware report" in out


def test_snapshot_privacy_and_limits(report):
    data = {
        "network": [
            "Private IP: 192.168.1.230",
            "MAC: 00:11:22:33:44:55",
            "IPv6: fc00::1",
            "Interface: eth0",
            "Path: /home/private/data",
            "Control: \x1b[31m",
            "x" * 513,
        ],
        "platform": ["Firmware date: 10/16/2023", "PCI: 0000:00:02.0"],
    }
    report["inventory_snapshot"] = make_snapshot(data, "en")
    saved = loads(dumps(report))["inventory_snapshot"]
    assert saved["groups"]["network"] == ["Interface: eth0"]
    assert saved["groups"]["platform"] == data["platform"]
    assert saved["omitted"] == 6


@pytest.mark.parametrize("bad", ["IP: 192.168.1.2", "Path: /home/test", "bad\x1b[31m"])
def test_import_rejects_unsafe_snapshot(report, bad):
    report["inventory_snapshot"] = make_snapshot({}, "en")
    report["inventory_snapshot"]["groups"]["network"].append(bad)
    with pytest.raises(ValueError):
        loads(json.dumps(report).encode())


def test_legacy_still_readable(report):
    assert "inventory_snapshot" not in loads(dumps(report))

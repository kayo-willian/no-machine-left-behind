import json

import pytest

from nmlb import cli, fetch
from nmlb.cli import messages, parse
from nmlb.fetch import LIMIT, LOGO, extra_lines, parse_extra


def test_parse_fetch():
    assert parse(["fetch", "--no-color"]).command == "fetch"
    assert parse(["fetch", "--no-color"]).no_color


def test_extra_allowlist():
    data = [
        {"type": "CPU", "result": {"frequency": {"base": 3400, "max": 3900}}},
        {"type": "GPU", "result": [{"name": "Intel HD Graphics 4000"}]},
        {
            "type": "Board",
            "result": {"vendor": "Example", "name": "Board", "serial": "PRIVATE"},
        },
        {
            "type": "Memory",
            "result": {"used": 1024, "total": 4096},
        },
        {
            "type": "Swap",
            "result": [{"name": "/private/path", "used": 0, "total": 4096}],
        },
        {
            "type": "Disk",
            "result": [
                {"mountpoint": "/home/private", "bytes": {"free": 1, "total": 2}},
                {"mountpoint": "/", "bytes": {"free": 1024, "total": 2048}},
            ],
        },
        {
            "type": "PhysicalMemory",
            "result": [{"size": 4096, "type": "DDR3", "serial": "PRIVATE"}],
        },
        {"type": "LocalIP", "result": "192.168.1.2"},
    ]
    rows = parse_extra(json.dumps(data).encode())
    assert ("fetch_cpu_frequency", "3900 MHz") in rows
    assert ("fetch_gpu", "Intel HD Graphics 4000") in rows
    assert ("fetch_root", (1024, 2048)) in rows
    assert ("fetch_swap", (0, 4096)) in rows
    for lang in ("en", "pt-BR"):
        text = "\n".join(extra_lines(rows, messages(lang)))
        for private in ("PRIVATE", "192.168.1.2", "/private", "/home"):
            assert private not in text


def test_invalid_and_missing_data():
    for value in (b"{}", b"not JSON", b" " * (LIMIT + 1)):
        with pytest.raises(ValueError):
            parse_extra(value)
    rows = parse_extra(
        b'[{"type":"GPU","error":"private"},{"type":"Memory",'
        b'"result":{"used":999,"total":1}}]'
    )
    assert rows == []
    msg = messages("en")
    assert extra_lines(None, msg) == [msg["fetch_unavailable"]]


def test_logo_ascii():
    assert all(line.isascii() for line in LOGO)
    assert max(map(len, LOGO)) <= 24


@pytest.mark.parametrize("lang", ["en", "pt-BR"])
def test_fetch_command(tree, context, capsys, lang):
    assert (
        cli.main(["--lang", lang, "fetch", "--no-color"], root=tree, context=context)
        == 0
    )
    out, err = capsys.readouterr()
    msg = messages(lang)
    assert "NO MACHINE LEFT BEHIND" in out
    assert "Synthetic CPU" in out
    assert msg["fetch_unavailable"] in out
    assert msg["machine_summary"] in out
    assert "PRIVATE-CANARY" not in out + err
    assert "\x1b" not in out


def test_fixed_configuration(monkeypatch, tmp_path):
    binary = tmp_path / "fastfetch"
    binary.write_text("placeholder")
    binary.chmod(0o700)
    monkeypatch.setattr(fetch, "BINARIES", (binary,))
    monkeypatch.setattr(fetch.os, "geteuid", lambda: 1000)

    def capture(argv, directory):
        assert argv[0] == str(binary)
        assert argv[1] == "--config"
        assert argv[3:] == ["--format", "json"]
        config = json.loads((directory / "config.jsonc").read_text())
        assert config["modules"] == list(fetch.MODULES)
        return b'[{"type":"GPU","result":[{"name":"Test GPU"}]}]'

    monkeypatch.setattr(fetch, "capture", capture)
    assert fetch.collect_extra() == [("fetch_gpu", "Test GPU")]
    monkeypatch.setattr(fetch.os, "geteuid", lambda: 0)
    assert fetch.collect_extra() is None


def test_failed_backend_falls_back(monkeypatch, tmp_path):
    binary = tmp_path / "fastfetch"
    binary.touch()
    binary.chmod(0o700)
    monkeypatch.setattr(fetch, "BINARIES", (binary,))
    monkeypatch.setattr(fetch.os, "geteuid", lambda: 1000)

    def fail(*args):
        raise TimeoutError

    monkeypatch.setattr(fetch, "capture", fail)
    assert fetch.collect_extra() is None


def test_system_overview_fields():
    payload = [
        {"type": "OS", "result": {"prettyName": "Fedora Linux"}},
        {"type": "Uptime", "result": {"uptime": 3600000}},
        {"type": "Packages", "result": {"rpm": 2557}},
        {"type": "DE", "result": {"prettyName": "GNOME", "version": "51"}},
        {
            "type": "Display",
            "result": [
                {
                    "name": "Monitor",
                    "serial": "PRIVATE",
                    "output": {"width": 1366, "height": 768, "refreshRate": 60},
                }
            ],
        },
    ]
    rows = parse_extra(json.dumps(payload).encode())
    assert ("fetch_os", "Fedora Linux") in rows
    assert ("fetch_uptime", "0d 1h 0m") in rows
    assert ("fetch_packages", "2557 (rpm)") in rows
    assert ("fetch_desktop", "GNOME 51") in rows
    assert ("fetch_display", "Monitor 1366x768 @ 60 Hz") in rows
    assert "PRIVATE" not in str(rows)


def test_overview_and_menu(tree, context, monkeypatch, capsys):
    import sys

    monkeypatch.setattr(sys.stdin, "isatty", lambda: True)
    monkeypatch.setattr(sys.stdout, "isatty", lambda: True)
    choices = iter(["0"])
    monkeypatch.setattr("builtins.input", lambda prompt: next(choices))
    assert cli.main(["--lang", "en", "--no-color"], root=tree, context=context) == 0
    out = capsys.readouterr().out
    assert out.index("NO MACHINE LEFT BEHIND") < out.index("Machine summary")
    assert out.index("Machine summary") < out.index("NMLB · Menu")
    assert "Nginx" not in out and "Linux options" not in out
    assert "Hardware improvements" in out
    assert "Operating system recommendations" in out


def test_info_is_inventory_only(tree, context, monkeypatch, capsys):
    monkeypatch.setattr(
        "builtins.input", lambda prompt: pytest.fail("unexpected input")
    )
    assert cli.main(["info"], root=tree, context=context) == 0
    out = capsys.readouterr().out
    assert "Synthetic CPU" in out
    assert "Machine summary" not in out and "NMLB · Menu" not in out


@pytest.mark.parametrize("width", [24, 40, 60, 79, 80, 100, 132])
@pytest.mark.parametrize("lang", ["en", "pt-BR"])
def test_layout(report, width, lang):
    from datetime import datetime, timezone

    from nmlb.assessment import assess, load_rules
    from nmlb.model import dumps

    assessment = assess(
        dumps(report), datetime(2026, 12, 12, tzinfo=timezone.utc), load_rules()
    )
    msg = messages(lang)
    rows = [("fetch_gpu", "GPU"), ("fetch_memory", (0, 2048))]
    for detail in (False, True):
        view = fetch.fetch_view(report, assessment, msg, rows, width, detail=detail)
        assert all(len(line) <= width for line in view.splitlines())
        assert (fetch.BLOCK_LOGO[0] in view) == (width >= 60)
        assert (LOGO[0] in view) == (48 <= width < 60)
        assert "Not dead. Just forgotten." in " ".join(view.split())
        assert " ".join(view.split()).count("Synthetic CPU") == 1
        assert "GPU: GPU" in view
        for key in ("fetch_dimm", "power_supply", "fetch_board", "computer"):
            assert f"{msg[key]}:" not in view
        assert msg["unknown_fact"] not in view


def test_local_addresses_only(tree, context, monkeypatch, capsys):
    import os
    import sys

    from nmlb import live

    net = tree / f"proc/{os.getpid()}/net"
    net.mkdir(parents=True)
    (net / "if_inet6").write_text(
        "fd000000000000000000000000000001 01 40 00 80 eth0\n"
        "fd000000000000000000000000000002 02 40 00 80 docker0\n"
        "fe800000000000000000000000000001 03 40 00 80 eth0"
    )
    monkeypatch.setattr(live, "physical_interfaces", lambda reader: ["eth0"])
    addresses = live.private_addresses(tree)
    assert addresses == ("fd00::1",)
    for k in ("SSH_CLIENT", "SSH_CONNECTION", "SSH_TTY"):
        monkeypatch.delenv(k, raising=False)
    for tty, cmd, show in [
        (False, [], False),
        (False, ["info"], False),
        (True, [], True),
        (True, ["info"], True),
        (True, ["scan", "-o", "-"], False),
        (True, ["check", "--format", "json"], False),
    ]:
        monkeypatch.setattr(sys.stdout, "isatty", lambda: tty)
        assert cli.main(cmd, root=tree, context=context) == 0
        out, err = capsys.readouterr()
        assert all((ip in out) == show and ip not in err for ip in addresses)
        assert "fd00::2" not in out + err
    monkeypatch.setenv("SSH_TTY", "remote")
    assert cli.main([], root=tree, context=context) == 0
    assert addresses[0] not in capsys.readouterr().out


def test_physical_interface_classification(tmp_path):
    import time

    from nmlb.collectors.reader import Reader
    from nmlb.live import physical_interfaces

    folder = tmp_path / "sys/class/net"
    folder.mkdir(parents=True)
    physical = tmp_path / "sys/devices/pci0000:00/0000:00:01.0/net/lan0"
    virtual = tmp_path / "sys/devices/virtual/net/docker0"
    physical.mkdir(parents=True)
    virtual.mkdir(parents=True)
    (physical / "device").symlink_to("../..")
    (folder / "lan0").symlink_to("../../" + str(physical.relative_to(tmp_path / "sys")))
    (folder / "docker0").symlink_to(
        "../../" + str(virtual.relative_to(tmp_path / "sys"))
    )
    assert physical_interfaces(Reader(tmp_path, time.monotonic() + 2)) == ["lan0"]


def test_live_hardware_allowlist(tree):
    from nmlb.live import observations

    for path, value in (
        ("class/dmi/id/board_name", "Model"),
        ("class/dmi/id/board_serial", "PRIVATE"),
        ("bus/usb/devices/1-2/idVendor", "0123"),
        ("bus/usb/devices/1-2/idProduct", "abcd"),
        ("bus/usb/devices/1-2/serial", "PRIVATE"),
        ("devices/system/cpu/cpu0/cpufreq/cpuinfo_max_freq", "3400000"),
    ):
        leaf = tree / "sys" / path
        leaf.parent.mkdir(parents=True, exist_ok=True)
        leaf.write_text(value)
    assert observations(tree) == {
        "fetch_board": "Model",
        "usb_ids": "0123:abcd",
        "cpu0_freq": "3400 MHz",
    }


def test_unsolicited_addresses_are_not_names():
    assert (
        parse_extra(
            b'[{"type":"GPU","result":[{"name":"fd00::23"},{"name":"10.1.1.2"}]}]'
        )
        == []
    )


def test_host_allowlist():
    data = [
        {
            "type": "Host",
            "result": {
                "vendor": "Example",
                "name": "Notebook",
                "serial": "PRIVATE",
                "uuid": "PRIVATE",
                "hostname": "PRIVATE",
            },
        }
    ]
    assert parse_extra(json.dumps(data).encode()) == [("computer", "Example Notebook")]


def test_backend_output_and_runtime_bounds(tmp_path, monkeypatch):
    import sys

    monkeypatch.setattr(fetch, "LIMIT", 512)
    with pytest.raises(ValueError):
        fetch.capture(
            [sys.executable, "-c", "import sys;sys.stderr.write('x'*513)"], tmp_path
        )
    monkeypatch.setattr(fetch, "TIMEOUT", 0.15)
    with pytest.raises(TimeoutError):
        fetch.capture([sys.executable, "-c", "import time;time.sleep(10)"], tmp_path)


def test_units_stay_with_numbers():
    assert list(fetch.wrap("Available 7.8 GiB", 15)) == ["Available", "7.8 GiB"]


def test_live_inventory_omits_absent_fields_but_keeps_observed_values(report):
    from nmlb.model import unknown

    msg = messages("en")
    report["cpu"]["model_name"] = unknown()
    report["cpu"]["architecture"] = unknown()
    report["memory"]["usable_bytes"] = unknown()
    report["memory"]["installed_bytes"] = unknown()
    report["storage"]["devices"] = []
    report["firmware"]["boot_mode"] = unknown()
    sections = fetch.groups(
        report,
        msg,
        [("fetch_board", "Example motherboard"), ("fetch_dimm", (2**30, "DDR3"))],
        {},
        (),
        False,
    )
    view = "\n".join(line for section in sections for line in section)
    assert "Example motherboard" in view
    assert "1 GiB DDR3" in view
    assert msg["unknown_fact"] not in view
    assert f"{msg['power_supply']}:" not in view
    assert f"{msg['boot_mode']}:" not in view


def test_details_with_graphics_adapter_and_processor_catalog(report):
    from nmlb.model import detected

    report["cpu"]["model_name"] = detected(
        "Intel(R) Core(TM) i7-3770 CPU @ 3.40GHz", "proc:cpuinfo"
    )
    report["graphics"]["adapters"] = [
        {
            "id": "gpu0",
            "vendor_id": detected("0x8086", "sysfs:graphics"),
            "device_id": detected("0x0162", "sysfs:graphics"),
            "driver": detected("i915", "sysfs:graphics"),
            "driver_bound": detected(True, "sysfs:graphics"),
            "model": detected("HD Graphics 4000", "sysfs:graphics"),
        }
    ]
    msg = messages("en")
    sections = fetch.groups(report, msg, [], {}, (), True)
    assert any("0x8086:0x0162" in line for line in sections[1])
    assert any("Ivy Bridge" in line for line in sections[1])

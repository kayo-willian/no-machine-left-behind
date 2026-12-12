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
    assert msg["uses"] in out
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


def test_dashboard_overview_before_menu(tree, context, monkeypatch, capsys):
    import sys

    monkeypatch.setattr(sys.stdin, "isatty", lambda: True)
    monkeypatch.setattr(sys.stdout, "isatty", lambda: True)
    monkeypatch.setattr("builtins.input", lambda prompt: "0")
    assert cli.main(["--lang", "en", "--no-color"], root=tree, context=context) == 0
    out = capsys.readouterr().out
    assert out.index("NO MACHINE LEFT BEHIND") < out.index("Office / study")
    assert out.index("Office / study") < out.index("1  Technical details")

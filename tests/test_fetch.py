import json

import pytest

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
    assert ("fetch_cpu_frequency", "3400 / 3900 MHz") in rows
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
    assert any("Not dead. Just forgotten." in line for line in LOGO)

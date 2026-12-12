import json
import time

from nmlb.cli import messages
from nmlb.collectors.reader import Reader
from nmlb.fetch import groups, parse_extra, video_profiles
from nmlb.inventory import cpu_features, extended_inventory


def test_extended_native_inventory(tree, report):
    def write(path, value):
        leaf = tree / path
        leaf.parent.mkdir(parents=True, exist_ok=True)
        leaf.write_text(value)

    write("proc/cpuinfo", "flags: lm sse2 avx vmx\n\nflags: lm sse2 vmx\n")
    base = "sys/devices/system/cpu/cpu0/cache/index0/"
    write(base + "level", "1")
    write(base + "type", "Data")
    write(base + "size", "32K")
    write("sys/class/hwmon/hwmon0/name", "coretemp")
    write("sys/class/hwmon/hwmon0/temp1_input", "45000")
    write("sys/class/hwmon/hwmon0/temp1_label", "Package")
    write("sys/class/dmi/id/board_version", "Rev 1")
    write("sys/class/dmi/id/board_serial", "PRIVATE-CANARY")
    reader = Reader(tree, time.monotonic() + 2)
    assert cpu_features(reader) == ["lm", "sse2", "vmx"]
    detail = extended_inventory(tree, report, messages("en"))
    assert "Cache: L1 Data · 32K (CPU0)" in detail["cpu"]
    assert "Temperature: coretemp · Package · 45.0 °C" in detail["thermal"]
    assert "Board revision: Rev 1" in detail["platform"]
    assert "PRIVATE-CANARY" not in str(detail)


def test_extended_fastfetch_allowlist(report):
    data = [
        {"type": "Shell", "result": {"prettyName": "bash", "version": "5.3.15"}},
        {
            "type": "Display",
            "result": [
                {
                    "name": "Monitor",
                    "type": "External",
                    "output": {"width": 1366, "height": 768, "refreshRate": 60},
                    "physical": {"width": 708, "height": 398},
                    "serial": "PRIVATE-CANARY",
                }
            ],
        },
        {
            "type": "PhysicalMemory",
            "result": [
                {"installed": False, "locator": "DIMM B1"},
                {
                    "installed": True,
                    "size": 8 * 2**30,
                    "type": "DDR3",
                    "runningSpeed": 1600,
                    "locator": "DIMM A1",
                    "serial": "PRIVATE-CANARY",
                },
            ],
        },
        {"type": "Memory", "result": {"used": 4 * 2**30, "total": 16 * 2**30}},
    ]
    rows = parse_extra(json.dumps(data).encode())
    assert ("fetch_shell", "bash 5.3.15") in rows
    assert ("inv_empty_slot", "DIMM B1") in rows
    assert any("1600 MT/s" in str(row) for row in rows)
    assert any('32.0"' in str(row) for row in rows)
    assert "PRIVATE-CANARY" not in str(rows)
    summary = groups(report, messages("en"), rows, {}, (), False)
    assert "(25%)" in str(summary)
    assert "DIMM B1" not in str(summary)


def test_video_profile_allowlist():
    raw = b"private /home/name\nVAProfileH264Main : VAEntrypointVLD\n"
    assert video_profiles(raw) == [
        ("inv_va_profile", "VAProfileH264Main: VAEntrypointVLD")
    ]


def test_shell_process_is_not_a_shell(report):
    payload = [{"type": "Shell", "result": {"prettyName": "nmlb", "version": "0.1.0"}}]
    assert parse_extra(json.dumps(payload).encode()) == []
    sections = groups(
        report,
        messages("en"),
        [("fetch_shell", "nmlb")],
        {"fetch_shell": "bash 5.3.15"},
        (),
        False,
    )
    assert "Shell: bash 5.3.15" in sections[0]
    assert not any("Shell: nmlb" in line for line in sections[0])


def test_component_groups_without_sources(report):
    sections = groups(
        report,
        messages("en"),
        [("fetch_gpu", "Example GPU")],
        {},
        (),
        True,
        component=True,
        sources=False,
    )
    assert "GPU: Example GPU" in sections["graphics"]
    assert not any("[Linux]" in line for lines in sections.values() for line in lines)
    assert any("Synthetic CPU" in line for line in sections["cpu"])

import json
import time

import pytest

from nmlb.cli import messages
from nmlb.collectors.reader import Reader
from nmlb.fetch import groups, parse_extra, video_profiles
from nmlb.inventory import cpu_features, extended_inventory, refine_inventory
from nmlb.model import detected, unknown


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


def test_refine_inventory_preserves_details_without_duplicates():
    msg = messages("en")
    data = {
        "platform": [
            "Firmware: BIOS · Vendor · 4.6.5",
            "Firmware vendor: Vendor",
            "Firmware version: 4.6.5",
        ],
        "cpu": ["CPU (max frequency): 3900 MHz", "CPU0 maximum frequency: 3900 MHz"],
        "memory": [
            "RAM (used / usable): 4 GiB / 16 GiB (25%)",
            "RAM visible to kernel: 16 GiB",
        ],
        "storage": ["Drive model: Test SSD", "Block device: sda · Test SSD · 120 GiB"],
        "network": [
            "Private IP (physical interfaces): 192.168.0.2",
            "Private address and prefix: eth0: 192.168.0.2/24",
        ],
    }
    result = refine_inventory(data, msg)
    assert "Firmware vendor: Vendor" not in result["platform"]
    assert "Firmware version: 4.6.5" not in result["platform"]
    assert "Motherboard: Model not detected" in result["platform"]
    assert result["cpu"] == ["CPU0 maximum frequency: 3900 MHz"]
    assert "RAM visible to kernel: 16 GiB" not in result["memory"]
    assert any("Physical modules not detected" in line for line in result["memory"])
    assert result["storage"] == ["Block device: sda · Test SSD · 120 GiB"]
    assert result["network"] == ["Private address and prefix: eth0: 192.168.0.2/24"]


def test_refine_inventory_retains_distinct_values_and_verbose_evidence():
    msg = messages("en")
    cpu = ["CPU (max frequency): 3900 MHz", "CPU0 maximum frequency: 3800 MHz"]
    assert refine_inventory({"cpu": cpu.copy()}, msg)["cpu"] == cpu
    assert refine_inventory({"cpu": cpu.copy()}, msg, verbose=True)["cpu"] == cpu


def test_oem_placeholders_and_bios_date(tree, report):
    from nmlb.collectors.system import firmware, machine
    from nmlb.live import observations

    dmi = tree / "sys/class/dmi/id"
    dmi.mkdir(parents=True, exist_ok=True)
    for name, value in (
        ("sys_vendor", "To be filled by O.E.M."),
        ("product_name", "To be filled by O.E.M."),
        ("board_vendor", ""),
        ("board_name", ""),
        ("board_version", ""),
        ("bios_date", "10/16/2023"),
    ):
        (dmi / name).write_text(value + "\n")
    reader = Reader(tree, time.monotonic() + 2)
    assert machine(reader)["vendor"]["value"] is None
    assert machine(reader)["model"]["value"] is None
    assert "fetch_board" not in observations(tree)
    report["firmware"] = firmware(reader)
    detail = extended_inventory(tree, report, messages("en"))
    assert "Firmware date: 10/16/2023" in detail["platform"]


def test_graphics_api_json():
    data = [
        {
            "type": "OpenGL",
            "result": {
                "version": "4.2 (Compatibility Profile) Mesa 26.2.8",
                "renderer": "Mesa Intel HD Graphics 4000",
            },
        },
        {
            "type": "Vulkan",
            "result": {
                "apiVersion": "1.2.354",
                "driver": "Intel open-source Mesa driver",
                "gpus": [{"name": "Intel HD Graphics 4000"}],
            },
        },
    ]
    rows = parse_extra(json.dumps(data).encode())
    assert ("inv_opengl", "4.2 (Compatibility Profile) Mesa 26.2.8") in rows
    assert ("inv_vulkan", "1.2.354") in rows
    assert ("inv_vulkan_device", "Intel HD Graphics 4000") in rows
    assert ("inv_vulkan_driver", "Intel open-source Mesa driver") in rows


def test_fastfetch_duplicate_vulkan_device_id():
    data = b"""[
        {"type":"OpenGL","result":{"version":"4.2 (Compatibility Profile) Mesa 26.2.8"}},
        {"type":"Vulkan","result":{"apiVersion":"1.2.354","gpus":[
            {"name":"Intel HD Graphics 4000","deviceId":354,"deviceId":354}
        ]}}
    ]"""
    rows = parse_extra(data)
    assert ("inv_opengl", "4.2 (Compatibility Profile) Mesa 26.2.8") in rows
    assert ("inv_vulkan", "1.2.354") in rows
    assert ("inv_vulkan_device", "Intel HD Graphics 4000") in rows


@pytest.mark.parametrize(
    "module, fragment",
    [
        ("Vulkan", '"deviceId":354,"deviceId":355'),
        ("Vulkan", '"deviceId":true,"deviceId":1'),
        ("Vulkan", '"deviceId":354,"deviceId":354,"deviceId":354'),
        ("Vulkan", '"name":"one","name":"two"'),
        ("GPU", '"deviceId":354,"deviceId":354'),
    ],
)
def test_fastfetch_rejects_other_duplicates(module, fragment):
    data = (
        '[{"type":"' + module + '","result":{"gpus":[{' + fragment + "}]}}]"
    ).encode()
    with pytest.raises(ValueError):
        parse_extra(data)


def test_fastfetch_rejects_duplicate_id_outside_gpu():
    data = b'[{"type":"Vulkan","result":{"deviceId":354,"deviceId":354}}]'
    with pytest.raises(ValueError):
        parse_extra(data)


@pytest.mark.parametrize("lang", ["en", "pt-BR"])
def test_emmc_inventory(tree, report, lang):
    path = tree / "sys/block/mmcblk2/device"
    path.mkdir(parents=True)
    (path / "name").write_text("HBG4a2")
    (path.parent / "size").write_text("61071360")
    report["storage"]["devices"] = [
        {
            "id": "disk0",
            "interface": detected("mmc", "sysfs:block"),
            "health": {
                "smart_overall": unknown("not_applicable"),
                "pending_sectors": unknown("not_applicable"),
                "reallocated_sectors": unknown("not_applicable"),
                "emmc_pre_eol_raw": detected("0x01", "sysfs:mmc"),
                "emmc_life_a_raw": detected("0x01", "sysfs:mmc"),
                "emmc_life_b_raw": detected("0x06", "sysfs:mmc"),
            },
        }
    ]
    msg = messages(lang)
    rows = extended_inventory(tree, report, msg)["storage"]
    assert any("mmcblk2 · HBG4a2" in line for line in rows)
    assert msg["normal"].format(device="disk0") in rows
    assert msg["wear"].format(device="disk0", indicator="life_b", low=50, high=60) in rows
    assert any(msg["inv_smart_not_applicable"] in line for line in rows)
    assert not any(msg["inv_smart_pending"] in line for line in rows)


def test_cherry_trail_pci_inventory(tree, report):
    path = tree / "sys/bus/pci/devices/0000:00:02.0"
    path.mkdir(parents=True)
    for name, value in (
        ("vendor", "0x8086"),
        ("device", "0x22b0"),
        ("class", "0x030000"),
    ):
        (path / name).write_text(value)
    detail = extended_inventory(tree, report, messages("en"))
    assert any("Cherry Trail" in line for line in detail["graphics"])

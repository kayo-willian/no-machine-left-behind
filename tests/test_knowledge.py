"""Official install constraints applied to simulated machines, never benchmarks."""

from copy import deepcopy
from datetime import datetime, timedelta, timezone

import pytest
from jsonschema import Draft202012Validator

from nmlb import catalog
from nmlb.assess import display_report
from nmlb.assessment import assess, load_rules, validate_assessment
from nmlb.cli import messages
from nmlb.model import dumps, unknown
from nmlb.report_text import render

NOW = datetime(2026, 12, 12, tzinfo=timezone.utc)
G = 2**30


def test_packaged_records():
    schema = catalog.read("knowledge-0.1.schema")
    Draft202012Validator.check_schema(schema)
    data = catalog.read("sources")
    Draft202012Validator(schema).validate(data)
    rules = load_rules()
    assert [e["id"] for e in rules["images"]] == ["mint223", "ubuntu2404"]
    for item in rules["images"]:
        assert item["requires_64bit"]
        assert item["architecture_reference"] in rules["references"]
        assert item["id"] + "-support" in rules["references"]
    for item in data["records"]:
        assert item["redistribution_basis"] and item["record_license"] == "GPL-3.0-only"
        assert item["url"].startswith("https://")


@pytest.mark.parametrize(
    "case",
    ["id", "license", "date", "link", "range", "debian", "month", "architecture"],
)
def test_reject_bad_record(case):
    rules = load_rules()
    data = catalog.read("sources")
    row = data["records"][-1]
    if case == "id":
        row["id"] = data["records"][0]["id"]
    elif case == "license":
        del row["record_license"]
    elif case == "date":
        row["retrieved_at"] = "2026-02-30"
    elif case == "link":
        row["url"] = "file:///unsafe"
    elif case == "range":
        row["facts"]["minimum"] = "6 GB"
    elif case == "debian":
        data["records"][0]["facts"]["catalog_id"] = "absent"
    elif case == "month":
        row["facts"]["support_month"] = "2025-01"
    else:
        row["facts"]["architecture"] = "other"
    refs = {
        k: v
        for k, v in rules["references"].items()
        if not k.startswith(("mint223", "ubuntu2404"))
    }
    with pytest.raises(ValueError):
        catalog.images(rules["distributions"], refs, data)


def simulation(report, ram, disk, bits=True):
    def declared(value):
        return {"source": "manual", "value": value} if value is not None else unknown()

    report.update(mode="manual", collection={"collectors": []})
    from nmlb.model import empty_section
    from nmlb.scan import COLLECTORS

    report.update({k: empty_section(k, "not_provided") for k in COLLECTORS})
    report["cpu"].update(architecture=declared("x86"), cpu_64bit_capable=declared(bits))
    report["memory"]["installed_bytes"] = declared(ram)
    report["storage"].update(
        enumeration="complete",
        devices=[
            dict(
                id="disk0",
                size_bytes=declared(disk),
                removable=declared(False),
                interface=declared("nvme"),
                media=unknown(),
                model=unknown(),
                health={
                    k: unknown()
                    for k in (
                        "smart_overall",
                        "pending_sectors",
                        "reallocated_sectors",
                        "emmc_pre_eol_raw",
                        "emmc_life_a_raw",
                        "emmc_life_b_raw",
                    )
                },
            )
        ],
    )
    return report


@pytest.mark.parametrize(
    "image,ram,disk,status",
    [
        ("mint223_desktop", 2 * G, 20 * G, "candidate"),
        ("mint223_desktop", 2 * G - 1, 20 * G, "limited"),
        ("mint223_desktop", 2 * G, 20 * G - 1, "limited"),
        ("ubuntu2404_no_desktop", 3 * G, 5 * G, "candidate"),
        ("ubuntu2404_no_desktop", 3 * G, 5 * G - 1, "limited"),
        ("ubuntu2404_no_desktop", 3 * G // 2, 5 * G, "limited"),
        ("ubuntu2404_no_desktop", 3 * G // 2 - 1, 5 * G, "limited"),
        ("ubuntu2404_no_desktop", None, 5 * G, "not_evaluable"),
    ],
)
def test_thresholds(report, image, ram, disk, status):
    machine = simulation(report, ram, disk)
    rules = load_rules()
    original = assess(dumps(machine), NOW, rules)
    before = deepcopy(original)
    view = display_report(machine, original, rules)
    assert original == before and "supplemental" not in original
    validate_assessment(original, rules)
    rows = {row["id"]: row for row in view["supplemental"]}
    assert rows[image]["verdict"] == status
    assert "recommended" not in rows["mint223_desktop"]["params"]
    assert "display_1024x768" in rows["mint223_desktop"]["checks"]
    assert "suggested_25_GB" in rows["ubuntu2404_no_desktop"]["checks"]
    if ram in (3 * G // 2, 3 * G // 2 - 1):
        assert rows[image]["params"]["ram"] == ("low" if ram == 3 * G // 2 else "below")
    for lang in ("en", "pt-BR"):
        text = render(view, messages(lang), rules["references"]).decode()
        for term in (
            "1.5 GB",
            "25 GB",
            "1024×768",
            "Linux Mint 22.3",
            "Ubuntu Server 24.04 LTS",
            "2029-04",
            "2029-05",
        ):
            assert term in text


@pytest.mark.parametrize(
    "days,bits,verdict",
    [
        (0, False, "not_recommended"),
        (0, None, "not_evaluable"),
        (-1, True, "not_evaluable"),
        (180, True, "candidate"),
        (181, True, "not_evaluable"),
    ],
)
def test_image_constraints(report, days, bits, verdict):
    machine = simulation(report, 4 * G, 32 * G, bits)
    rules = load_rules()
    r = assess(dumps(machine), NOW + timedelta(days=days), rules)
    assert [
        row["verdict"] for row in display_report(machine, r, rules)["supplemental"]
    ] == [verdict] * 2


def test_summary_limits_and_64bit_preference(report):
    from nmlb.fetch import options

    machine = simulation(report, 4 * G, 16 * G)
    rules = load_rules()
    assessment = assess(dumps(machine), NOW, rules)
    lines = list(options(display_report(machine, assessment, rules), messages("en")))
    assert any("Debian 13 amd64" in line for line in lines)
    assert not any("i386" in line for line in lines)
    assert any("Linux Mint" in line and "20 GB" in line for line in lines)
    assert any("Ubuntu Server" in line and "Candidate" in line for line in lines)

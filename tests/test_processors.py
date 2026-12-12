import pytest

from nmlb.processors import processor_spec, records
from nmlb.workloads import AREAS, PROFILES, area_details, grouped, overview_workloads


@pytest.mark.parametrize(
    "name,expected",
    [
        ("Intel(R) Core(TM) i7-3770 CPU @ 3.40GHz", "intel-i7-3770"),
        ("Intel(R) Atom(TM) x5-Z8350 CPU @ 1.44GHz", "intel-atom-x5-z8350"),
        ("Intel Core i7-3770K", None),
        ("Intel Core i7-3770S", None),
        ("Unknown CPU", None),
        (None, None),
    ],
)
def test_exact_processor_match(name, expected):
    result = processor_spec(name)
    assert (result["id"] if result else None) == expected


def test_processor_sources():
    for row in records():
        assert row["url"].startswith("https://www.intel.com/")
        assert row["record_license"] == "GPL-3.0-only"
        assert row["facts"]["base_mhz"] <= row["facts"]["max_mhz"]
        assert row["evidence_class"] == "manufacturer_specification"


def test_grouped_retains_every_profile(report):
    from nmlb.cli import messages

    msg = messages("en")
    text = "\n".join(grouped(report, {"findings": []}, msg))
    for name, *_ in PROFILES:
        assert msg["workload_" + name] in text
    assert "Pi-hole" in text
    assert "KVM/QEMU" in text


def test_reuse_areas_cover_all_profiles(report):
    from nmlb.cli import messages

    names = [name for _, members in AREAS for name in members]
    assert sorted(names) == sorted(name for name, *_ in PROFILES)
    for lang in ("en", "pt-BR"):
        msg = messages(lang)
        overview = list(overview_workloads(report, {"findings": []}, msg))
        assert len(overview) == len(AREAS) + 1
        for area, members in AREAS:
            text = "\n".join(area_details(report, {"findings": []}, msg, area))
            for name in members:
                assert msg["workload_" + name] in text
                assert msg["reuse_next_" + name] in text

import pytest

from nmlb import cli, fetch
from nmlb.workloads import PROFILES, evaluate_workloads


def test_workload_count_and_critical_storage(report):
    results = evaluate_workloads(report, {"findings": []})
    assert len(results) == len(PROFILES) == 14
    assert len({row[0] for row in results}) == 14
    assert all(row[1] != "candidate" for row in results)
    blocked = evaluate_workloads(
        report, {"findings": [{"severity": "critical", "category": "storage"}]}
    )
    assert all(row[1] == "blocked" for row in blocked)


@pytest.mark.parametrize("width", [80, 100, 120])
def test_wordmark_next_to_system(report, width):
    from datetime import datetime, timezone

    from nmlb.assessment import assess, load_rules
    from nmlb.model import dumps

    result = assess(dumps(report), datetime.now(timezone.utc), load_rules())
    view = fetch.fetch_view(report, result, cli.messages("en"), [], width)
    first = view.splitlines()[0]
    assert "NO MACHINE LEFT BEHIND" in first
    assert first.index("NO MACHINE LEFT BEHIND") >= max(map(len, fetch.LOGO))
    assert all(len(line) <= width for line in view.splitlines())

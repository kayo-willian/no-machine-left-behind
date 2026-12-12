"""Packaged, reviewed facts only. No fetching or application of remote rules."""

import json
from datetime import date
from importlib.resources import files

from .assess import byte_count
from .model import _matches, _unique


def read(name):
    data = files("nmlb").joinpath("knowledge", name + ".json").read_bytes()
    return json.loads(data, object_pairs_hook=_unique)


def images(catalog, references, data):
    schema = read("knowledge-0.1.schema")
    if not _matches(data, schema, schema):
        raise ValueError("Invalid knowledge base")
    by_id = {entry["id"]: entry for entry in catalog}
    seen = set()
    additions = []
    for row in data["records"]:
        key = row["id"]
        if key in seen or key in by_id or key in references:
            raise ValueError("Duplicate knowledge ID")
        seen.add(key)
        verified = date.fromisoformat(row["retrieved_at"])
        facts = row["facts"]
        if "catalog_id" in facts:
            item = by_id.get(facts["catalog_id"])
            if not item or references[item["reference"]] != row["url"]:
                raise ValueError("Unresolved catalog reference")
            continue
        if row["evidence_class"] != "documented_requirement":
            continue
        if date.fromisoformat(facts["support_month"] + "-01") <= verified:
            raise ValueError("Invalid support window")
        limits = {
            name: facts[name]
            for name in ("minimum", "recommended", "disk")
            if name in facts
        }
        if byte_count(limits.get("recommended", limits["minimum"])) < byte_count(
            limits["minimum"]
        ):
            raise ValueError("Invalid RAM range")
        if any(k in references for k in (key + "-support", key + "-arch")):
            raise ValueError("Duplicate reference ID")
        references[key] = row["url"]
        references[key + "-support"] = facts["support_url"]
        references[key + "-arch"] = facts["architecture_url"]
        conditions = []
        if "display" in facts:
            conditions.append("display_" + facts["display"])
        if "suggested_disk" in facts:
            conditions.append("suggested_" + facts["suggested_disk"].replace(" ", "_"))
        additions.append(
            dict(
                id=key,
                name=row["subject"],
                image=facts["image"],
                active=True,
                requires_64bit=True,
                verified_at=row["retrieved_at"],
                support_month=facts["support_month"],
                minimum_only="recommended" not in facts,
                support_end=None,
                reference=key,
                architecture_reference=key + "-arch",
                conditions=conditions,
                requirements={facts["mode"]: limits},
            )
        )
    return additions

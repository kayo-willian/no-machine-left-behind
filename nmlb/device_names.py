"""Resolve known device IDs without inferring compatibility or performance."""

from functools import lru_cache

from .catalog import read


@lru_cache(maxsize=1)
def records():
    return {
        (row["bus"], row["vendor_id"], row["device_id"]): row["name"]
        for row in read("devices")["records"]
    }


def device_name(adapter):
    bus, vendor, device = (
        adapter.get(key, {}).get("value") for key in ("bus", "vendor_id", "device_id")
    )
    if not all(isinstance(v, str) for v in (bus, vendor, device)):
        return ""
    key = (bus, vendor.lower().removeprefix("0x"), device.lower().removeprefix("0x"))
    return records().get(key, "")

"""Small offline manufacturer catalog. Never substitute specifications for facts."""

import re
from functools import lru_cache

from .catalog import read


@lru_cache(maxsize=1)
def records():
    data = read("processors")
    if data["version"] != "0.1":
        raise ValueError("Unknown processor catalog version")
    return tuple(data["records"])


def processor_spec(model):
    if not isinstance(model, str):
        return None
    # Match the exact SKU, not a suffix variant (3770K/S/T, for example).
    normalized = re.sub(r"\((?:R|TM)\)|[®™]", "", model, flags=re.I)
    if not re.match(r"^intel\b", normalized.strip(), re.I):
        return None
    for item in records():
        pattern = r"(?<![\w-])" + re.escape(item["model"]) + r"(?![\w-])"
        if re.search(pattern, normalized, re.I):
            return item
    return None

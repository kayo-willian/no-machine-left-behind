"""Validated optional names for automatically collected reports."""

import sys

from .collectors.common import description


class Cancelled(Exception):
    pass


def prompt(text):
    print(text, end=" ", file=sys.stderr, flush=True)
    value = input("").strip()
    if value.casefold() == "/q":
        raise Cancelled
    return value


def label(text):
    name = description(text)
    if len(name) > 80:
        raise ValueError
    return name


def ask_label(msg):
    while True:
        text = prompt(msg["label_prompt"])
        if not text:
            return None
        try:
            return label(text)
        except ValueError:
            print(msg["bad_answer"], file=sys.stderr)

"""Report library, publication and import regression tests."""

import io
import os
import stat
import sys

import pytest

from nmlb import cli, reports
from nmlb.model import dumps, loads
from nmlb.scan import Context

LINUX = Context("linux", False, 10000, "3.13", "host-release", "aarch64", 64)


@pytest.fixture
def home(private, monkeypatch):
    monkeypatch.setenv("HOME", str(private))
    monkeypatch.delenv("XDG_CONFIG_HOME", raising=False)
    monkeypatch.setenv("NMLB_LANG", "en")
    return private


def answers(monkeypatch, values):
    monkeypatch.setattr(sys, "stdin", io.StringIO("".join(a + "\n" for a in values)))


def forbid(*args):
    pytest.fail("Must not inspect the local computer")


def configure(home, path):
    config = home / ".config"
    config.mkdir(mode=0o700)
    (config / "user-dirs.dirs").write_text(f'XDG_DOCUMENTS_DIR="{path}"\n')


def test_destination(home, monkeypatch, context, capsys, report):
    docs = home / "Meus documentos"
    docs.mkdir(mode=0o700)
    configure(home, "$HOME/Meus documentos")
    folder = docs / "NMLB/reports"
    assert reports.library() == folder and not folder.exists()
    monkeypatch.setattr(cli, "scan", lambda *a: report)
    assert cli.main(["scan", "--label", "Work"], context=context) == 0
    (path,) = folder.iterdir()
    assert loads(path.read_bytes())["label"] == "Work"
    assert stat.S_IMODE(folder.stat().st_mode) == 0o700
    assert stat.S_IMODE(path.stat().st_mode) == 0o600
    assert str(home) not in capsys.readouterr().err
    assert cli.main(["assess", str(path)], context=LINUX) == 0


@pytest.mark.parametrize(
    "path",
    [
        "$HOME/gone",
        "$HOME/unsafe",
        "$HOME/link",
        "$HOME/../other",
        "$(touch unsafe)",
        "$HOME/",
    ],
)
def test_fallback(home, path):
    configure(home, path)
    (home / "unsafe").mkdir()
    (home / "unsafe").chmod(0o777)
    (home / "link").symlink_to(home)
    assert reports.library() == home / "NMLB/reports"
    assert not (home / "NMLB").exists()


def test_absolute_docs_and_config(home, monkeypatch):
    config = home / "config"
    config.mkdir(mode=0o700)
    docs = home / "data"
    docs.mkdir(mode=0o700)
    (config / "user-dirs.dirs").write_text(f'XDG_DOCUMENTS_DIR="{docs}"')
    monkeypatch.setenv("XDG_CONFIG_HOME", str(config))
    assert reports.library() == docs / "NMLB/reports"


def test_same_second(home, report, monkeypatch):
    monkeypatch.setattr(cli, "scan", lambda *a: report)
    for name in ("One", "Two"):
        assert cli.main(["scan", "--force", "--label", name]) == 0
    assert {loads(p.read_bytes())["label"] for p in reports.library().iterdir()} == {
        "One",
        "Two",
    }


def test_no_unsafe_directory(home, report, monkeypatch):
    monkeypatch.setattr(cli, "scan", lambda *a: report)
    (home / "NMLB").symlink_to(home)
    assert cli.main(["scan"]) == 5
    assert not (home / "reports").exists()


def test_ignore_invalid_saved(home, report, monkeypatch, capsys):
    folder = reports.library(True)
    (folder / "bad.json").write_bytes(b"{}")
    (folder / "bad-link.json").symlink_to(folder / "safe.json")
    os.mkfifo(folder / "pipe.json")
    data = dumps(dict(report, label="LabPC"))
    (folder / "control.json").write_bytes(data.replace(b"LabPC", rb"\u001b[31mLab\nPC"))
    (folder / "safe.json").write_bytes(data)
    answers(monkeypatch, ["2", "1"])
    assert reports.browse(cli.messages("en"), lambda k: None) == data
    out = capsys.readouterr().out
    assert "1  LabPC" in out and "2  " not in out and "\033" not in out


def test_external_import(home, report, monkeypatch, capsys):
    path = home / "external.json"
    path.write_bytes(dumps(report))
    monkeypatch.setattr(cli, "scan", forbid)
    monkeypatch.setattr(cli, "observations", forbid)
    monkeypatch.setattr(cli, "private_addresses", forbid)
    monkeypatch.setattr(cli, "collect_extra", forbid)
    options = cli.parse(["--no-color"])
    msg = cli.messages("en")
    assert cli.show_saved_report(path.read_bytes(), msg, forbid, options) == 0
    out, err = capsys.readouterr()
    assert "Synthetic CPU" in out
    assert "NO MACHINE LEFT BEHIND" in out
    assert msg["saved_view"] in out
    assert not err.strip()
    assert not (home / "NMLB").exists()


def test_library_changed_after_display(home, report, monkeypatch, capsys):
    folder = reports.library(True)
    path = folder / "machine.json"
    path.write_bytes(dumps(report))
    calls = []

    def replace(prompt=""):
        calls.append(prompt)
        if len(calls) > 1:
            return ""
        path.rename(folder / "previous.json")
        path.write_bytes(dumps(dict(report, label="Other")))
        return "1"

    monkeypatch.setattr("builtins.input", replace)
    warnings = []
    assert reports.browse(cli.messages("en"), warnings.append) is None
    assert warnings == ["invalid"]
    out = capsys.readouterr().out
    assert "2  Other" in out


def test_browse_quit_returns_none(home, report, monkeypatch):
    folder = reports.library(True)
    (folder / "machine.json").write_bytes(dumps(report))
    monkeypatch.setattr("builtins.input", lambda prompt: "/q")
    assert reports.browse(cli.messages("en"), lambda k: None) is None


def test_browse_import_quit_returns_none(home, report, monkeypatch):
    folder = reports.library(True)
    (folder / "machine.json").write_bytes(dumps(report))
    choices = iter(["i", "/q"])
    monkeypatch.setattr("builtins.input", lambda prompt: next(choices))
    assert reports.browse(cli.messages("en"), lambda k: None) is None


def test_browse_import_empty_goes_back_to_list(home, report, monkeypatch):
    folder = reports.library(True)
    (folder / "machine.json").write_bytes(dumps(report))
    # Enter at the path prompt goes back to the report prompt (#9), then /q exits.
    choices = iter(["i", "", "/q"])
    monkeypatch.setattr("builtins.input", lambda prompt: next(choices))
    warnings = []
    assert reports.browse(cli.messages("en"), warnings.append) is None
    assert warnings == []

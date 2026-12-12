import argparse
import json
import os
import shutil
import sys
from datetime import datetime, timezone
from importlib.resources import files
from pathlib import Path

from .assess import display_report
from .assessment import (
    assess_with_machine,
    load_rules,
    validate_assessment,
    validate_previous,
)
from .fetch import (
    collect_extra,
    collect_video_profiles,
    configured_shell_version,
    fetch_view,
    groups,
    wrap,
)
from .inventory import extended_inventory, merge_extra, refine_inventory
from .io import publish, read_report
from .live import observations, private_addresses
from .manual import Cancelled, Form, ask_label, label, questionnaire
from .model import dumps, walk_facts
from .report_text import render, validate_text
from .reports import browse, store
from .reuse import choose, explore, heading
from .reuse_capacity import improvements, os_advice, resources
from .scan import VERSION, Context, scan
from .summary import hardware, palette, size, summary


class Parser(argparse.ArgumentParser):
    def __init__(self, **kwargs):
        super().__init__(add_help=False, allow_abbrev=False, **kwargs)
        self.add_argument("-h", "--help", action="store_true")

    def error(self, message):
        raise ValueError


def parse(argv):
    parser = Parser(prog="nmlb")
    parser.add_argument("--lang", choices=["en", "pt-BR"])
    parser.add_argument("--no-color", action="store_true")
    parser.add_argument("--verbose", action="store_true")
    parser.add_argument("--version", action="store_true")
    commands = parser.add_subparsers(dest="command")
    for name in ("scan", "assess", "check", "manual"):
        sub = commands.add_parser(name)
        for flag in ("--verbose", "--no-color"):
            sub.add_argument(flag, action="store_true", default=argparse.SUPPRESS)
        sub.add_argument(
            "-o", dest="output", default=None if name in ("scan", "manual") else "-"
        )
        sub.add_argument("--force", action="store_true")
        if name in ("scan", "manual"):
            sub.add_argument("--label")
        else:
            sub.add_argument("--format", choices=("text", "json"), default="text")
        if name == "assess":
            sub.add_argument("report", nargs="?")
    for name in ("fetch", "info", "menu"):
        sub = commands.add_parser(name)
        for flag in ("--verbose", "--no-color"):
            sub.add_argument(flag, action="store_true", default=argparse.SUPPRESS)
    return parser.parse_args(argv)


def messages(lang):
    if not lang:
        lang = os.getenv("NMLB_LANG")
    if lang not in ("en", "pt-BR"):
        lang = "en"
    return json.loads(files("nmlb").joinpath("i18n", lang + ".json").read_bytes())


def main(argv=None, *, root=Path("/"), context=None):
    argv = sys.argv[1:] if argv is None else argv
    # Select translated usage errors even when argument parsing fails.
    language = None
    for index, token in enumerate(argv):
        if token in ("scan", "assess", "check", "manual", "fetch", "info", "menu"):
            break
        if token == "--lang" and index + 1 < len(argv):
            language = argv[index + 1]
        elif token.startswith("--lang="):
            language = token.partition("=")[2]
    msg = messages(language)

    def warn(key, **params):
        print(msg[key].format(**params), file=sys.stderr)

    try:
        try:
            args = parse(argv)
            if args.version:
                print("nmlb", VERSION)
                return 0
            if args.help:
                print(
                    msg[
                        {"manual": "manual_help", "menu": "menu_help"}.get(
                            args.command, args.command or "help"
                        )
                    ]
                )
                return 0
            if args.command == "assess" and not args.report:
                raise ValueError
            if args.command in ("scan", "manual") and args.label is not None:
                args.label = label(args.label)
        except ValueError:
            warn("usage")
            return 2
        system = context.system if context else sys.platform
        android = (
            context.android
            if context
            else Context.android_environment(root, os.environ)
        )
        if system != "linux" or android:
            raise NotImplementedError
        if (
            args.command in (None, "menu")
            and not args.verbose
            and sys.stdin.isatty()
            and sys.stdout.isatty()
        ):
            return dashboard(args, msg, warn, root, context)
        return execute(args, msg, warn, root, context)
    except Cancelled:
        warn("cancelled")
        return 2
    except EOFError:
        if args.command == "manual":
            warn("cancelled")
            return 2
        print()
        return 0
    except NotImplementedError:
        warn("platform")
        return 4
    except KeyboardInterrupt:
        warn("interrupt")
        return 130
    except Exception:
        warn("internal")
        return 1


def dashboard(options, msg, warn, root, context):
    """Collect once, then offer independent actions."""
    snapshot = fetch_snapshot(root, context)
    print_fetch(
        snapshot[0], snapshot[1], snapshot[3], msg, options, root, show_hint=False
    )
    color = bool(palette(sys.stdout, options.no_color))

    def local():
        return snapshot

    def section(title, lines):
        print(heading(title, color))
        print(heading("-" * 28, color))
        for line in lines:
            print("  " + line)

    while True:
        title, _, *items = msg["menu"].splitlines()
        print(heading(title, color))
        print()
        for item in items:
            number, _, description = item.partition("  ")
            print(f"{heading(number, color)}  {description}")
        answer = input(msg["choose"] + " ").strip().casefold()
        if answer in ("0", "q", "/q"):
            return 0
        if not answer:
            continue
        if answer == "1":
            explore(local, lambda: observations(root), msg, warn, options)
        elif answer == "2":
            inventory_menu(snapshot[0], snapshot[3], msg, options, root, warn, context)
        elif answer == "3":
            facts = resources(snapshot[0], observations(root))
            section(msg["catalog_bottlenecks"], improvements(facts, snapshot[1], msg))
        elif answer == "4":
            section(msg["choices"], os_advice(snapshot[0], snapshot[1], msg))
        elif answer == "5":
            try:
                name = ask_label(msg)
                machine, *_ = local()
                saved = dict(machine)
                if name:
                    saved["label"] = name
                args = parse(["scan"])
                args.verbose = options.verbose
                save_machine(args, msg, warn, saved, dumps(saved))
            except Cancelled:
                warn("cancelled")
        elif answer == "6":
            data = browse(msg, warn)
            if data is not None:
                show_saved_report(data, msg, warn, options)
        elif answer == "7":
            print(msg["contribute_hardware"])
            print(
                "https://github.com/kayo-willian/no-machine-left-behind/"
                "issues/new?template=hardware.yml"
            )
        elif answer == "8":
            choice = input("1 English   2 Português (Brasil) > ").strip()
            if choice in ("1", "2"):
                msg.update(messages("en" if choice == "1" else "pt-BR"))
            elif choice and choice.casefold() not in ("q", "/q"):
                warn("bad_answer")
        else:
            warn("retry")
        print()


def has_hardware(report):
    return any(
        f["source"] == "detected"
        for key in (
            "machine",
            "cpu",
            "memory",
            "storage",
            "firmware",
            "battery",
            "network",
            "graphics",
        )
        for f in walk_facts(report[key])
    )


def assess_manual(args, msg, warn, data):
    view = parse(["assess"])
    view.verbose = args.verbose
    view.no_color = args.no_color
    return run_assessment(view, msg, warn, data, to_stderr=args.output == "-")


def execute(args, msg, warn, root, context):
    if args.command in (None, "fetch", "info", "menu"):
        return run_fetch(args, msg, warn, root, context)
    if args.command == "assess":
        return run_assessment(args, msg, warn)
    if args.command == "manual":
        form = Form(msg)
        name = args.label
        ask_name = True
        pending = None
        while True:
            try:
                report, evaluate = questionnaire(msg, name, form, ask_name=ask_name)
            except (Cancelled, EOFError):
                if pending is not None:
                    return pending
                raise
            ask_name = False
            name = report.get("label")
            data = dumps(report)
            status = save_machine(args, msg, warn, report, data)
            if status == 0:
                if evaluate:
                    return assess_manual(args, msg, warn, data)
                return 0
            pending = status
            # Saving failed: keep the form/report for correction at review
            # or for an alternate destination. Giving up preserves status 5;
            # an assessment is only shown after a successful save.
            while True:
                print(msg["save_retry"], end=" ", file=sys.stderr, flush=True)
                try:
                    choice = input("").strip()
                except (EOFError, StopIteration):
                    return status
                lowered = choice.casefold()
                if lowered in ("", "/q", "q"):
                    return status
                if lowered == "r":
                    break
                if args.output != choice:
                    args.output = choice
                    args.force = False
                status = save_machine(args, msg, warn, report, data)
                if status == 0:
                    if evaluate:
                        return assess_manual(args, msg, warn, data)
                    return 0
    report = scan(context or Context.local(root, os.environ), root)
    if args.command == "scan" and args.label is not None:
        report["label"] = args.label
    data = dumps(report)
    if args.command == "check":
        status = run_assessment(args, msg, warn, data, interactive_details=False)
    else:
        status = save_machine(args, msg, warn, report, data)
    if not status and not has_hardware(report):
        warn("empty")
        return 6
    return status


def save_machine(args, msg, warn, report, data):
    stamp = report["generated_at"].replace("-", "").replace(":", "")
    try:
        if args.output == "-":
            sys.stdout.buffer.write(data)
            sys.stdout.buffer.flush()
        elif args.output is None:
            name, folder = store(data, stamp)
            warn("default_saved", folder=folder, name=name)
        else:
            publish(args.output, data, args.force)
            warn("saved")
    except (OSError, ValueError):
        warn("output")
        return 5
    if report["mode"] == "manual":
        warn(
            "manual_summary"
            if any(f["source"] == "manual" for f in walk_facts(report))
            else "manual_empty"
        )
        return 0
    warn(
        "summary",
        model=report["cpu"]["model_name"]["value"] or msg["unknown"],
        arch=report["cpu"]["architecture"]["value"] or msg["unknown"],
        ram=size(report["memory"]["usable_bytes"]["value"], msg),
    )
    warn("smart")
    if args.verbose:
        warn("verbose_scan")
        for collector in report["collection"]["collectors"]:
            print(
                "  ",
                collector["id"],
                collector["status"],
                collector.get("reason", ""),
                file=sys.stderr,
            )
    return 0


def run_assessment(
    args, msg, warn, data=None, *, to_stderr=False, interactive_details=True
):
    rules = load_rules()
    try:
        source = None
        if data is None:
            data, source = read_report(
                args.report, sys.stdin.buffer if args.report == "-" else None
            )
        machine, result = assess_with_machine(data, datetime.now(timezone.utc), rules)
    except (OSError, ValueError, OverflowError, RecursionError):
        warn("invalid")
        return 3
    validate_assessment(result, rules)
    interactive = False
    if args.format == "text":
        result = display_report(machine, result, rules)
    if args.format == "json":
        output = (
            json.dumps(
                result, sort_keys=True, ensure_ascii=False, allow_nan=False, indent=2
            )
            + "\n"
        ).encode()

        def validate(data):
            validate_previous(data, rules)
    elif args.verbose:
        output = render(result, msg, rules["references"], hardware(machine, msg))
        validate = validate_text
    else:
        terminal = not to_stderr and args.output == "-" and sys.stdout.isatty()
        interactive = interactive_details and terminal and sys.stdin.isatty()
        colors = palette(sys.stdout, args.no_color) if terminal else {}
        width = min(80, shutil.get_terminal_size().columns) if terminal else 80
        output = summary(machine, result, msg, colors, width)
        validate = validate_text
    try:
        if to_stderr:
            sys.stderr.write(output.decode())
        elif args.output == "-":
            sys.stdout.buffer.write(output)
            sys.stdout.buffer.flush()
        else:
            publish(
                args.output,
                output,
                args.force,
                validate=validate,
                source=source,
                text_report=args.format == "text",
                compact=args.format == "text" and not args.verbose,
            )
            warn("saved")
    except (ValueError, OSError):
        warn("output")
        return 5
    if interactive:
        details = render(result, msg, rules["references"], hardware(machine, msg))
        while True:
            print(msg["details_prompt"], end=" ", file=sys.stderr, flush=True)
            try:
                choice = input("").strip().casefold()
            except (EOFError, OSError, StopIteration):
                break
            if not choice or choice == "/q":
                break
            if choice in ("v", "d"):
                sys.stdout.buffer.write(details)
                sys.stdout.buffer.flush()
            else:
                warn("bad_answer")
    return 0


def fetch_snapshot(root, context):
    machine = scan(context or Context.local(root, os.environ), root)
    rules = load_rules()
    machine, result = assess_with_machine(
        dumps(machine), datetime.now(timezone.utc), rules
    )
    validate_assessment(result, rules)
    extra = collect_extra() if root == Path("/") and context is None else None
    return machine, display_report(machine, result, rules), rules, extra


def terminal_width():
    """Prefer the actual TTY size over stale COLUMNS environment values."""
    try:
        columns = os.get_terminal_size(sys.stdout.fileno()).columns
    except (OSError, ValueError, AttributeError):
        columns = 0
    return min(160, columns or shutil.get_terminal_size().columns or 80)


def command_name():
    name = Path(sys.argv[0]).name
    return "nmlb-experimental" if name == "nmlb-experimental" else "nmlb"


def show_saved_report(data, msg, warn, options):
    """Render only the saved machine, never the current host's live observations."""
    rules = load_rules()
    try:
        machine, result = assess_with_machine(data, datetime.now(timezone.utc), rules)
    except (OSError, ValueError, OverflowError, RecursionError):
        warn("invalid")
        return 3
    validate_assessment(result, rules)
    result = display_report(machine, result, rules)
    print_fetch(machine, result, None, msg, options, None, saved=True)
    if options.verbose:
        print(render(result, msg, rules["references"], hardware(machine, msg)).decode())
    return 0


INVENTORY_GROUPS = (
    "system",
    "platform",
    "cpu",
    "memory",
    "storage",
    "graphics",
    "network",
    "virtualization",
    "power",
    "thermal",
    "expansion",
)


def inventory_data(machine, extra, msg, root, *, verbose=False, collect_apis=False):
    native = observations(root)
    if root == Path("/") and native.get("fetch_shell"):
        if not any(key == "fetch_shell" for key, _ in extra or []):
            native["fetch_shell"] = configured_shell_version(native["fetch_shell"])
    addresses = (
        private_addresses(root)
        if sys.stdout.isatty()
        and not any(os.getenv(k) for k in ("SSH_CLIENT", "SSH_CONNECTION", "SSH_TTY"))
        else ()
    )
    data = groups(
        machine,
        msg,
        extra,
        native,
        addresses,
        True,
        component=True,
        sources=verbose,
    )
    extended = extended_inventory(
        root, machine, msg, private=bool(addresses), verbose=verbose
    )
    probes = (
        collect_extra(("OpenGL", "Vulkan"))
        if collect_apis and root == Path("/")
        else None
    )
    codecs = collect_video_profiles() if collect_apis and root == Path("/") else []
    merge_extra(
        extended, [*(extra or []), *(probes or []), *codecs], msg, verbose=verbose
    )
    for group, lines in extended.items():
        data.setdefault(group, []).extend(lines)
    return refine_inventory(data, msg, verbose=verbose)


def show_inventory(data, msg, options, selected=INVENTORY_GROUPS):
    color = bool(palette(sys.stdout, options.no_color))
    width = terminal_width() if sys.stdout.isatty() else 100
    for group in selected:
        print()
        print(heading(msg["inv_group_" + group], color))
        for line in dict.fromkeys(data.get(group, ()) or [msg["inv_not_exposed"]]):
            for part in wrap(line, max(20, width)):
                print(part)


def inventory_menu(machine, extra, msg, options, root, warn, context):
    data = inventory_data(machine, extra, msg, root, collect_apis=context is None)
    color = bool(palette(sys.stdout, options.no_color))
    labels = [msg["inv_menu_" + group] for group in INVENTORY_GROUPS]
    while True:
        index = choose(
            msg["inv_title"],
            [msg["inv_all"], *labels],
            msg,
            warn,
            color,
            first_separator=True,
        )
        if index is None:
            return
        selection = INVENTORY_GROUPS if index == 0 else (INVENTORY_GROUPS[index - 1],)
        show_inventory(data, msg, options, selection)


def print_fetch(
    machine,
    result,
    extra,
    msg,
    options,
    root,
    *,
    inventory_only=False,
    saved=False,
    show_hint=True,
    collect_apis=False,
):
    if inventory_only and not saved:
        data = inventory_data(
            machine,
            extra,
            msg,
            root,
            verbose=options.verbose,
            collect_apis=collect_apis,
        )
        print(heading(msg["inv_title"], bool(palette(sys.stdout, options.no_color))))
        show_inventory(data, msg, options)
        return
    terminal = sys.stdout.isatty()
    width = terminal_width() if terminal else 80
    colors = palette(sys.stdout, options.no_color)
    addresses = (
        private_addresses(root)
        if terminal
        and not saved
        and not any(os.getenv(k) for k in ("SSH_CLIENT", "SSH_CONNECTION", "SSH_TTY"))
        else ()
    )
    try:
        "██━".encode(sys.stdout.encoding or "ascii")
        unicode_logo = terminal
    except (UnicodeError, LookupError):
        unicode_logo = False
    detailed = not saved and (inventory_only or options.verbose)
    extended = None
    if detailed:
        extended = extended_inventory(root, machine, msg, private=bool(addresses))
        probes = (
            collect_extra(("OpenGL", "Vulkan"))
            if collect_apis and root == Path("/")
            else None
        )
        codecs = collect_video_profiles() if collect_apis and root == Path("/") else []
        merge_extra(extended, [*(extra or []), *(probes or []), *codecs], msg)
    native = {} if saved else observations(root)
    if root == Path("/") and native.get("fetch_shell"):
        if not any(key == "fetch_shell" for key, _ in extra or []):
            native["fetch_shell"] = configured_shell_version(native["fetch_shell"])
    sys.stdout.write(
        fetch_view(
            machine,
            result,
            msg,
            extra,
            width,
            bool(colors),
            native=native,
            addresses=addresses,
            detail=not saved
            and (inventory_only or options.command == "info" or options.verbose),
            inventory_only=inventory_only,
            saved=saved,
            unicode_logo=unicode_logo,
            command=command_name(),
            show_hint=show_hint,
            extended=extended,
        )
    )
    sys.stdout.flush()


def run_fetch(args, msg, warn, root, context):
    machine, result, rules, extra = fetch_snapshot(root, context)
    print_fetch(
        machine,
        result,
        extra,
        msg,
        args,
        root,
        inventory_only=args.command == "info",
        collect_apis=context is None,
    )
    if args.verbose:
        print(render(result, msg, rules["references"]).decode())
    if not has_hardware(machine):
        warn("empty")
        return 6
    return 0

import sys


def main():
    if sys.version_info < (3, 11):
        print(
            "Use Python 3.11+ on GNU/Linux.\n"
            "Use Python 3.11+ no GNU/Linux.",
            file=sys.stderr,
        )
        return 4
    from .cli import main as run

    return run()


if __name__ == "__main__":
    sys.exit(main())

"""Command-line interface for signal-brief-dedup."""

import argparse
import json
import sys
from pathlib import Path

from . import group_headlines


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="signal-brief-dedup",
        description="Group news headlines offline. Write a JSON array of headline groups.",
    )
    parser.add_argument(
        "file", nargs="?", default="-",
        help="UTF-8 file with one headline per line (default: - for standard input)",
    )
    args = parser.parse_args()
    try:
        data = sys.stdin.buffer.read() if args.file == "-" else Path(args.file).read_bytes()
        lines = data.decode("utf-8-sig").splitlines()
    except UnicodeDecodeError:
        parser.error("Expected UTF-8 text with one headline per line.")
    except OSError as exc:
        parser.error(str(exc))

    groups = group_headlines(lines)
    if not groups:
        parser.error("No headlines found. Supply one headline per line.")
    sys.stdout.buffer.write((json.dumps(groups, ensure_ascii=False) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()

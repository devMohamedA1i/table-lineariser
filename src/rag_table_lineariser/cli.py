"""CLI for rag-table-lineariser."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import linearise


def build_parser():
    p = argparse.ArgumentParser(
        prog="rag-table-lineariser",
        description="Linearise tables into header-preserving row chunks.",
    )
    p.add_argument("input", nargs="?", default="-")
    p.add_argument("--format", choices=["csv", "html", "markdown"], default="csv")
    p.add_argument("--max-rows", type=int, default=20)
    p.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        text = (
            sys.stdin.read() if args.input == "-" else Path(args.input).read_text(encoding="utf-8")
        )
        chunks = linearise(text, args.format, args.max_rows)
        if args.json:
            print(json.dumps(chunks, indent=2))
        else:
            for chunk in chunks:
                print(chunk["text"])
                print()
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

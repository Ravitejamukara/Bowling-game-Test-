"""Command-line interface for the bowling scorer."""

from __future__ import annotations

import argparse
from collections.abc import Sequence

from .scorer import score_game


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="bowling-score",
        description="Score a complete ten-pin bowling game.",
    )
    parser.add_argument(
        "rolls",
        nargs="+",
        help='Flat sequence of rolls, for example: X X X X X X X X X X X X',
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        scores = score_game(args.rolls)
    except ValueError as exc:
        parser.error(str(exc))

    print(scores)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

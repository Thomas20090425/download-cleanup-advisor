from __future__ import annotations

import argparse
from pathlib import Path

from .analyzer import analyze_directory, to_json, to_markdown


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="dca",
        description=(
            "Analyze a directory (typically Downloads) and produce "
            "safe cleanup recommendations."
        ),
    )
    parser.add_argument("directory", help="Directory to scan")
    parser.add_argument("--stale-days", type=int, default=30, help="Age threshold for stale files")
    parser.add_argument("--top", type=int, default=15, help="Max entries per section")
    parser.add_argument(
        "--format", choices=["markdown", "json"], default="markdown", help="Output format"
    )
    parser.add_argument("--out", help="Optional output file path")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    result = analyze_directory(args.directory, stale_days=args.stale_days, top_n=args.top)
    output = to_markdown(result) if args.format == "markdown" else to_json(result)

    if args.out:
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(output, encoding="utf-8")
        print(f"Report written to {out_path}")
    else:
        print(output)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

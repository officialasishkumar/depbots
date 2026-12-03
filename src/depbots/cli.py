from __future__ import annotations

import argparse
import sys


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(prog="depbots")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("scan", help="read bot configs and recent pull requests of each repository")
    p.add_argument("--repos", default="results/raw/repos.json", help="repository list (same format as dockerfrom)")
    p.add_argument("--out", default="results/raw/scan.jsonl.gz")
    p.add_argument("--workers", type=int, default=6)
    p.add_argument("--deadline", type=float, default=14400)
    p = sub.add_parser("analyze", help="write results/RESULTS.md")
    p.add_argument("--raw", default="results/raw")
    p.add_argument("--out", default="results/RESULTS.md")
    args = ap.parse_args(argv)
    if args.cmd == "scan":
        from .census import run_scan
        run_scan(args)
    else:
        from .analyze import run
        run(args)


if __name__ == "__main__":
    sys.exit(main())

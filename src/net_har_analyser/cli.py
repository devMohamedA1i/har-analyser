"""CLI for net-har-analyser."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import analyse_har, load_har, top_slow


def build_parser():
    p = argparse.ArgumentParser(
        prog="net-har-analyser", description="Analyse browser HAR archives."
    )
    p.add_argument("har", nargs="?", default="-", type=Path)
    p.add_argument("--top", type=int, default=5)
    p.add_argument("--format", choices=["text", "json"], default="text")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        data = json.loads(sys.stdin.read()) if str(args.har) == "-" else load_har(args.har)
        report = analyse_har(data)
        if args.format == "json":
            report["slowest"] = top_slow(report, args.top)
            print(json.dumps(report, indent=2))
        else:
            print(
                f"entries={report['entries']} bytes={report['total_bytes']} "
                f"cache_hits={report['cache_hits']}"
            )
            for entry in top_slow(report, args.top):
                print(
                    f"{entry['duration_ms']}ms {entry['method']} {entry['status']} {entry['url']}"
                )
            for domain in report["slow_domains"]:
                print(
                    f"domain {domain['domain']}: {domain['total_ms']}ms "
                    f"requests={domain['requests']}"
                )
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

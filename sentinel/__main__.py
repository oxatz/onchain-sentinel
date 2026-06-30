"""CLI entrypoint:  python -m sentinel <command>"""
from __future__ import annotations

import argparse
import sys

from .risk import TokenSnapshot, score_token
from .triage import triage


def _demo() -> int:
    """Run the pipeline on a couple of fixture tokens (no network)."""
    fixtures = [
        TokenSnapshot("0xC02a...6Cc2", "WETH", liquidity_usd=900_000_000,
                      holders=500_000, mint_authority_active=False, top_holder_pct=0.08),
        TokenSnapshot("0xdead...beef", "SAFEMOON2", liquidity_usd=1_200,
                      holders=12, mint_authority_active=True, top_holder_pct=0.91,
                      name_distance=1),
    ]
    for snap in fixtures:
        report = score_token(snap)
        print(triage(snap, report))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="sentinel", description="on-chain risk watcher")
    sub = parser.add_subparsers(dest="cmd")
    sub.add_parser("demo", help="run the risk pipeline on fixtures (offline)")
    watch = sub.add_parser("watch", help="watch wallets/tokens from a config file")
    watch.add_argument("--config", default="config.yaml")

    args = parser.parse_args(argv)
    if args.cmd == "demo" or args.cmd is None:
        return _demo()
    if args.cmd == "watch":
        print(f"[watch] would load {args.config} and start polling — wire up your RPCs")
        return 0
    parser.print_help()
    return 1


if __name__ == "__main__":
    sys.exit(main())

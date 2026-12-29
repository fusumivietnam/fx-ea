"""Run a private H1 CSV research check locally. No network or trading API."""
import argparse
import json
from pathlib import Path
import sys
from decimal import Decimal, InvalidOperation

from h1_csv_research import CAP_BYTES, ResearchInputError, evaluate_csv


def main(argv=None):
    parser = argparse.ArgumentParser(description="Offline H1 research; no trade execution")
    parser.add_argument("--csv", required=True, type=Path)
    parser.add_argument("--asof-utc", required=True)
    parser.add_argument("--broker", required=True)
    parser.add_argument("--symbol", required=True)
    parser.add_argument("--capture-method", required=True)
    parser.add_argument("--roundtrip-cost-price", required=True)
    args = parser.parse_args(argv)
    try:
        with args.csv.open("rb") as stream:
            raw = stream.read(CAP_BYTES + 1)
        result = evaluate_csv(
            raw, asof_utc=args.asof_utc, broker=args.broker,
            symbol=args.symbol, capture_method=args.capture_method,
            roundtrip_cost_price=Decimal(args.roundtrip_cost_price))
    except (ResearchInputError, ValueError, InvalidOperation, OSError):
        print("REJECTED: private H1 data or metadata invalid.", file=sys.stderr)
        return 2
    # Redacted aggregate only, no raw quotes, paths, broker/account or hashes.
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

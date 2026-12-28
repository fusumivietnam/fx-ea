"""Local private H1 sensitivity diagnostics, no terminal or order API."""
import argparse
import json
from pathlib import Path
import sys

from h1_csv_research import CAP_BYTES
from h1_cost_study import analyze_costs, StudyInputError


def main(argv=None):
    parser = argparse.ArgumentParser(description="Offline fixed-cost H1 research")
    parser.add_argument("--csv", type=Path, required=True)
    parser.add_argument("--asof-utc", required=True)
    parser.add_argument("--broker", required=True)
    parser.add_argument("--symbol", required=True)
    parser.add_argument("--capture-method", required=True)
    args = parser.parse_args(argv)
    try:
        with args.csv.open("rb") as handle:
            raw = handle.read(CAP_BYTES + 1)
        result = analyze_costs(raw, asof_utc=args.asof_utc,
                               broker=args.broker, symbol=args.symbol,
                               capture_method=args.capture_method)
    except (StudyInputError, OSError, ValueError):
        print("REJECTED: private H1 study input unavailable or invalid.",
              file=sys.stderr)
        return 2
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

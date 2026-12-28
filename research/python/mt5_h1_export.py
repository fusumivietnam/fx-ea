"""Private read-only MT5 H1 collector. Never submits or changes any orders.

Only imports the official MetaTrader5 Python bridge when executed locally.
Output CSV must stay outside the public repository.
"""
import argparse
import csv
from datetime import datetime, timezone
from io import StringIO
from pathlib import Path
import sys

from h1_csv_research import _utc_epoch, load_h1_csv, ResearchInputError, MAX_ROWS


def rates_to_csv(rates, *, asof_utc: str) -> bytes:
    """Strictly serialize a completed-rate sequence without broker or account IDs."""
    cutoff = _utc_epoch(asof_utc)
    if rates is None or len(rates) == 0 or len(rates) > MAX_ROWS:
        raise ResearchInputError("missing/oversized terminal history")
    out = StringIO(newline="")
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(("time_utc","open","high","low","close"))
    for r in rates:
        try:
            epoch = int(r["time"])
            if epoch + 3600 > cutoff:
                raise ResearchInputError("forming bar encountered")
            stamp = datetime.fromtimestamp(epoch, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            writer.writerow((stamp,*(str(r[k]) for k in ("open","high","low","close"))))
        except (TypeError, KeyError, IndexError, OverflowError, ValueError) as exc:
            raise ResearchInputError("malformed MT5 rate") from exc
    payload = out.getvalue().encode("utf-8")
    load_h1_csv(payload,asof_utc=asof_utc)
    return payload


def main(argv=None):
    parser=argparse.ArgumentParser(description="Private MT5 H1 historical export (read only)")
    parser.add_argument("--symbol",required=True)
    parser.add_argument("--from-utc",required=True)
    parser.add_argument("--to-utc",required=True)
    parser.add_argument("--asof-utc",required=True)
    parser.add_argument("--output",required=True,type=Path)
    args=parser.parse_args(argv)
    try:
        start=_utc_epoch(args.from_utc)
        end=_utc_epoch(args.to_utc)
        cutoff=_utc_epoch(args.asof_utc)
        if not start < end or end + 3600 > cutoff:
            raise ResearchInputError("invalid export window/closure")
        if not args.symbol or len(args.symbol) > 64 or not all(
                c.isascii() and (c.isalnum() or c in "._-") for c in args.symbol):
            raise ResearchInputError("invalid symbol")
        # No output into public project; do not overwrite an existing snapshot.
        repo_root=Path(__file__).resolve().parents[2]
        destination=args.output.expanduser().resolve()
        if destination == repo_root or repo_root in destination.parents:
            raise ResearchInputError("output must be outside public repository")
        import MetaTrader5 as mt5
        if not mt5.initialize():
            raise ResearchInputError("MT5 terminal unavailable")
        try:
            data=mt5.copy_rates_range(
                args.symbol,mt5.TIMEFRAME_H1,
                datetime.fromtimestamp(start,timezone.utc),
                datetime.fromtimestamp(end,timezone.utc))
        finally:
            mt5.shutdown()
        payload=rates_to_csv(data,asof_utc=args.asof_utc)
        with destination.open("xb") as file:
            file.write(payload)
    except (ResearchInputError, ImportError, OSError, ValueError, OverflowError):
        print("REJECTED: private MT5 H1 export unavailable or invalid.", file=sys.stderr)
        return 2
    print("PRIVATE_H1_CSV_EXPORTED (PROVENANCE AND COMPLETENESS UNVERIFIED).")
    return 0


if __name__=="__main__":
    raise SystemExit(main())

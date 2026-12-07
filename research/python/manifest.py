"""Minimal experiment manifest validation; no private data included."""
import re
from datetime import date

def validate(record):
    required = ("experiment_id", "hypothesis_id", "commit", "data_sha256",
                "preset_sha256", "development_end", "validation_end", "oos_end")
    if any(not isinstance(record.get(k), str) or not record[k].strip() for k in required):
        raise ValueError("missing or invalid required field")
    for key in ("data_sha256", "preset_sha256"):
        if not re.fullmatch(r"[0-9a-f]{64}", record[key]):
            raise ValueError("invalid fingerprint")
    dates = [date.fromisoformat(record[k]) for k in required[-3:]]
    if not dates[0] < dates[1] < dates[2]:
        raise ValueError("chronological split required")
    return True

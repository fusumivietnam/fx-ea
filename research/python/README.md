# Offline research environment
Initial dependency-free Python 3.11+ manifest validator; no broker connection or trading. From this directory run python -m unittest discover -s tests -v. Use synthetic fixtures only in public repo. Private data and presets stay outside Git. Record exact interpreter, commit and data fingerprint for experiments.

Central risk reference: central_risk.py evaluates externally supplied Decimal limits, validated equity baselines, inventory and reservations. Synthetic fixtures only. Returned budget decision never authorizes orders; caller must persist lock and provide validated snapshot. Run all tests with python -m unittest discover -s tests -v.

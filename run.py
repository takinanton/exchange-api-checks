#!/usr/bin/env python3
"""Run the checks against the live public APIs. No keys and no dependencies.

    python3 run.py                 run everything
    python3 run.py dydx aster      run the checks whose name contains a word
"""
import importlib
import sys

CHECKS = [
    "dydx_fills_filter",
    "hyperliquid_candle_intervals",
    "hyperliquid_fills_dex",
    "aster_request_weight",
    "extended_settings_keys",
    "edgex_multi_kline_price_type",
]


def main(argv):
    wanted = [name for name in CHECKS if not argv or any(word in name for word in argv)]
    findings = 0
    for name in wanted:
        print(name)
        try:
            verdict, note = importlib.import_module(f"checks.{name}").run()
        except Exception as err:  # a dead endpoint must not hide the other checks
            verdict, note = "ERROR", f"{type(err).__name__}: {err}"
        findings += verdict == "FINDING"
        print(f"  => {verdict}: {note}\n")
    print(f"{findings} finding(s) in {len(wanted)} check(s)")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

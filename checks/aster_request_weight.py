"""Aster futures: request weight of premiumIndex and fundingInfo without a symbol.

The docs listed weight 1. The server reports what it charged in the
X-MBX-USED-WEIGHT-1M response header, so the real cost can be measured.
"""
import time

from ._http import get

BASE = "https://fapi.asterdex.com"
ENDPOINTS = ["/fapi/v3/premiumIndex", "/fapi/v3/fundingInfo"]
HEADER = "x-mbx-used-weight-1m"


def _used(headers):
    for key, value in headers.items():
        if key.lower() == HEADER:
            return int(value)
    return None


def _cost(path):
    _, first, _ = get(BASE + path)
    time.sleep(0.3)
    _, second, _ = get(BASE + path)
    a, b = _used(first), _used(second)
    if a is None or b is None or b < a:
        return None
    return b - a


def run():
    findings = []
    for path in ENDPOINTS:
        all_symbols = _cost(path)
        one_symbol = _cost(path + "?symbol=ETHUSDT")
        print(f"  {path}: {all_symbols} without symbol, {one_symbol} with symbol=ETHUSDT")
        if all_symbols is None:
            return "SKIP", "weight header missing or the minute window rolled over, run again"
        if all_symbols > 1:
            findings.append(f"{path} costs {all_symbols} without a symbol")
    if findings:
        return "FINDING", "; ".join(findings)
    return "OK", "both endpoints cost 1"

"""Hyperliquid: which candle intervals does candleSnapshot really serve.

Several SDKs ship a hand written interval list. This asks the API directly.
"""
import time

from ._http import post

URL = "https://api.hyperliquid.xyz/info"
CANDIDATES = ["1m", "3m", "5m", "15m", "30m", "1h", "2h", "4h", "6h", "8h", "12h", "1d", "3d", "1w", "1M"]


def run():
    now = int(time.time() * 1000)
    served, rejected = [], []
    for interval in CANDIDATES:
        req = {"coin": "BTC", "interval": interval, "startTime": now - 40 * 86_400_000, "endTime": now}
        status, _, body = post(URL, {"type": "candleSnapshot", "req": req})
        ok = status == 200 and isinstance(body, list) and len(body) > 0
        (served if ok else rejected).append(f"{interval}" if ok else f"{interval} (HTTP {status})")
        time.sleep(0.2)
    print(f"  served:   {' '.join(served)}")
    print(f"  rejected: {' '.join(rejected) or 'none'}")
    if rejected:
        return "FINDING", f"not served: {', '.join(rejected)}"
    return "OK", "every candidate interval is served"

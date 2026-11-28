"""dYdX v4 indexer: /v4/fills filters by `market`, not by `ticker`.

A client that sends `ticker=ETH-USD` gets a 200 with fills from every market.
"""
from collections import Counter

from ._http import get

BASE = "https://indexer.v4testnet.dydx.exchange/v4/fills"
# public example address from the dydxprotocol/v4-clients repo
ADDRESS = "dydx14zzueazeh0hj67cghhf9jypslcf9sh2n5k6art"
WANTED = "ETH-USD"


def _markets(query):
    url = f"{BASE}?address={ADDRESS}&subaccountNumber=0&limit=100&{query}"
    status, _, body = get(url)
    fills = body.get("fills", []) if isinstance(body, dict) else []
    return status, Counter(f["market"] for f in fills)


def run():
    status_t, by_ticker = _markets(f"ticker={WANTED}&tickerType=PERPETUAL")
    status_m, by_market = _markets(f"market={WANTED}&marketType=PERPETUAL")
    print(f"  ticker={WANTED}: HTTP {status_t} {dict(by_ticker)}")
    print(f"  market={WANTED}: HTTP {status_m} {dict(by_market)}")
    ticker_ignored = any(m != WANTED for m in by_ticker)
    market_works = bool(by_market) and all(m == WANTED for m in by_market)
    if ticker_ignored and market_works:
        return "FINDING", "`ticker` is ignored without an error, `market` is the real filter"
    if not by_ticker and not by_market:
        return "SKIP", "the example account has no fills right now"
    return "OK", "`ticker` filters as expected"

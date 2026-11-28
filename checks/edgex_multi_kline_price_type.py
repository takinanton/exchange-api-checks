"""edgeX: does getMultiContractKline return candles when priceType is left out.

getKline clients always send priceType. The multi contract call is easy to write
without it, and the gateway then answers SUCCESS with an empty klineList.
"""
from urllib.parse import urlencode

from ._http import get

BASE = "https://edgex-prod-v2.edgex.exchange/api/v2/public"


def _candles(ids, price_type=None):
    query = {"contractIdList": ",".join(ids), "klineType": "HOUR_1", "size": "3"}
    if price_type:
        query["priceType"] = price_type
    status, _, body = get(f"{BASE}/quote/getMultiContractKline?{urlencode(query)}")
    if status != 200 or not isinstance(body, dict):
        return status, None, 0
    rows = body.get("data") or []
    return status, body.get("code"), sum(len(row.get("klineList") or []) for row in rows)


def run():
    status, _, meta = get(f"{BASE}/meta/getMetaData")
    if status != 200 or not isinstance(meta, dict):
        return "SKIP", f"metadata answered HTTP {status}"
    ids = [c["contractId"] for c in meta["data"]["contractList"][:2]]
    bare = _candles(ids)
    last = _candles(ids, "LAST_PRICE")
    print(f"  contracts {' '.join(ids)}")
    print(f"  no priceType:         HTTP {bare[0]} {bare[1]} with {bare[2]} candles")
    print(f"  priceType=LAST_PRICE: HTTP {last[0]} {last[1]} with {last[2]} candles")
    if last[2] == 0:
        return "SKIP", "no candles even with priceType so nothing to compare"
    if bare[2] == 0:
        return "FINDING", f"{bare[1]} with 0 candles unless priceType is sent"
    return "OK", "candles come back without priceType"

"""Hyperliquid: does userFills scope by `dex` the way clearinghouseState does.

Several info requests take a `dex` field for builder deployed perp dexes, so
it is tempting to pass it to userFills as well. This asks with no dex, with a
real dex and with a dex that does not exist, and uses clearinghouseState as
the control that does validate the field.
"""
from ._http import post

URL = "https://api.hyperliquid.xyz/info"
BOGUS = "nosuchdex123"


def _real_dex():
    _, _, dexes = post(URL, {"type": "perpDexs"})
    names = [d["name"] for d in dexes if isinstance(d, dict) and d.get("name")]
    return names[0] if names else None


def _active_user(dex):
    """Any address that just traded on that dex, taken from the public tape."""
    _, _, meta = post(URL, {"type": "meta", "dex": dex})
    for asset in meta.get("universe", [])[:5]:
        _, _, trades = post(URL, {"type": "recentTrades", "coin": asset["name"]})
        if isinstance(trades, list) and trades:
            return trades[0]["users"][0]
    return None


def run():
    dex = _real_dex()
    user = _active_user(dex) if dex else None
    if not user:
        return "SKIP", "no builder dex with recent trades to test on"

    seen = {}
    for label, extra in (("no dex", {}), (dex, {"dex": dex}), (BOGUS, {"dex": BOGUS})):
        status, _, body = post(URL, {"type": "userFills", "user": user, **extra})
        fills = body if isinstance(body, list) else []
        seen[label] = (status, len(fills))
        print(f"  userFills {label:<13} HTTP {status}, {len(fills)} fills")

    control, _, _ = post(URL, {"type": "clearinghouseState", "user": user, "dex": BOGUS})
    print(f"  clearinghouseState {BOGUS} HTTP {control}")

    bogus_status, bogus_fills = seen[BOGUS]
    if bogus_status == 200 and bogus_fills and control != 200:
        return "FINDING", "userFills ignores `dex`, a made up dex still returns fills while clearinghouseState rejects it"
    if bogus_status != 200:
        return "OK", "userFills validates `dex`"
    return "OK", "userFills returns nothing for a made up dex"

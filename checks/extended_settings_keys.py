"""Extended (x10): field names returned by /info/settings.

The Python SDK model expected `starkExContractAddress`.
"""
from ._http import get

URL = "https://api.starknet.extended.exchange/api/v1/info/settings"
EXPECTED = "starkExContractAddress"


def run():
    status, _, body = get(URL)
    data = body.get("data", {}) if isinstance(body, dict) else {}
    keys = sorted(data.keys()) if isinstance(data, dict) else []
    print(f"  HTTP {status} keys: {keys}")
    if not keys:
        return "SKIP", "no data object in the response"
    if EXPECTED not in keys:
        return "FINDING", f"`{EXPECTED}` is gone, the API returns {keys}"
    return "OK", f"`{EXPECTED}` is present"

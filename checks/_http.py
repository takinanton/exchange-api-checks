"""Tiny stdlib HTTP helpers so the checks need no dependencies."""
import json
import urllib.error
import urllib.request

UA = {"User-Agent": "exchange-api-checks", "Accept": "application/json"}


def get(url, timeout=30):
    """GET url. Returns (status, headers, parsed json or raw text)."""
    req = urllib.request.Request(url, headers=UA)
    return _send(req, timeout)


def post(url, payload, timeout=30):
    """POST json payload. Returns (status, headers, parsed json or raw text)."""
    data = json.dumps(payload).encode()
    req = urllib.request.Request(url, data=data, headers={**UA, "Content-Type": "application/json"})
    return _send(req, timeout)


def _send(req, timeout):
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read().decode()
            status, headers = resp.status, dict(resp.headers)
    except urllib.error.HTTPError as err:
        body = err.read().decode()
        status, headers = err.code, dict(err.headers)
    try:
        return status, headers, json.loads(body)
    except ValueError:
        return status, headers, body

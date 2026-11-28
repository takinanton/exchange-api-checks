# exchange-api-checks

Small scripts that ask a live exchange API what it really does and compare that with what SDKs and docs assume. No keys and no dependencies. Python 3.9 or newer.

```
python3 run.py
python3 run.py dydx aster
```

The exit code is 1 when at least one check finds a mismatch.

## Why

A 200 response only means the server answered. It does not mean it answered the question you asked. Every bug below came back as a success with wrong or missing data, so nothing crashed and nobody noticed.

## Checks

| check | question | what the API says |
| --- | --- | --- |
| `dydx_fills_filter` | does `/v4/fills` filter by `ticker` | No. `market` is the filter and `ticker` is ignored without an error. Fix in [v4-clients#494](https://github.com/dydxprotocol/v4-clients/pull/494) and [#495](https://github.com/dydxprotocol/v4-clients/issues/495) |
| `hyperliquid_candle_intervals` | which candle intervals are served | `6h` is rejected with 422 while `8h` and `3d` work. Fix in [hummingbot#8599](https://github.com/hummingbot/hummingbot/pull/8599) |
| `hyperliquid_fills_dex` | does `userFills` scope by `dex` | No. The field is ignored, a made up dex still returns fills while `clearinghouseState` rejects it. Fills from every dex come back in one list |
| `aster_request_weight` | what do `premiumIndex` and `fundingInfo` cost without a symbol | 10 and not 1. Fix in [api-docs#193](https://github.com/asterdex/api-docs/pull/193) |
| `extended_settings_keys` | field names of `/info/settings` | `starknetContractAddress` only. Reported in [python_sdk#131](https://github.com/x10xchange/python_sdk/issues/131) |
| `edgex_multi_kline_price_type` | does `getMultiContractKline` return candles without `priceType` | No. It answers `SUCCESS` with an empty `klineList` until `priceType=LAST_PRICE` is sent |

A check that reports `FINDING` today should flip to `OK` once the API or the client changes. That is the point of keeping them runnable.

## Adding a check

A check is a module in `checks/` with a `run()` function. It prints what it saw and returns a verdict (`OK`, `FINDING` or `SKIP`) with a one line note. Add its name to `CHECKS` in `run.py`. Public endpoints only and no account data.

## License

MIT

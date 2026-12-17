# Data

Raw market data is not committed to this repository. Store downloaded files locally under `data/raw/` and derived datasets under `data/processed/`.

## Initial dataset

- Venue: Binance Spot
- Symbol: BTCUSDT
- Interval: 4 hours
- Planned start: 2019-01-01 UTC
- End: latest fully closed candle available at collection time
- Source: [Binance public data archive](https://data.binance.vision/data/spot/monthly/klines/BTCUSDT/4h/)

Official references:
- [Binance public data repository](https://github.com/binance/binance-public-data)
- [Binance Spot API documentation](https://developers.binance.com/docs/binance-spot-api-docs/rest-api/market-data-endpoints)

## Ingestion requirements

1. Preserve downloaded source files unchanged in `raw/`.
2. Verify archive checksums where supplied.
3. Normalize all timestamps to UTC.
4. Handle the archive timestamp-unit change: timestamps are milliseconds in older data and microseconds from 2025-01-01 onward.
5. Check duplicate candle open times, missing 4-hour intervals and invalid OHLC relationships.
6. Document gaps and anomalies. Do not silently fabricate missing candles.
7. Record retrieval date, source path and processing version.

Do not use the still-forming candle as a completed observation. Keep raw source data separate from cleaned and feature-engineered data.

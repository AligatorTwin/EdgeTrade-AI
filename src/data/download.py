"""Download raw Binance Spot BTCUSDT 4-hour candles.

Completed months are downloaded from the Binance public data archive.
The current month is collected from the Spot REST API because its monthly
archive may not have been published yet.
"""

from __future__ import annotations

import argparse
import calendar
import csv
import io
import logging
import time
import zipfile
from datetime import datetime, timezone
from pathlib import Path

import requests

SYMBOL = "BTCUSDT"
INTERVAL = "4h"
ARCHIVE_URL = (
    "https://data.binance.vision/data/spot/monthly/klines/"
    f"{SYMBOL}/{INTERVAL}/"
)
KLINES_URL = "https://api.binance.com/api/v3/klines"
RAW_DIR = Path("data/raw")
COLUMNS = [
    "open_time", "open", "high", "low", "close", "volume",
    "close_time", "quote_asset_volume", "number_of_trades",
    "taker_buy_base_asset_volume", "taker_buy_quote_asset_volume",
    "ignore",
]

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)
logger = logging.getLogger(__name__)


def month_range(start: datetime, end: datetime):
    """Yield the first day of each month from start through end."""
    year, month = start.year, start.month
    while (year, month) <= (end.year, end.month):
        yield year, month
        if month == 12:
            year, month = year + 1, 1
        else:
            month += 1


def download_archive_month(
    session: requests.Session, year: int, month: int, output_dir: Path
) -> Path:
    """Download one completed monthly ZIP without changing its contents."""
    filename = f"{SYMBOL}-{INTERVAL}-{year}-{month:02d}.zip"
    url = ARCHIVE_URL + filename
    output_path = output_dir / filename

    if output_path.exists() and output_path.stat().st_size > 0:
        logger.info("Already downloaded: %s", filename)
        return output_path

    response = session.get(url, timeout=60)
    response.raise_for_status()

    # Check that the response is a readable ZIP before saving it.
    with zipfile.ZipFile(io.BytesIO(response.content)) as archive:
        if not archive.namelist():
            raise ValueError(f"The archive is empty: {url}")
        bad_member = archive.testzip()
        if bad_member is not None:
            raise ValueError(f"Corrupt ZIP member {bad_member} in {url}")

    output_path.write_bytes(response.content)
    logger.info("Downloaded %s (%.2f MB)", filename, len(response.content) / 1_000_000)
    return output_path


def download_current_month(
    session: requests.Session, now: datetime, output_dir: Path
) -> Path:
    """Fetch current-month candles from REST and save them as a raw CSV."""
    filename = f"{SYMBOL}-{INTERVAL}-{now:%Y-%m}-rest.csv"
    output_path = output_dir / filename

    month_start = datetime(now.year, now.month, 1, tzinfo=timezone.utc)
    start_ms = int(month_start.timestamp() * 1000)
    end_ms = int(now.timestamp() * 1000)

    rows = []
    cursor = start_ms

    while cursor < end_ms:
        response = session.get(
            KLINES_URL,
            params={
                "symbol": SYMBOL,
                "interval": INTERVAL,
                "startTime": cursor,
                "endTime": end_ms,
                "limit": 1000,
            },
            timeout=30,
        )
        response.raise_for_status()
        batch = response.json()

        if not batch:
            break

        rows.extend(batch)
        last_open_time = int(batch[-1][0])
        next_cursor = last_open_time + 1

        if next_cursor <= cursor:
            raise RuntimeError("The Binance API pagination cursor did not advance.")

        cursor = next_cursor
        if len(batch) < 1000:
            break
        time.sleep(0.2)

    # Keep only candles that have fully closed by the collection time.
    rows = [
        row for row in rows
        if len(row) >= 7 and int(row[6]) < end_ms
    ]

    with output_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerows(rows)

    logger.info("Saved %d current-month candles to %s", len(rows), output_path)
    return output_path


def main():
    parser = argparse.ArgumentParser(
        description="Download raw Binance Spot BTCUSDT 4-hour candle data."
    )
    parser.add_argument(
        "--start-month",
        default="2019-01",
        help="First archive month in YYYY-MM format. Default: 2019-01.",
    )
    parser.add_argument(
        "--output-dir",
        default=str(RAW_DIR),
        help="Folder for raw downloads. Default: data/raw.",
    )
    args = parser.parse_args()

    try:
        start = datetime.strptime(args.start_month, "%Y-%m").replace(
            day=1, tzinfo=timezone.utc
        )
    except ValueError as exc:
        raise SystemExit("--start-month must use YYYY-MM format.") from exc

    now = datetime.now(timezone.utc)
    current_month = datetime(now.year, now.month, 1, tzinfo=timezone.utc)
    if start >= current_month:
        raise SystemExit("The start month must be earlier than the current month.")

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    with requests.Session() as session:
        session.headers.update({"User-Agent": "EdgeTrade-AI/0.1"})
        # The archive is used only for fully completed months.
        previous_month = (
            current_month.replace(day=1)
            if current_month.month > 1
            else datetime(current_month.year - 1, 12, 1, tzinfo=timezone.utc)
        )
        if previous_month.month == 1:
            archive_end = datetime(previous_month.year - 1, 12, 1, tzinfo=timezone.utc)
        else:
            archive_end = datetime(
                previous_month.year, previous_month.month - 1, 1, tzinfo=timezone.utc
            )

        for year, month in month_range(start, archive_end):
            download_archive_month(session, year, month, output_dir)

        download_current_month(session, now, output_dir)

    logger.info("Download stage finished. Raw files are in %s", output_dir)


if __name__ == "__main__":
    main()

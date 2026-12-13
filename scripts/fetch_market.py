#!/usr/bin/env python3
"""Fetch TWSE daily closing data and write data/market.json.

Sources (TWSE OpenAPI, no CORS header, so this runs server-side / in CI):
  - STOCK_DAY_ALL: daily OHLCV for all listed stocks
  - BWIBBU_ALL:    P/E ratio, dividend yield, P/B ratio

Standard library only. Run from anywhere; output path is resolved
relative to this script's repository root.
"""
import json
import sys
import urllib.request
from datetime import datetime, timezone, timedelta
from pathlib import Path

STOCK_DAY_ALL_URL = "https://openapi.twse.com.tw/v1/exchangeReport/STOCK_DAY_ALL"
BWIBBU_ALL_URL = "https://openapi.twse.com.tw/v1/exchangeReport/BWIBBU_ALL"
OUTPUT_PATH = Path(__file__).resolve().parent.parent / "data" / "market.json"
TAIPEI = timezone(timedelta(hours=8))


def fetch_json(url):
    req = urllib.request.Request(
        url, headers={"User-Agent": "taiwan-stock-terminal/1.0 (GitHub Actions)"}
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read().decode("utf-8"))


def num(value):
    """Parse a TWSE numeric string; return None for missing/'--'/empty."""
    if value is None:
        return None
    s = str(value).strip().replace(",", "")
    if s in ("", "--", "-", "N/A"):
        return None
    try:
        f = float(s)
    except ValueError:
        return None
    return int(f) if f.is_integer() and "." not in s else f


def roc_to_iso(roc):
    """Convert ROC date '1151211' -> '2026-12-11'. Return None if invalid."""
    s = str(roc or "").strip()
    if len(s) != 7 or not s.isdigit():
        return None
    year, month, day = int(s[:3]) + 1911, int(s[3:5]), int(s[5:7])
    try:
        return datetime(year, month, day).date().isoformat()
    except ValueError:
        return None


def main():
    stock_rows = fetch_json(STOCK_DAY_ALL_URL)
    valuation_rows = fetch_json(BWIBBU_ALL_URL)
    if not isinstance(stock_rows, list) or not stock_rows:
        print("STOCK_DAY_ALL returned no rows; aborting.", file=sys.stderr)
        return 1

    valuations = {}
    if isinstance(valuation_rows, list):
        for row in valuation_rows:
            code = str(row.get("Code", "")).strip()
            if code:
                valuations[code] = row

    date = None
    stocks = []
    for row in stock_rows:
        code = str(row.get("Code", "")).strip()
        if not code:
            continue
        if date is None:
            date = roc_to_iso(row.get("Date"))
        close = num(row.get("ClosingPrice"))
        change = num(row.get("Change"))
        change_pct = None
        if close is not None and change is not None:
            prev_close = close - change
            if prev_close > 0:
                change_pct = round(change / prev_close * 100, 2)
        val = valuations.get(code, {})
        stocks.append(
            {
                "code": code,
                "name": str(row.get("Name", "")).strip(),
                "open": num(row.get("OpeningPrice")),
                "high": num(row.get("HighestPrice")),
                "low": num(row.get("LowestPrice")),
                "close": close,
                "change": change,
                "change_pct": change_pct,
                "volume": num(row.get("TradeVolume")),
                "value": num(row.get("TradeValue")),
                "transactions": num(row.get("Transaction")),
                "pe": num(val.get("PEratio")),
                "dividend_yield": num(val.get("DividendYield")),
                "pb": num(val.get("PBratio")),
            }
        )

    if not stocks:
        print("No stocks parsed; aborting.", file=sys.stderr)
        return 1

    payload = {
        "date": date,
        "fetched_at": datetime.now(TAIPEI).isoformat(timespec="seconds"),
        "source": "臺灣證券交易所 OpenAPI (STOCK_DAY_ALL + BWIBBU_ALL)",
        "stocks": stocks,
    }
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(
        json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + "\n",
        encoding="utf-8",
    )
    print(f"Wrote {OUTPUT_PATH}: date={date}, stocks={len(stocks)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

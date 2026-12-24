"""
Export 10-year real MT5 OHLC history (2016-12-24 -> 2026-12-24) for the
offline Candlestick Replay Chart app. Read-only MT5 fetch; never places orders.
"""
from __future__ import annotations

import datetime as dt
import json
from pathlib import Path

import MetaTrader5 as mt5

OUT_DIR = Path(__file__).resolve().parent / "data"
START_DT = dt.datetime(2016, 12, 24, 0, 0, tzinfo=dt.timezone.utc)
END_DT = dt.datetime(2026, 12, 24, 23, 59, tzinfo=dt.timezone.utc)

SYMBOLS = ["EURUSD", "GBPUSD", "USDJPY", "XAUUSD", "EURJPY"]
TIMEFRAMES = {
    "W1": mt5.TIMEFRAME_W1,
    "D1": mt5.TIMEFRAME_D1,
    "H4": mt5.TIMEFRAME_H4,
    "H1": mt5.TIMEFRAME_H1,
    "M15": mt5.TIMEFRAME_M15,
    "M5": mt5.TIMEFRAME_M5,
    "M1": mt5.TIMEFRAME_M1,
}
INTRADAY_MAX_BARS = {
    "M15": 100000,
    "M5": 100000,
    "M1": 100000,
}


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    if not mt5.initialize():
        raise RuntimeError(f"MT5 initialize failed: {mt5.last_error()}")

    manifest = {"symbols": [], "timeframes": list(TIMEFRAMES.keys()), "start": "2016-12-24", "end": "2026-12-24", "files": {}}
    try:
        for sym in SYMBOLS:
            if not mt5.symbol_select(sym, True):
                print(f"SKIP {sym}: not selectable")
                continue
            manifest["symbols"].append(sym)
            manifest["files"][sym] = {}
            for tf_name, tf_val in TIMEFRAMES.items():
                fname = f"{sym}_{tf_name}.json"
                fpath = OUT_DIR / fname
                if fpath.exists() and tf_name not in INTRADAY_MAX_BARS:
                    existing = json.loads(fpath.read_text(encoding="utf-8"))
                    manifest["files"][sym][tf_name] = {"file": fname, "bars": len(existing)}
                    print(f"  {sym:6s} {tf_name:3s}: cached ({len(existing)} bars)")
                    continue
                if tf_name in INTRADAY_MAX_BARS:
                    rates = mt5.copy_rates_from_pos(sym, tf_val, 0, INTRADAY_MAX_BARS[tf_name])
                else:
                    rates = mt5.copy_rates_range(sym, tf_val, START_DT, END_DT)
                if rates is None or len(rates) == 0:
                    print(f"  {sym} {tf_name}: 0 bars")
                    continue
                # Compact array format: [unix_sec, open, high, low, close, vol]
                rows = [
                    [int(r["time"]), round(float(r["open"]), 5), round(float(r["high"]), 5),
                     round(float(r["low"]), 5), round(float(r["close"]), 5), int(r["tick_volume"])]
                    for r in rates
                ]
                fpath.write_text(json.dumps(rows), encoding="utf-8")
                first_dt = dt.datetime.fromtimestamp(rows[0][0], tz=dt.timezone.utc).strftime("%Y-%m-%d")
                manifest["files"][sym][tf_name] = {"file": fname, "bars": len(rows), "first_date": first_dt}
                print(f"  {sym:6s} {tf_name:3s}: {len(rows):6d} bars (from {first_dt}) -> {fname}")
    finally:
        mt5.shutdown()

    (OUT_DIR / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"\nExport complete -> {OUT_DIR}")


if __name__ == "__main__":
    main()

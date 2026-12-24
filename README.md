# SENTINEL-FX 10-Year Candlestick Replay

Offline/static HTML5 Canvas candlestick replay chart with real MT5 OHLC history (`2016-12-24` → `2026-12-24`) across **5 symbols** (`EURUSD`, `GBPUSD`, `USDJPY`, `XAUUSD`, `EURJPY`) and **7 timeframes** (`W1`, `D1`, `H4`, `H1`, `M15`, `M5`, `M1`).

## Features
- Defaults to exact 10-years-ago date (`2016-12-24`)
- Play / Pause, Step `+1` / `-1` candle, Reset, Start Date picker, Speed slider (`1–30` candles/sec)
- Mouse-wheel zoom, `−` / `+` buttons, and OHLC crosshair readout
- Zero external CDN dependencies — ready for static hosting (Vercel, GitHub Pages, Netlify)

## Vercel Deployment
- **Framework Preset:** Other (Static)
- **Root Directory:** `./`
- **Build Command:** *(leave empty)*
- **Output Directory:** `./`

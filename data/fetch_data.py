"""
Fetch and clean historical XAU/USD (proxy: COMEX Gold Futures GC=F) OHLCV data
from Yahoo Finance public chart API.
Saves:
  - data/xauusd_1h.csv (2-year hourly bars)
  - data/xauusd_1d.csv (10-year daily bars)
  - data/data_metadata.json (dataset statistics + empirical problem evidence)
"""
from __future__ import annotations

import json
import math
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import requests


DATA_DIR = Path(__file__).resolve().parent
HEADERS = {"User-Agent": "Mozilla/5.0"}


def fetch_yahoo_chart(symbol: str, interval: str, range_str: str) -> tuple[pd.DataFrame, dict]:
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}"
    resp = requests.get(
        url,
        params={"range": range_str, "interval": interval},
        headers=HEADERS,
        timeout=30,
    )
    resp.raise_for_status()
    payload = resp.json()["chart"]["result"][0]
    ts = payload["timestamp"]
    quote = payload["indicators"]["quote"][0]

    df = pd.DataFrame(
        {
            "timestamp": pd.to_datetime(ts, unit="s", utc=True),
            "open": quote["open"],
            "high": quote["high"],
            "low": quote["low"],
            "close": quote["close"],
            "volume": quote.get("volume", [0] * len(ts)),
        }
    )

    raw_rows = len(df)
    # Remove rows with missing OHLC or zero/negative prices
    df = df.dropna(subset=["open", "high", "low", "close"]).copy()
    df["volume"] = df["volume"].fillna(0.0)
    for col in ["open", "high", "low", "close", "volume"]:
        df[col] = df[col].astype(float)

    valid_positive = (df["open"] > 0) & (df["high"] > 0) & (df["low"] > 0) & (df["close"] > 0)
    df = df[valid_positive].copy()

    # Enforce strict OHLC structural consistency
    valid_ohlc = (df["low"] <= df[["open", "close"]].min(axis=1)) & (
        df["high"] >= df[["open", "close"]].max(axis=1)
    )
    invalid_ohlc_count = int((~valid_ohlc).sum())
    df = df[valid_ohlc].copy()

    # Sort monotonically and deduplicate timestamps
    df = df.sort_values("timestamp").drop_duplicates(subset=["timestamp"], keep="last").reset_index(drop=True)

    stats = compute_dataset_statistics(df, raw_rows, invalid_ohlc_count, symbol, interval, range_str)
    return df, stats


def compute_dataset_statistics(
    df: pd.DataFrame,
    raw_rows: int,
    invalid_ohlc_count: int,
    symbol: str,
    interval: str,
    range_str: str,
) -> dict:
    close = df["close"].to_numpy()
    open_p = df["open"].to_numpy()
    high = df["high"].to_numpy()
    low = df["low"].to_numpy()

    log_ret = np.diff(np.log(close))
    next_dir = (log_ret > 0).astype(int)
    bull_pct = float(next_dir.mean() * 100.0)
    bear_pct = float(100.0 - bull_pct)

    # Naive price-level persistence R^2 vs directional accuracy (demonstrates R^2 illusion in Modul 02)
    c_prev = close[:-1]
    c_next = close[1:]
    ss_res = float(np.sum((c_next - c_prev) ** 2))
    ss_tot = float(np.sum((c_next - np.mean(c_next)) ** 2))
    persistence_price_r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else 0.0
    persistence_price_rmse = float(np.sqrt(np.mean((c_next - c_prev) ** 2)))

    # Persistence directional accuracy: predict sign(r_{t+1}) == sign(r_t)
    prev_dir = (log_ret[:-1] > 0).astype(int)
    curr_dir = (log_ret[1:] > 0).astype(int)
    persistence_dir_acc = float(np.mean(prev_dir == curr_dir) * 100.0)

    # Return lag-1 autocorrelation
    r0 = log_ret[:-1]
    r1 = log_ret[1:]
    lag1_autocorr = float(np.corrcoef(r0, r1)[0, 1])

    # Volatility clustering (ATR / close)
    tr = np.maximum(
        high[1:] - low[1:],
        np.maximum(np.abs(high[1:] - close[:-1]), np.abs(low[1:] - close[:-1])),
    )
    atr14 = pd.Series(tr).rolling(14).mean().dropna().to_numpy()
    atr_ratio = atr14 / close[14:]

    # Bar range and wick structure stats
    bar_range = high - low
    body = np.abs(close - open_p)
    wick_share = np.divide(
        bar_range - body,
        bar_range,
        out=np.zeros_like(bar_range, dtype=np.float64),
        where=bar_range > 0,
    )

    return {
        "symbol": symbol,
        "proxy_note": "COMEX Gold Futures (GC=F, USD/troy oz) as open verifiable proxy for spot XAU/USD",
        "interval": interval,
        "range": range_str,
        "raw_rows": int(raw_rows),
        "clean_rows": int(len(df)),
        "dropped_rows": int(raw_rows - len(df)),
        "invalid_ohlc_dropped": invalid_ohlc_count,
        "start_utc": df["timestamp"].iloc[0].isoformat(),
        "end_utc": df["timestamp"].iloc[-1].isoformat(),
        "price_min": float(np.min(low)),
        "price_max": float(np.max(high)),
        "price_mean": float(np.mean(close)),
        "price_std": float(np.std(close, ddof=1)),
        "bullish_bar_pct": round(bull_pct, 2),
        "bearish_bar_pct": round(bear_pct, 2),
        "log_ret_mean_bps": round(float(np.mean(log_ret) * 1e4), 4),
        "log_ret_std_bps": round(float(np.std(log_ret, ddof=1) * 1e4), 2),
        "lag1_return_autocorr": round(lag1_autocorr, 5),
        "persistence_price_r2": round(persistence_price_r2, 6),
        "persistence_price_rmse": round(persistence_price_rmse, 4),
        "persistence_dir_acc_pct": round(persistence_dir_acc, 2),
        "atr14_ratio_mean_pct": round(float(np.mean(atr_ratio) * 100.0), 4),
        "atr14_ratio_p95_pct": round(float(np.percentile(atr_ratio, 95) * 100.0), 4),
        "atr14_ratio_max_pct": round(float(np.max(atr_ratio) * 100.0), 4),
        "mean_wick_share_pct": round(float(np.mean(wick_share) * 100.0), 2),
        "zero_volume_bars": int((df["volume"] <= 0).sum()),
    }


def main() -> None:
    df_1h, stats_1h = fetch_yahoo_chart("GC=F", "1h", "2y")
    df_1d, stats_1d = fetch_yahoo_chart("GC=F", "1d", "10y")

    p_1h = DATA_DIR / "xauusd_1h.csv"
    p_1d = DATA_DIR / "xauusd_1d.csv"
    df_1h.to_csv(p_1h, index=False)
    df_1d.to_csv(p_1d, index=False)

    meta = {
        "fetched_at_utc": datetime.now(timezone.utc).isoformat(),
        "source": "Yahoo Finance Public Chart API (https://query1.finance.yahoo.com/v8/finance/chart/GC=F)",
        "datasets": {
            "xauusd_1h": stats_1h,
            "xauusd_1d": stats_1d,
        },
    }
    meta_path = DATA_DIR / "data_metadata.json"
    meta_path.write_text(json.dumps(meta, indent=2), encoding="utf-8")

    print("Saved:", p_1h, f"({len(df_1h)} rows)")
    print("Saved:", p_1d, f"({len(df_1d)} rows)")
    print("Saved:", meta_path)
    print(json.dumps(meta, indent=2))


if __name__ == "__main__":
    main()

"""
Strictly causal feature engineering for XAU/USD OHLCV time series.
Every feature at index t depends ONLY on bars <= t.
No future bars are used in indicators, morphology, or target labels (y_dir is computed
separately from close[t+1] / close[t] and never placed in feature matrices).
"""
from __future__ import annotations

import numpy as np
import pandas as pd


BASE_FEATURES = [
    "log_ret",
    "oc_ret",
    "hl_range",
    "ema9_dist",
    "ema21_dist",
    "ema_cross",
    "rsi14",
    "macd_hist",
    "atr14_ratio",
    "bb_pctb",
]

MORPHOLOGY_FEATURES = [
    "body_ratio",
    "upper_wick_ratio",
    "lower_wick_ratio",
    "abs_body_rel_atr",
    "engulfing_score",
    "gap_open",
]

ALL_FEATURES = BASE_FEATURES + MORPHOLOGY_FEATURES


def compute_causal_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Input df must be sorted chronologically with columns:
      timestamp, open, high, low, close, volume
    Returns aligned DataFrame with valid warmup rows dropped and target columns:
      y_dir (int 0/1 for next-bar close[t+1] > close[t]), y_ret (float log return t->t+1).
    """
    d = df.copy().reset_index(drop=True)
    o = d["open"].astype(float)
    h = d["high"].astype(float)
    l = d["low"].astype(float)
    c = d["close"].astype(float)
    eps = 1e-8

    prev_c = c.shift(1)
    prev_o = o.shift(1)

    # 1. Base OHLC & technical features (10)
    d["log_ret"] = np.log(c / (prev_c + eps))
    d["oc_ret"] = np.log(c / (o + eps))
    d["hl_range"] = (h - l) / (prev_c + eps)

    ema9 = c.ewm(span=9, adjust=False).mean()
    ema21 = c.ewm(span=21, adjust=False).mean()
    ema12 = c.ewm(span=12, adjust=False).mean()
    ema26 = c.ewm(span=26, adjust=False).mean()

    d["ema9"] = ema9
    d["ema9_dist"] = (c - ema9) / (ema9 + eps)
    d["ema21_dist"] = (c - ema21) / (ema21 + eps)
    d["ema_cross"] = (ema9 - ema21) / (ema21 + eps)

    # Wilder-style EMA RSI-14 normalized to [-1, 1]
    delta = c.diff()
    gain = delta.clip(lower=0.0)
    loss = (-delta).clip(lower=0.0)
    avg_gain = gain.ewm(alpha=1.0 / 14.0, min_periods=14, adjust=False).mean()
    avg_loss = loss.ewm(alpha=1.0 / 14.0, min_periods=14, adjust=False).mean()
    rs = avg_gain / (avg_loss + eps)
    rsi = 100.0 - (100.0 / (1.0 + rs))
    d["rsi14"] = (rsi - 50.0) / 50.0

    macd_line = ema12 - ema26
    macd_sig = macd_line.ewm(span=9, adjust=False).mean()
    d["macd_hist"] = (macd_line - macd_sig) / (c + eps)

    tr = pd.concat(
        [h - l, (h - prev_c).abs(), (l - prev_c).abs()],
        axis=1,
    ).max(axis=1)
    atr14 = tr.ewm(alpha=1.0 / 14.0, min_periods=14, adjust=False).mean()
    d["atr14_ratio"] = atr14 / (c + eps)

    sma20 = c.rolling(20).mean()
    std20 = c.rolling(20).std(ddof=0)
    bb_upper = sma20 + 2.0 * std20
    bb_lower = sma20 - 2.0 * std20
    d["bb_pctb"] = ((c - bb_lower) / (bb_upper - bb_lower + eps)).clip(-1.0, 2.0)

    # 2. Explicit Japanese Candlestick Morphology features (6)
    hl_span = (h - l) + eps
    d["body_ratio"] = (c - o) / hl_span
    d["upper_wick_ratio"] = (h - np.maximum(o, c)) / hl_span
    d["lower_wick_ratio"] = (np.minimum(o, c) - l) / hl_span
    d["abs_body_rel_atr"] = (c - o).abs() / (atr14 + eps)

    prev_body_abs = (prev_c - prev_o).abs()
    curr_body = c - o
    engulf = (curr_body.abs() / (prev_body_abs + eps)) * np.sign(curr_body)
    d["engulfing_score"] = engulf.clip(-3.0, 3.0)
    d["gap_open"] = np.log(o / (prev_c + eps))

    # Next-bar target: NEVER included in model inputs
    next_close = c.shift(-1)
    d["y_ret"] = np.log(next_close / (c + eps))
    d["y_dir"] = (d["y_ret"] > 0.0).astype(int)

    # Drop indicator warmup (first 26 bars) and final bar lacking t+1 close
    d = d.iloc[26:-1].copy().reset_index(drop=True)
    return d

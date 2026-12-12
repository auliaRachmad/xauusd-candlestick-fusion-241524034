"""
Automated data-leakage and data-integrity audit suite (Modul 09).
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.candle_renderer import render_candlestick_window
from src.dataset import fit_transform_scaler, make_chronological_splits, make_walk_forward_splits
from src.features import ALL_FEATURES, compute_causal_features


def _make_synthetic_ohlc(n: int = 400) -> pd.DataFrame:
    rng = np.random.default_rng(42)
    close = 2500.0 + np.cumsum(rng.normal(0, 4.0, size=n))
    open_p = np.roll(close, 1)
    open_p[0] = close[0]
    high = np.maximum(open_p, close) + rng.uniform(0.5, 5.0, size=n)
    low = np.minimum(open_p, close) - rng.uniform(0.5, 5.0, size=n)
    ts = pd.date_range("2025-01-01", periods=n, freq="1h", tz="UTC")
    return pd.DataFrame(
        {"timestamp": ts, "open": open_p, "high": high, "low": low, "close": close, "volume": 1000.0}
    )


def test_ohlc_integrity_real_datasets():
    for fname in ("xauusd_1h.csv", "xauusd_1d.csv"):
        p = ROOT / "data" / fname
        if not p.exists():
            continue
        df = pd.read_csv(p)
        assert not df[["open", "high", "low", "close"]].isna().any().any()
        assert (df["low"] <= df[["open", "close"]].min(axis=1) + 1e-9).all()
        assert (df["high"] >= df[["open", "close"]].max(axis=1) - 1e-9).all()
        ts = pd.to_datetime(df["timestamp"], utc=True)
        assert ts.is_monotonic_increasing
        assert not ts.duplicated().any()


def test_chronological_embargo_no_overlap():
    lookback = 24
    splits = make_chronological_splits(n_rows=1000, lookback=lookback)
    # Train input window max index = splits.train_targets[-1]
    max_train_input_row = int(splits.train_targets[-1])
    min_val_input_row = int(splits.val_targets[0]) - lookback + 1
    assert min_val_input_row > max_train_input_row, (
        f"Overlap Train->Val: {min_val_input_row} <= {max_train_input_row}"
    )

    max_val_input_row = int(splits.val_targets[-1])
    min_test_input_row = int(splits.test_targets[0]) - lookback + 1
    assert min_test_input_row > max_val_input_row, (
        f"Overlap Val->Test: {min_test_input_row} <= {max_val_input_row}"
    )

    for fold in make_walk_forward_splits(n_rows=1000, lookback=lookback):
        assert int(fold.val_targets[0]) - lookback + 1 > int(fold.train_targets[-1])
        assert int(fold.test_targets[0]) - lookback + 1 > int(fold.val_targets[-1])


def test_scaler_fit_only_on_train():
    df = _make_synthetic_ohlc(500)
    feat_df = compute_causal_features(df)
    X_raw = feat_df[ALL_FEATURES].to_numpy(dtype=np.float64)
    splits = make_chronological_splits(len(feat_df), lookback=24)

    X_scaled_orig, scaler_orig = fit_transform_scaler(X_raw.copy(), splits.train_raw_end)

    # Corrupt Val and Test rows massively; Train scaler & scaled train values MUST stay bit-identical
    X_corrupted = X_raw.copy()
    X_corrupted[splits.train_raw_end :] += 1e6
    X_scaled_corr, scaler_corr = fit_transform_scaler(X_corrupted, splits.train_raw_end)

    assert np.array_equal(scaler_orig.mean_, scaler_corr.mean_)
    assert np.array_equal(scaler_orig.scale_, scaler_corr.scale_)
    assert np.array_equal(
        X_scaled_orig[: splits.train_raw_end],
        X_scaled_corr[: splits.train_raw_end],
    )


def test_features_and_candlestick_image_causality():
    df = _make_synthetic_ohlc(250)
    t_check = 120

    feat_orig = compute_causal_features(df)
    # Mutate all future bars after index t_check + 26 + 2 (so well after t_check in feat_df)
    df_mut = df.copy()
    cutoff_raw = t_check + 26 + 1
    df_mut.loc[cutoff_raw:, ["open", "high", "low", "close"]] *= 5.0
    feat_mut = compute_causal_features(df_mut)

    # All feature values up to index t_check must be identical
    assert np.allclose(
        feat_orig.loc[:t_check, ALL_FEATURES].to_numpy(),
        feat_mut.loc[:t_check, ALL_FEATURES].to_numpy(),
        atol=1e-12,
    )

    # Rendered candlestick image at t_check must be bit-identical
    win_orig = feat_orig.loc[t_check - 23 : t_check, ["open", "high", "low", "close"]].to_numpy()
    win_mut = feat_mut.loc[t_check - 23 : t_check, ["open", "high", "low", "close"]].to_numpy()
    ema_orig = feat_orig.loc[t_check - 23 : t_check, "ema9"].to_numpy()
    ema_mut = feat_mut.loc[t_check - 23 : t_check, "ema9"].to_numpy()

    img1 = render_candlestick_window(win_orig, ema_orig, img_size=48)
    img2 = render_candlestick_window(win_mut, ema_mut, img_size=48)
    assert np.array_equal(img1, img2)

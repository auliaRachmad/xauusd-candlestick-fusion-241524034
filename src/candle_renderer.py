"""
Deterministic, strictly causal Japanese Candlestick Chart Image Renderer.
Converts a window of L OHLC bars (+ causal EMA9) into an H x W x 3 uint8 RGB image
normalized strictly within [min(low), max(high)] of that window alone.
"""
from __future__ import annotations

import numpy as np


def render_candlestick_window(
    ohlc_window: np.ndarray,
    ema_window: np.ndarray | None = None,
    img_size: int = 48,
) -> np.ndarray:
    """
    Parameters
    ----------
    ohlc_window : ndarray of shape (L, 4) with columns [open, high, low, close].
    ema_window  : optional ndarray of shape (L,) with causal EMA-9 values.
    img_size    : square image side length (default 48x48).

    Returns
    -------
    img : ndarray of shape (img_size, img_size, 3), dtype uint8.
    """
    L = ohlc_window.shape[0]
    img = np.full((img_size, img_size, 3), 255, dtype=np.uint8)

    o = ohlc_window[:, 0]
    h = ohlc_window[:, 1]
    l = ohlc_window[:, 2]
    c = ohlc_window[:, 3]

    p_min = float(np.min(l))
    p_max = float(np.max(h))
    if ema_window is not None:
        p_min = min(p_min, float(np.min(ema_window)))
        p_max = max(p_max, float(np.max(ema_window)))

    span = p_max - p_min
    if span <= 1e-12:
        span = 1e-6
    pad = 0.06 * span
    lo_bound = p_min - pad
    hi_bound = p_max + pad
    full_span = hi_bound - lo_bound

    def price_to_y(p: float) -> int:
        norm = (p - lo_bound) / full_span
        y = int(round((1.0 - norm) * (img_size - 3))) + 1
        return max(0, min(img_size - 1, y))

    # Subtle horizontal grid lines at 25%, 50%, 75% height for spatial scale reference
    for frac in (0.25, 0.5, 0.75):
        gy = int(round(frac * (img_size - 1)))
        img[gy, :, :] = (238, 240, 244)

    margin_x = 1
    usable_w = img_size - 2 * margin_x
    step = usable_w / max(L, 1)
    body_half_w = max(0, int(step * 0.30))

    bull_color = np.array([0, 155, 75], dtype=np.uint8)
    bear_color = np.array([210, 45, 45], dtype=np.uint8)
    wick_color = np.array([45, 48, 55], dtype=np.uint8)
    ema_color = np.array([32, 102, 210], dtype=np.uint8)

    ema_points: list[tuple[int, int]] = []

    for i in range(L):
        xc = margin_x + int(round((i + 0.5) * step))
        xc = max(0, min(img_size - 1, xc))

        yh = price_to_y(float(h[i]))
        yl = price_to_y(float(l[i]))
        yo = price_to_y(float(o[i]))
        yc = price_to_y(float(c[i]))

        # Draw wick
        y_top_w = min(yh, yl)
        y_bot_w = max(yh, yl)
        img[y_top_w : y_bot_w + 1, xc] = wick_color

        # Draw body
        y_top_b = min(yo, yc)
        y_bot_b = max(yo, yc)
        x0 = max(0, xc - body_half_w)
        x1 = min(img_size - 1, xc + body_half_w)
        color = bull_color if c[i] >= o[i] else bear_color
        img[y_top_b : y_bot_b + 1, x0 : x1 + 1] = color

        if ema_window is not None:
            ema_points.append((xc, price_to_y(float(ema_window[i]))))

    # Overlay causal EMA-9 polyline
    if ema_window is not None and len(ema_points) > 1:
        for (x0, y0), (x1, y1) in zip(ema_points[:-1], ema_points[1:]):
            n_pts = max(abs(x1 - x0), abs(y1 - y0), 1)
            xs = np.round(np.linspace(x0, x1, n_pts + 1)).astype(int)
            ys = np.round(np.linspace(y0, y1, n_pts + 1)).astype(int)
            img[ys, xs] = ema_color

    return img


def render_all_windows(
    df_feat,
    lookback: int = 24,
    img_size: int = 48,
) -> np.ndarray:
    """
    Pre-renders candlestick images for every target index t in [lookback-1, len(df_feat)-1].
    Wait: returns array aligned with df_feat indices (shape (len(df_feat), img_size, img_size, 3)),
    where index t uses rows [t - lookback + 1 : t + 1]. Rows < lookback-1 remain zeros and are never indexed.
    """
    ohlc = df_feat[["open", "high", "low", "close"]].to_numpy(dtype=np.float64)
    ema = df_feat["ema9"].to_numpy(dtype=np.float64) if "ema9" in df_feat.columns else None
    n = len(df_feat)
    images = np.zeros((n, img_size, img_size, 3), dtype=np.uint8)
    for t in range(lookback - 1, n):
        start = t - lookback + 1
        e_win = ema[start : t + 1] if ema is not None else None
        images[t] = render_candlestick_window(ohlc[start : t + 1], e_win, img_size=img_size)
    return images

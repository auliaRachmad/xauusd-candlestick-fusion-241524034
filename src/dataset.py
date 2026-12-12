"""
Leakage-free chronological dataset splitting, scaling, and walk-forward fold generation.
Guarantees:
  1. Strict chronological order (no shuffling across time).
  2. Explicit L-bar embargo gap between Train->Val and Val->Test so no rolling window overlaps.
  3. StandardScaler fit strictly on Train rows only.
"""
from __future__ import annotations

from dataclasses import dataclass
import numpy as np
import torch
from sklearn.preprocessing import StandardScaler
from torch.utils.data import Dataset


@dataclass
class SplitIndices:
    train_targets: np.ndarray
    val_targets: np.ndarray
    test_targets: np.ndarray
    train_raw_end: int  # exclusive row bound used to fit StandardScaler


def make_chronological_splits(
    n_rows: int,
    lookback: int,
    train_frac: float = 0.70,
    val_frac: float = 0.15,
    embargo: int | None = None,
) -> SplitIndices:
    """
    Suppose rows are 0 .. n_rows-1.
    A sample with target index t uses input rows [t - lookback + 1 .. t] and predicts t -> t+1.
    To ensure ZERO overlap between train input bars and val input bars:
      - Train uses raw rows [0 .. train_end - 1], target indices [lookback-1 .. train_end-1].
      - Embargo skips `embargo` bars (default = lookback), so Val target starts at train_end + embargo,
        meaning Val's earliest input row is (train_end + embargo) - lookback + 1 >= train_end + 1 > train_end - 1!
      - Same embargo between Val and Test.
    """
    if embargo is None:
        embargo = lookback

    train_end = int(round(n_rows * train_frac))
    val_end = int(round(n_rows * (train_frac + val_frac)))

    train_targets = np.arange(lookback - 1, train_end, dtype=np.int64)
    val_start_target = train_end + embargo
    val_targets = np.arange(val_start_target, val_end, dtype=np.int64)
    test_start_target = val_end + embargo
    test_targets = np.arange(test_start_target, n_rows, dtype=np.int64)

    if len(train_targets) < 50 or len(val_targets) < 20 or len(test_targets) < 20:
        raise ValueError(
            f"Split too small: train={len(train_targets)}, val={len(val_targets)}, test={len(test_targets)}"
        )

    return SplitIndices(
        train_targets=train_targets,
        val_targets=val_targets,
        test_targets=test_targets,
        train_raw_end=train_end,
    )


def make_walk_forward_splits(n_rows: int, lookback: int) -> list[SplitIndices]:
    """
    3 expanding-window chronological walk-forward folds with embargo = lookback:
      Fold 1: Train 0..45%, Val 45%..55%, Test 55%..70%
      Fold 2: Train 0..60%, Val 60%..70%, Test 70%..85%
      Fold 3: Train 0..70%, Val 70%..85%, Test 85%..100%
    """
    configs = [
        (0.45, 0.10, 0.70),
        (0.60, 0.10, 0.85),
        (0.70, 0.15, 1.00),
    ]
    folds: list[SplitIndices] = []
    for tr_f, val_f, te_end_f in configs:
        sub_n = int(round(n_rows * te_end_f))
        tr_end = int(round(n_rows * tr_f))
        val_end = int(round(n_rows * (tr_f + val_f)))
        emb = lookback

        tr_t = np.arange(lookback - 1, tr_end, dtype=np.int64)
        va_t = np.arange(tr_end + emb, val_end, dtype=np.int64)
        te_t = np.arange(val_end + emb, sub_n, dtype=np.int64)
        folds.append(
            SplitIndices(
                train_targets=tr_t,
                val_targets=va_t,
                test_targets=te_t,
                train_raw_end=tr_end,
            )
        )
    return folds


def fit_transform_scaler(
    X_raw: np.ndarray,
    train_raw_end: int,
) -> tuple[np.ndarray, StandardScaler]:
    """Fits StandardScaler strictly on X_raw[:train_raw_end] and transforms all rows."""
    scaler = StandardScaler()
    scaler.fit(X_raw[:train_raw_end])
    X_scaled = scaler.transform(X_raw).astype(np.float32)
    return X_scaled, scaler


class MultimodalCandleDataset(Dataset):
    """PyTorch Dataset returning (seq_features, candle_img_chw, y_dir, y_ret) per target index t."""

    def __init__(
        self,
        X_scaled: np.ndarray,
        images_uint8: np.ndarray,
        y_dir: np.ndarray,
        y_ret: np.ndarray,
        target_indices: np.ndarray,
        lookback: int,
    ) -> None:
        self.X = X_scaled
        self.images = images_uint8
        self.y_dir = y_dir.astype(np.float32)
        self.y_ret = y_ret.astype(np.float32)
        self.targets = target_indices
        self.lookback = lookback

    def __len__(self) -> int:
        return len(self.targets)

    def __getitem__(self, idx: int):
        t = int(self.targets[idx])
        seq = self.X[t - self.lookback + 1 : t + 1]  # (L, F)
        img = self.images[t].astype(np.float32) / 255.0  # (H, W, 3)
        img_chw = np.transpose(img, (2, 0, 1))  # (3, H, W)
        return (
            torch.from_numpy(seq),
            torch.from_numpy(img_chw),
            torch.tensor(self.y_dir[t], dtype=torch.float32),
            torch.tensor(self.y_ret[t], dtype=torch.float32),
        )

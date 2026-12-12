"""
Evaluation metrics, statistical significance tests (Paired t-test, Wilcoxon, McNemar, 95% CI),
spread-aware XAU/USD backtesting simulator, and inference latency benchmarking.
"""
from __future__ import annotations

import math
import time
import numpy as np
import torch
from scipy import stats
from sklearn.metrics import (
    accuracy_score,
    brier_score_loss,
    f1_score,
    matthews_corrcoef,
    precision_score,
    recall_score,
    roc_auc_score,
)


def compute_classification_metrics(
    y_true: np.ndarray,
    probs: np.ndarray,
    threshold: float = 0.5,
) -> dict[str, float]:
    y_true_int = y_true.astype(int)
    preds = (probs >= threshold).astype(int)

    acc = float(accuracy_score(y_true_int, preds))
    macro_f1 = float(f1_score(y_true_int, preds, average="macro", zero_division=0))
    prec = float(precision_score(y_true_int, preds, zero_division=0))
    rec = float(recall_score(y_true_int, preds, zero_division=0))
    mcc = float(matthews_corrcoef(y_true_int, preds)) if len(np.unique(preds)) > 1 else 0.0
    brier = float(brier_score_loss(y_true_int, np.clip(probs, 1e-6, 1 - 1e-6)))
    try:
        auc = float(roc_auc_score(y_true_int, probs))
    except ValueError:
        auc = 0.5

    return {
        "directional_accuracy": round(acc * 100.0, 4),
        "macro_f1": round(macro_f1 * 100.0, 4),
        "precision": round(prec * 100.0, 4),
        "recall": round(rec * 100.0, 4),
        "roc_auc": round(auc, 5),
        "mcc": round(mcc, 5),
        "brier_score": round(brier, 5),
    }


def tune_trade_threshold_on_val(
    val_probs: np.ndarray,
    val_rets: np.ndarray,
    cost_bps: float = 2.5,
    periods_per_year: float = 24.0 * 252.0,
) -> float:
    """
    Selects neutral-zone threshold tau in {0.0, 0.01, 0.02, 0.03, 0.04, 0.05}
    strictly on Validation set to maximize Validation Sharpe Ratio (minimum 20 trades).
    Position: +1 if p > 0.5 + tau, -1 if p < 0.5 - tau, else 0.
    """
    best_tau = 0.0
    best_score = -1e9
    for tau in (0.0, 0.01, 0.02, 0.03, 0.04, 0.05):
        bt = simulate_backtest(val_probs, val_rets, tau=tau, cost_bps=cost_bps, periods_per_year=periods_per_year)
        if bt["total_trades"] >= 20 and bt["sharpe_ratio"] > best_score:
            best_score = bt["sharpe_ratio"]
            best_tau = tau
    return best_tau


def simulate_backtest(
    probs: np.ndarray,
    log_rets: np.ndarray,
    tau: float = 0.0,
    cost_bps: float = 2.5,
    periods_per_year: float = 24.0 * 252.0,
) -> dict:
    """
    Transaction-cost-aware Long/Short/Flat backtest on next-bar log returns.
    cost_bps = 2.5 bps (0.00025) round-trip -> 1.25 bps charged per unit change in position |pos_t - pos_{t-1}|.
    Note: switching from -1 to +1 pays full 2.5 bps round-trip; entering from 0 to +1 pays 1.25 bps.
    """
    pos = np.where(probs > 0.5 + tau, 1.0, np.where(probs < 0.5 - tau, -1.0, 0.0))
    prev_pos = np.concatenate([[0.0], pos[:-1]])
    turnover = np.abs(pos - prev_pos)
    half_cost = (cost_bps * 1e-4) * 0.5
    strat_log_ret = pos * log_rets - turnover * half_cost

    equity = np.exp(np.cumsum(strat_log_ret))
    cum_ret_pct = float((equity[-1] - 1.0) * 100.0)

    bh_equity = np.exp(np.cumsum(log_rets))
    bh_cum_ret_pct = float((bh_equity[-1] - 1.0) * 100.0)

    mean_r = float(np.mean(strat_log_ret))
    std_r = float(np.std(strat_log_ret, ddof=1))
    sharpe = float((mean_r / std_r) * math.sqrt(periods_per_year)) if std_r > 1e-12 else 0.0

    bh_mean = float(np.mean(log_rets))
    bh_std = float(np.std(log_rets, ddof=1))
    bh_sharpe = float((bh_mean / bh_std) * math.sqrt(periods_per_year)) if bh_std > 1e-12 else 0.0

    running_max = np.maximum.accumulate(np.concatenate([[1.0], equity]))[1:]
    drawdown = (equity - running_max) / running_max
    max_dd_pct = float(np.min(drawdown) * 100.0)

    bh_rmax = np.maximum.accumulate(np.concatenate([[1.0], bh_equity]))[1:]
    bh_mdd = float(np.min((bh_equity - bh_rmax) / bh_rmax) * 100.0)

    active_mask = pos != 0.0
    active_rets = strat_log_ret[active_mask]
    win_rate = float(np.mean(active_rets > 0.0) * 100.0) if len(active_rets) > 0 else 0.0
    gross_gain = float(np.sum(active_rets[active_rets > 0.0]))
    gross_loss = float(np.abs(np.sum(active_rets[active_rets < 0.0])))
    profit_factor = float(gross_gain / gross_loss) if gross_loss > 1e-12 else (99.0 if gross_gain > 0 else 0.0)

    total_trades = int(np.sum(turnover > 0))
    exposure_pct = float(np.mean(active_mask) * 100.0)

    return {
        "tau": float(tau),
        "cum_return_pct": round(cum_ret_pct, 3),
        "sharpe_ratio": round(sharpe, 3),
        "max_drawdown_pct": round(max_dd_pct, 3),
        "win_rate_pct": round(win_rate, 2),
        "profit_factor": round(profit_factor, 3),
        "total_trades": total_trades,
        "exposure_pct": round(exposure_pct, 2),
        "buy_hold_return_pct": round(bh_cum_ret_pct, 3),
        "buy_hold_sharpe": round(bh_sharpe, 3),
        "buy_hold_max_dd_pct": round(bh_mdd, 3),
        "equity_curve": [round(float(x), 6) for x in equity],
        "buy_hold_curve": [round(float(x), 6) for x in bh_equity],
    }


def summarize_with_ci(values: list[float]) -> dict[str, float]:
    arr = np.asarray(values, dtype=np.float64)
    n = len(arr)
    mean = float(np.mean(arr))
    std = float(np.std(arr, ddof=1)) if n > 1 else 0.0
    if n > 1:
        t_crit = float(stats.t.ppf(0.975, df=n - 1))
        ci95 = t_crit * std / math.sqrt(n)
    else:
        ci95 = 0.0
    return {
        "mean": round(mean, 4),
        "std": round(std, 4),
        "ci95": round(ci95, 4),
        "min": round(float(np.min(arr)), 4),
        "max": round(float(np.max(arr)), 4),
    }


def paired_statistical_tests(a: list[float], b: list[float]) -> dict[str, float]:
    """Compares vector a (proposed) vs vector b (baseline)."""
    arr_a = np.asarray(a, dtype=np.float64)
    arr_b = np.asarray(b, dtype=np.float64)
    diff = arr_a - arr_b
    if np.allclose(diff, 0.0):
        return {"t_stat": 0.0, "t_pvalue": 1.0, "wilcoxon_stat": 0.0, "wilcoxon_pvalue": 1.0, "mean_diff": 0.0}
    t_stat, t_p = stats.ttest_rel(arr_a, arr_b)
    try:
        w_stat, w_p = stats.wilcoxon(arr_a, arr_b)
    except ValueError:
        w_stat, w_p = 0.0, 1.0
    return {
        "mean_diff": round(float(np.mean(diff)), 5),
        "t_stat": round(float(t_stat), 4),
        "t_pvalue": round(float(t_p), 6),
        "wilcoxon_stat": round(float(w_stat), 4),
        "wilcoxon_pvalue": round(float(w_p), 6),
    }


def mcnemar_test(y_true: np.ndarray, probs_a: np.ndarray, probs_b: np.ndarray) -> dict[str, float]:
    """Exact/asymptotic McNemar test comparing predictions of model A vs model B on identical test set."""
    y = y_true.astype(int)
    pa = (probs_a >= 0.5).astype(int)
    pb = (probs_b >= 0.5).astype(int)
    ca = pa == y
    cb = pb == y
    n01 = int(np.sum((~ca) & cb))  # A wrong, B right
    n10 = int(np.sum(ca & (~cb)))  # A right, B wrong
    denom = n01 + n10
    if denom == 0:
        return {"n10_a_only": n10, "n01_b_only": n01, "chi2": 0.0, "p_value": 1.0}
    chi2 = ((abs(n10 - n01) - 1.0) ** 2) / denom if abs(n10 - n01) >= 1 else 0.0
    p_val = float(stats.chi2.sf(chi2, df=1))
    return {
        "n10_a_only": n10,
        "n01_b_only": n01,
        "chi2": round(float(chi2), 4),
        "p_value": round(p_val, 6),
    }


@torch.no_grad()
def benchmark_inference_latency(
    model: torch.nn.Module,
    seq_shape: tuple[int, int],
    img_shape: tuple[int, int, int],
    device: torch.device,
    warmup: int = 150,
    iters: int = 800,
) -> dict:
    """Measures single-candle inference latency (ms) and batch-32 throughput (candles/s)."""
    model.eval()
    seq_1 = torch.randn((1, *seq_shape), device=device)
    img_1 = torch.randn((1, *img_shape), device=device)

    for _ in range(warmup):
        _ = model(seq_1, img_1)
    if device.type == "cuda":
        torch.cuda.synchronize()

    latencies_ms = []
    for _ in range(iters):
        if device.type == "cuda":
            torch.cuda.synchronize()
        t0 = time.perf_counter()
        _ = model(seq_1, img_1)
        if device.type == "cuda":
            torch.cuda.synchronize()
        t1 = time.perf_counter()
        latencies_ms.append((t1 - t0) * 1000.0)

    arr = np.asarray(latencies_ms, dtype=np.float64)

    # Batch-32 throughput
    seq_32 = torch.randn((32, *seq_shape), device=device)
    img_32 = torch.randn((32, *img_shape), device=device)
    for _ in range(50):
        _ = model(seq_32, img_32)
    if device.type == "cuda":
        torch.cuda.synchronize()
    t_b0 = time.perf_counter()
    for _ in range(200):
        _ = model(seq_32, img_32)
    if device.type == "cuda":
        torch.cuda.synchronize()
    t_b1 = time.perf_counter()
    batch_throughput = (32.0 * 200.0) / max(t_b1 - t_b0, 1e-9)

    return {
        "single_mean_ms": round(float(np.mean(arr)), 4),
        "single_median_ms": round(float(np.median(arr)), 4),
        "single_p95_ms": round(float(np.percentile(arr, 95)), 4),
        "single_std_ms": round(float(np.std(arr, ddof=1)), 4),
        "batch32_throughput_cps": round(float(batch_throughput), 1),
        "samples_ms": [round(float(x), 4) for x in arr[::4]],  # 200 samples for boxplot
    }

"""
Apple-to-Apple Training & Evaluation Harness for XAU/USD Directional Forecasting.
Runs:
  Exp 1: Primary 1H XAU/USD Benchmark (M0a, M0b, M1, M2, M3, M4) across r=5 seeds.
  Exp 2: Ablation Study on M4 (M4-Full, M4-NoMorph, M4-Concat) + Lookback L in {12, 24, 48}.
  Exp 3: Walk-Forward 3-Fold Chronological Stability (M1, M2, M3, M4; 3 folds x 3 seeds = 9 runs/model).
  Exp 4: Cross-Timeframe Generalization on 1D XAU/USD (M1, M2, M3, M4; r=5 seeds).
Saves results to results/experiment_results.json and results/summary_tables.csv.
"""
from __future__ import annotations

import copy
import json
import random
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from sklearn.linear_model import LogisticRegression
from torch.utils.data import DataLoader

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.candle_renderer import render_all_windows
from src.dataset import (
    MultimodalCandleDataset,
    SplitIndices,
    fit_transform_scaler,
    make_chronological_splits,
    make_walk_forward_splits,
)
from src.evaluate import (
    benchmark_inference_latency,
    compute_classification_metrics,
    mcnemar_test,
    paired_statistical_tests,
    simulate_backtest,
    summarize_with_ci,
    tune_trade_threshold_on_val,
)
from src.features import ALL_FEATURES, BASE_FEATURES, compute_causal_features
from src.models import (
    BaselineLSTM,
    CandleFusionNet,
    CandlestickCNN2D,
    Conv1DLSTM,
    count_parameters,
)

SEEDS_5 = [42, 102, 202, 302, 402]
SEEDS_3 = [42, 102, 202]
COST_BPS = 2.5


def set_seed(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)
    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.benchmark = False


def build_model(model_name: str, n_base: int = 10, n_all: int = 16) -> tuple[nn.Module, str]:
    """Returns (model, feature_mode) where feature_mode is 'base' or 'all'."""
    if model_name == "M1_BaselineLSTM":
        return BaselineLSTM(in_features=n_base, hidden_dim=64, dropout=0.25), "base"
    if model_name == "M2_Conv1DLSTM":
        return Conv1DLSTM(in_features=n_all, hidden_dim=64, dropout=0.25), "all"
    if model_name == "M3_CandlestickCNN2D":
        return CandlestickCNN2D(embed_dim=64, dropout=0.25), "all"
    if model_name == "M4_CandleFusionNet":
        return CandleFusionNet(in_features=n_all, embed_dim=64, dropout=0.25, fusion_mode="gated"), "all"
    if model_name == "M4_NoMorph":
        return CandleFusionNet(in_features=n_base, embed_dim=64, dropout=0.25, fusion_mode="gated"), "base"
    if model_name == "M4_Concat":
        return CandleFusionNet(in_features=n_all, embed_dim=64, dropout=0.25, fusion_mode="concat"), "all"
    raise ValueError(f"Unknown model: {model_name}")


@torch.no_grad()
def predict_probs(model: nn.Module, loader: DataLoader, device: torch.device) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    model.eval()
    probs_all, y_all, ret_all = [], [], []
    for seq, img, y_dir, y_ret in loader:
        seq = seq.to(device, non_blocking=True)
        img = img.to(device, non_blocking=True)
        logits = model(seq, img)
        probs = torch.sigmoid(logits)
        probs_all.append(probs.cpu().numpy())
        y_all.append(y_dir.numpy())
        ret_all.append(y_ret.numpy())
    return np.concatenate(probs_all), np.concatenate(y_all), np.concatenate(ret_all)


def train_one_run(
    model_name: str,
    X_base: np.ndarray,
    X_all: np.ndarray,
    images: np.ndarray,
    y_dir: np.ndarray,
    y_ret: np.ndarray,
    splits: SplitIndices,
    lookback: int,
    seed: int,
    device: torch.device,
    periods_per_year: float,
    max_epochs: int = 35,
    batch_size: int = 64,
    patience: int = 7,
) -> dict:
    set_seed(seed)
    model, feat_mode = build_model(model_name, n_base=X_base.shape[1], n_all=X_all.shape[1])
    model = model.to(device)
    X_raw = X_base if feat_mode == "base" else X_all

    X_scaled, _ = fit_transform_scaler(X_raw, splits.train_raw_end)

    ds_train = MultimodalCandleDataset(X_scaled, images, y_dir, y_ret, splits.train_targets, lookback)
    ds_val = MultimodalCandleDataset(X_scaled, images, y_dir, y_ret, splits.val_targets, lookback)
    ds_test = MultimodalCandleDataset(X_scaled, images, y_dir, y_ret, splits.test_targets, lookback)

    g = torch.Generator()
    g.manual_seed(seed)
    dl_train = DataLoader(ds_train, batch_size=batch_size, shuffle=True, generator=g, drop_last=False)
    dl_val = DataLoader(ds_val, batch_size=128, shuffle=False)
    dl_test = DataLoader(ds_test, batch_size=128, shuffle=False)

    y_tr = y_dir[splits.train_targets]
    n_pos = max(float(np.sum(y_tr == 1)), 1.0)
    n_neg = max(float(np.sum(y_tr == 0)), 1.0)
    pos_weight = torch.tensor([n_neg / n_pos], dtype=torch.float32, device=device)

    criterion = nn.BCEWithLogitsLoss(pos_weight=pos_weight)
    optimizer = torch.optim.AdamW(model.parameters(), lr=1e-3, weight_decay=1e-4)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=max_epochs, eta_min=1e-5)

    best_val_loss = float("inf")
    best_state = copy.deepcopy(model.state_dict())
    no_improve = 0
    epoch_times = []
    best_epoch = 0

    for epoch in range(1, max_epochs + 1):
        t0 = time.perf_counter()
        model.train()
        for seq, img, yb, _ in dl_train:
            seq = seq.to(device, non_blocking=True)
            img = img.to(device, non_blocking=True)
            yb = yb.to(device, non_blocking=True)
            optimizer.zero_grad(set_to_none=True)
            logits = model(seq, img)
            loss = criterion(logits, yb)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            optimizer.step()
        scheduler.step()
        epoch_times.append(time.perf_counter() - t0)

        # Validation loss for model selection (unbiased by test)
        model.eval()
        val_loss_sum, val_n = 0.0, 0
        with torch.no_grad():
            for seq, img, yb, _ in dl_val:
                seq = seq.to(device, non_blocking=True)
                img = img.to(device, non_blocking=True)
                yb = yb.to(device, non_blocking=True)
                loss = criterion(model(seq, img), yb)
                val_loss_sum += float(loss.item()) * len(yb)
                val_n += len(yb)
        val_loss = val_loss_sum / max(val_n, 1)

        if val_loss < best_val_loss - 1e-5:
            best_val_loss = val_loss
            best_state = copy.deepcopy(model.state_dict())
            best_epoch = epoch
            no_improve = 0
        else:
            no_improve += 1
            if no_improve >= patience:
                break

    model.load_state_dict(best_state)
    val_probs, val_y, val_rets = predict_probs(model, dl_val, device)
    test_probs, test_y, test_rets = predict_probs(model, dl_test, device)

    cls_metrics = compute_classification_metrics(test_y, test_probs)
    best_tau = tune_trade_threshold_on_val(val_probs, val_rets, cost_bps=COST_BPS, periods_per_year=periods_per_year)
    bt = simulate_backtest(test_probs, test_rets, tau=best_tau, cost_bps=COST_BPS, periods_per_year=periods_per_year)

    return {
        "seed": seed,
        "params": count_parameters(model),
        "best_epoch": best_epoch,
        "mean_epoch_s": round(float(np.mean(epoch_times)), 3),
        "metrics": cls_metrics,
        "backtest": bt,
        "test_probs": test_probs,
        "test_y": test_y,
        "test_rets": test_rets,
    }


def run_classical_baselines(
    feat_df: pd.DataFrame,
    X_base: np.ndarray,
    y_dir: np.ndarray,
    y_ret: np.ndarray,
    splits: SplitIndices,
    lookback: int,
    periods_per_year: float,
) -> dict:
    # M0a: Naive persistence (predict next bar same direction as current bar close[t] > close[t-1])
    log_ret_curr = feat_df["log_ret"].to_numpy()
    val_probs_m0a = np.where(log_ret_curr[splits.val_targets] > 0, 0.75, 0.25)
    test_probs_m0a = np.where(log_ret_curr[splits.test_targets] > 0, 0.75, 0.25)
    test_y = y_dir[splits.test_targets]
    test_rets = y_ret[splits.test_targets]
    val_rets = y_ret[splits.val_targets]

    m0a_cls = compute_classification_metrics(test_y, test_probs_m0a)
    m0a_bt = simulate_backtest(test_probs_m0a, test_rets, tau=0.0, cost_bps=COST_BPS, periods_per_year=periods_per_year)

    # M0b: Regularized Logistic Regression on flattened lookback base features
    X_scaled, _ = fit_transform_scaler(X_base, splits.train_raw_end)

    def build_flat(targets: np.ndarray) -> np.ndarray:
        # Use summary stats + last 5 bars to prevent huge overfitting on 24*10=240 dims
        rows = []
        for t in targets:
            win = X_scaled[t - lookback + 1 : t + 1]
            last5 = win[-5:].reshape(-1)
            w_mean = win.mean(axis=0)
            w_std = win.std(axis=0)
            rows.append(np.concatenate([last5, w_mean, w_std]))
        return np.vstack(rows)

    X_tr_lr = build_flat(splits.train_targets)
    X_va_lr = build_flat(splits.val_targets)
    X_te_lr = build_flat(splits.test_targets)

    clf = LogisticRegression(C=0.1, max_iter=1000, class_weight="balanced", random_state=42)
    clf.fit(X_tr_lr, y_dir[splits.train_targets])
    val_probs_m0b = clf.predict_proba(X_va_lr)[:, 1]
    test_probs_m0b = clf.predict_proba(X_te_lr)[:, 1]

    m0b_cls = compute_classification_metrics(test_y, test_probs_m0b)
    tau_m0b = tune_trade_threshold_on_val(val_probs_m0b, val_rets, cost_bps=COST_BPS, periods_per_year=periods_per_year)
    m0b_bt = simulate_backtest(test_probs_m0b, test_rets, tau=tau_m0b, cost_bps=COST_BPS, periods_per_year=periods_per_year)

    return {
        "M0a_Persistence": {
            "params": 0,
            "metrics": m0a_cls,
            "backtest": {k: v for k, v in m0a_bt.items() if k not in ("equity_curve", "buy_hold_curve")},
        },
        "M0b_LogisticReg": {
            "params": int(clf.coef_.size + clf.intercept_.size),
            "metrics": m0b_cls,
            "backtest": {k: v for k, v in m0b_bt.items() if k not in ("equity_curve", "buy_hold_curve")},
        },
    }


def aggregate_runs(runs: list[dict]) -> dict:
    metric_keys = ["directional_accuracy", "macro_f1", "precision", "recall", "roc_auc", "mcc", "brier_score"]
    bt_keys = ["cum_return_pct", "sharpe_ratio", "max_drawdown_pct", "win_rate_pct", "profit_factor", "total_trades"]

    agg_metrics = {k: summarize_with_ci([r["metrics"][k] for r in runs]) for k in metric_keys}
    agg_bt = {k: summarize_with_ci([r["backtest"][k] for r in runs]) for k in bt_keys}
    mean_probs = np.mean(np.stack([r["test_probs"] for r in runs], axis=0), axis=0)
    ens_metrics = compute_classification_metrics(runs[0]["test_y"], mean_probs)

    # Pick median-AUC seed for representative equity curve
    aucs = [r["metrics"]["roc_auc"] for r in runs]
    rep_idx = int(np.argsort(aucs)[len(aucs) // 2])
    rep_run = runs[rep_idx]

    return {
        "params": runs[0]["params"],
        "n_seeds": len(runs),
        "mean_epoch_s": round(float(np.mean([r["mean_epoch_s"] for r in runs])), 3),
        "metrics_summary": agg_metrics,
        "backtest_summary": agg_bt,
        "ensemble_metrics": ens_metrics,
        "raw_seeds": [
            {
                "seed": r["seed"],
                "best_epoch": r["best_epoch"],
                "metrics": r["metrics"],
                "backtest": {k: v for k, v in r["backtest"].items() if k not in ("equity_curve", "buy_hold_curve")},
            }
            for r in runs
        ],
        "rep_seed": rep_run["seed"],
        "rep_equity_curve": rep_run["backtest"]["equity_curve"],
        "buy_hold_curve": rep_run["backtest"]["buy_hold_curve"],
        "buy_hold_return_pct": rep_run["backtest"]["buy_hold_return_pct"],
        "buy_hold_sharpe": rep_run["backtest"]["buy_hold_sharpe"],
        "buy_hold_max_dd_pct": rep_run["backtest"]["buy_hold_max_dd_pct"],
        "_mean_probs": mean_probs,
        "_test_y": runs[0]["test_y"],
        "_per_seed_auc": [r["metrics"]["roc_auc"] for r in runs],
        "_per_seed_f1": [r["metrics"]["macro_f1"] for r in runs],
        "_per_seed_da": [r["metrics"]["directional_accuracy"] for r in runs],
        "_per_seed_sharpe": [r["backtest"]["sharpe_ratio"] for r in runs],
    }


def prepare_dataset(csv_path: Path, lookback: int = 24, img_size: int = 48):
    raw_df = pd.read_csv(csv_path)
    feat_df = compute_causal_features(raw_df)
    images = render_all_windows(feat_df, lookback=lookback, img_size=img_size)
    X_base = feat_df[BASE_FEATURES].to_numpy(dtype=np.float64)
    X_all = feat_df[ALL_FEATURES].to_numpy(dtype=np.float64)
    y_dir = feat_df["y_dir"].to_numpy(dtype=np.int64)
    y_ret = feat_df["y_ret"].to_numpy(dtype=np.float64)
    return feat_df, images, X_base, X_all, y_dir, y_ret


def strip_private(d: dict) -> dict:
    return {k: v for k, v in d.items() if not k.startswith("_")}


def main() -> None:
    t_start = time.perf_counter()
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Using device: {device}" + (f" ({torch.cuda.get_device_name(0)})" if device.type == "cuda" else ""))

    data_1h = ROOT / "data" / "xauusd_1h.csv"
    data_1d = ROOT / "data" / "xauusd_1d.csv"

    # === Prepare Primary 1H Dataset (L=24) ===
    feat_1h, img_1h_24, Xb_1h, Xa_1h, yd_1h, yr_1h = prepare_dataset(data_1h, lookback=24, img_size=48)
    splits_1h = make_chronological_splits(len(feat_1h), lookback=24, train_frac=0.70, val_frac=0.15, embargo=24)
    periods_1h = 24.0 * 252.0

    print(
        f"1H Dataset rows={len(feat_1h)} | Train={len(splits_1h.train_targets)} | "
        f"Val={len(splits_1h.val_targets)} | Test={len(splits_1h.test_targets)}"
    )

    # === Exp 1: Primary Benchmark (1H, L=24, r=5) ===
    print("\n--- Exp 1: Primary Benchmark (1H, L=24, r=5) ---")
    classical_1h = run_classical_baselines(feat_1h, Xb_1h, yd_1h, yr_1h, splits_1h, 24, periods_1h)
    primary_models = ["M1_BaselineLSTM", "M2_Conv1DLSTM", "M3_CandlestickCNN2D", "M4_CandleFusionNet"]
    exp1_agg = {}
    for mname in primary_models:
        runs = [
            train_one_run(mname, Xb_1h, Xa_1h, img_1h_24, yd_1h, yr_1h, splits_1h, 24, s, device, periods_1h)
            for s in SEEDS_5
        ]
        agg = aggregate_runs(runs)
        exp1_agg[mname] = agg
        print(
            f"  {mname}: DA={agg['metrics_summary']['directional_accuracy']['mean']:.2f}% | "
            f"F1={agg['metrics_summary']['macro_f1']['mean']:.2f}% | "
            f"AUC={agg['metrics_summary']['roc_auc']['mean']:.4f} | "
            f"Sharpe={agg['backtest_summary']['sharpe_ratio']['mean']:.2f} | "
            f"Ret={agg['backtest_summary']['cum_return_pct']['mean']:.2f}%"
        )

    # Statistical tests comparing M2, M3, M4 vs M1 on Exp 1
    exp1_stats = {}
    m1 = exp1_agg["M1_BaselineLSTM"]
    for mname in ("M2_Conv1DLSTM", "M3_CandlestickCNN2D", "M4_CandleFusionNet"):
        cand = exp1_agg[mname]
        exp1_stats[f"{mname}_vs_M1"] = {
            "roc_auc": paired_statistical_tests(cand["_per_seed_auc"], m1["_per_seed_auc"]),
            "macro_f1": paired_statistical_tests(cand["_per_seed_f1"], m1["_per_seed_f1"]),
            "directional_accuracy": paired_statistical_tests(cand["_per_seed_da"], m1["_per_seed_da"]),
            "sharpe_ratio": paired_statistical_tests(cand["_per_seed_sharpe"], m1["_per_seed_sharpe"]),
            "mcnemar_ensemble": mcnemar_test(cand["_test_y"], cand["_mean_probs"], m1["_mean_probs"]),
        }

    # === Latency Benchmark on all 4 Neural Models ===
    print("\n--- Latency Benchmark ---")
    latency_results = {}
    for mname in primary_models:
        m_inst, fmode = build_model(mname)
        m_inst = m_inst.to(device)
        n_f = 10 if fmode == "base" else 16
        lat = benchmark_inference_latency(m_inst, seq_shape=(24, n_f), img_shape=(3, 48, 48), device=device)
        latency_results[mname] = lat
        print(f"  {mname}: mean={lat['single_mean_ms']:.3f}ms | p95={lat['single_p95_ms']:.3f}ms | batch32={lat['batch32_throughput_cps']} cps")

    # === Exp 2: Ablation Study & Lookback Sensitivity ===
    print("\n--- Exp 2: Ablation Study & Lookback Sensitivity ---")
    ablation_agg = {"M4_Full": strip_private(exp1_agg["M4_CandleFusionNet"])}
    for ab_name in ("M4_NoMorph", "M4_Concat"):
        runs = [
            train_one_run(ab_name, Xb_1h, Xa_1h, img_1h_24, yd_1h, yr_1h, splits_1h, 24, s, device, periods_1h)
            for s in SEEDS_5
        ]
        ablation_agg[ab_name] = strip_private(aggregate_runs(runs))
        print(
            f"  {ab_name}: DA={ablation_agg[ab_name]['metrics_summary']['directional_accuracy']['mean']:.2f}% | "
            f"AUC={ablation_agg[ab_name]['metrics_summary']['roc_auc']['mean']:.4f}"
        )

    lookback_results = {}
    for L in (12, 24, 48):
        if L == 24:
            imgs_L = img_1h_24
            sp_L = splits_1h
        else:
            imgs_L = render_all_windows(feat_1h, lookback=L, img_size=48)
            sp_L = make_chronological_splits(len(feat_1h), lookback=L, train_frac=0.70, val_frac=0.15, embargo=L)
        lookback_results[str(L)] = {}
        for mname in ("M1_BaselineLSTM", "M4_CandleFusionNet"):
            runs = [
                train_one_run(mname, Xb_1h, Xa_1h, imgs_L, yd_1h, yr_1h, sp_L, L, s, device, periods_1h)
                for s in SEEDS_3
            ]
            agg_L = aggregate_runs(runs)
            lookback_results[str(L)][mname] = strip_private(agg_L)
            print(f"  L={L} {mname}: DA={agg_L['metrics_summary']['directional_accuracy']['mean']:.2f}% | AUC={agg_L['metrics_summary']['roc_auc']['mean']:.4f}")

    # === Exp 3: Walk-Forward 3-Fold Chronological Stability (1H) ===
    print("\n--- Exp 3: Walk-Forward 3-Fold Chronological Stability ---")
    wf_folds = make_walk_forward_splits(len(feat_1h), lookback=24)
    wf_results = {m: [] for m in primary_models}
    wf_paired_auc = {m: [] for m in primary_models}
    wf_paired_f1 = {m: [] for m in primary_models}
    wf_paired_da = {m: [] for m in primary_models}
    wf_paired_sharpe = {m: [] for m in primary_models}

    for f_idx, f_split in enumerate(wf_folds, start=1):
        print(f"  Fold {f_idx}: Train={len(f_split.train_targets)}, Val={len(f_split.val_targets)}, Test={len(f_split.test_targets)}")
        for mname in primary_models:
            runs = [
                train_one_run(mname, Xb_1h, Xa_1h, img_1h_24, yd_1h, yr_1h, f_split, 24, s, device, periods_1h)
                for s in SEEDS_3
            ]
            agg_f = aggregate_runs(runs)
            wf_results[mname].append(
                {
                    "fold": f_idx,
                    "n_train": len(f_split.train_targets),
                    "n_val": len(f_split.val_targets),
                    "n_test": len(f_split.test_targets),
                    "metrics_summary": agg_f["metrics_summary"],
                    "backtest_summary": agg_f["backtest_summary"],
                }
            )
            wf_paired_auc[mname].extend(agg_f["_per_seed_auc"])
            wf_paired_f1[mname].extend(agg_f["_per_seed_f1"])
            wf_paired_da[mname].extend(agg_f["_per_seed_da"])
            wf_paired_sharpe[mname].extend(agg_f["_per_seed_sharpe"])

    wf_summary = {}
    for mname in primary_models:
        wf_summary[mname] = {
            "roc_auc": summarize_with_ci(wf_paired_auc[mname]),
            "macro_f1": summarize_with_ci(wf_paired_f1[mname]),
            "directional_accuracy": summarize_with_ci(wf_paired_da[mname]),
            "sharpe_ratio": summarize_with_ci(wf_paired_sharpe[mname]),
        }
    wf_stats_m4_vs_m1 = {
        "roc_auc": paired_statistical_tests(wf_paired_auc["M4_CandleFusionNet"], wf_paired_auc["M1_BaselineLSTM"]),
        "macro_f1": paired_statistical_tests(wf_paired_f1["M4_CandleFusionNet"], wf_paired_f1["M1_BaselineLSTM"]),
        "directional_accuracy": paired_statistical_tests(wf_paired_da["M4_CandleFusionNet"], wf_paired_da["M1_BaselineLSTM"]),
        "sharpe_ratio": paired_statistical_tests(wf_paired_sharpe["M4_CandleFusionNet"], wf_paired_sharpe["M1_BaselineLSTM"]),
    }

    # === Exp 4: Cross-Timeframe Validation on 1D XAU/USD (L=24, r=5) ===
    print("\n--- Exp 4: Cross-Timeframe Generalization (1D, L=24, r=5) ---")
    feat_1d, img_1d_24, Xb_1d, Xa_1d, yd_1d, yr_1d = prepare_dataset(data_1d, lookback=24, img_size=48)
    splits_1d = make_chronological_splits(len(feat_1d), lookback=24, train_frac=0.70, val_frac=0.15, embargo=24)
    periods_1d = 252.0
    exp4_agg = {}
    for mname in primary_models:
        runs = [
            train_one_run(mname, Xb_1d, Xa_1d, img_1d_24, yd_1d, yr_1d, splits_1d, 24, s, device, periods_1d)
            for s in SEEDS_5
        ]
        agg = aggregate_runs(runs)
        exp4_agg[mname] = agg
        print(
            f"  1D {mname}: DA={agg['metrics_summary']['directional_accuracy']['mean']:.2f}% | "
            f"F1={agg['metrics_summary']['macro_f1']['mean']:.2f}% | "
            f"AUC={agg['metrics_summary']['roc_auc']['mean']:.4f} | "
            f"Sharpe={agg['backtest_summary']['sharpe_ratio']['mean']:.2f}"
        )

    exp4_stats_m4_vs_m1 = {
        "roc_auc": paired_statistical_tests(exp4_agg["M4_CandleFusionNet"]["_per_seed_auc"], exp4_agg["M1_BaselineLSTM"]["_per_seed_auc"]),
        "macro_f1": paired_statistical_tests(exp4_agg["M4_CandleFusionNet"]["_per_seed_f1"], exp4_agg["M1_BaselineLSTM"]["_per_seed_f1"]),
        "directional_accuracy": paired_statistical_tests(exp4_agg["M4_CandleFusionNet"]["_per_seed_da"], exp4_agg["M1_BaselineLSTM"]["_per_seed_da"]),
    }

    # === Save Full Results ===
    total_runtime = round(time.perf_counter() - t_start, 2)
    output = {
        "environment": {
            "python": sys.version.split()[0],
            "torch": torch.__version__,
            "device": str(device),
            "gpu_name": torch.cuda.get_device_name(0) if device.type == "cuda" else "CPU",
            "seeds_5": SEEDS_5,
            "seeds_3": SEEDS_3,
            "cost_bps": COST_BPS,
            "total_runtime_s": total_runtime,
        },
        "splits_info": {
            "1h": {
                "feat_rows": len(feat_1h),
                "train_n": len(splits_1h.train_targets),
                "val_n": len(splits_1h.val_targets),
                "test_n": len(splits_1h.test_targets),
                "train_start": str(feat_1h["timestamp"].iloc[splits_1h.train_targets[0]]),
                "train_end": str(feat_1h["timestamp"].iloc[splits_1h.train_targets[-1]]),
                "val_start": str(feat_1h["timestamp"].iloc[splits_1h.val_targets[0]]),
                "val_end": str(feat_1h["timestamp"].iloc[splits_1h.val_targets[-1]]),
                "test_start": str(feat_1h["timestamp"].iloc[splits_1h.test_targets[0]]),
                "test_end": str(feat_1h["timestamp"].iloc[splits_1h.test_targets[-1]]),
                "test_bull_pct": round(float(yd_1h[splits_1h.test_targets].mean() * 100.0), 2),
            },
            "1d": {
                "feat_rows": len(feat_1d),
                "train_n": len(splits_1d.train_targets),
                "val_n": len(splits_1d.val_targets),
                "test_n": len(splits_1d.test_targets),
                "test_start": str(feat_1d["timestamp"].iloc[splits_1d.test_targets[0]]),
                "test_end": str(feat_1d["timestamp"].iloc[splits_1d.test_targets[-1]]),
                "test_bull_pct": round(float(yd_1d[splits_1d.test_targets].mean() * 100.0), 2),
            },
        },
        "exp1_1h_classical": classical_1h,
        "exp1_1h_neural": {k: strip_private(v) for k, v in exp1_agg.items()},
        "exp1_stats_vs_m1": exp1_stats,
        "latency_benchmark": latency_results,
        "exp2_ablation": ablation_agg,
        "exp2_lookback": lookback_results,
        "exp3_walk_forward": {
            "folds": wf_results,
            "pooled_summary": wf_summary,
            "stats_m4_vs_m1": wf_stats_m4_vs_m1,
        },
        "exp4_1d_neural": {k: strip_private(v) for k, v in exp4_agg.items()},
        "exp4_stats_m4_vs_m1": exp4_stats_m4_vs_m1,
    }

    res_dir = ROOT / "results"
    res_dir.mkdir(parents=True, exist_ok=True)
    json_path = res_dir / "experiment_results.json"
    json_path.write_text(json.dumps(output, indent=2), encoding="utf-8")

    # Summary CSV table
    rows = []
    for mname, d in classical_1h.items():
        rows.append(
            {
                "experiment": "Exp1_1H",
                "model": mname,
                "params": d["params"],
                "da_mean": d["metrics"]["directional_accuracy"],
                "da_std": 0.0,
                "f1_mean": d["metrics"]["macro_f1"],
                "auc_mean": d["metrics"]["roc_auc"],
                "sharpe_mean": d["backtest"]["sharpe_ratio"],
                "ret_pct_mean": d["backtest"]["cum_return_pct"],
                "mdd_pct_mean": d["backtest"]["max_drawdown_pct"],
            }
        )
    for mname, d in exp1_agg.items():
        ms = d["metrics_summary"]
        bs = d["backtest_summary"]
        rows.append(
            {
                "experiment": "Exp1_1H",
                "model": mname,
                "params": d["params"],
                "da_mean": ms["directional_accuracy"]["mean"],
                "da_std": ms["directional_accuracy"]["std"],
                "f1_mean": ms["macro_f1"]["mean"],
                "auc_mean": ms["roc_auc"]["mean"],
                "sharpe_mean": bs["sharpe_ratio"]["mean"],
                "ret_pct_mean": bs["cum_return_pct"]["mean"],
                "mdd_pct_mean": bs["max_drawdown_pct"]["mean"],
            }
        )
    for mname, d in exp4_agg.items():
        ms = d["metrics_summary"]
        bs = d["backtest_summary"]
        rows.append(
            {
                "experiment": "Exp4_1D",
                "model": mname,
                "params": d["params"],
                "da_mean": ms["directional_accuracy"]["mean"],
                "da_std": ms["directional_accuracy"]["std"],
                "f1_mean": ms["macro_f1"]["mean"],
                "auc_mean": ms["roc_auc"]["mean"],
                "sharpe_mean": bs["sharpe_ratio"]["mean"],
                "ret_pct_mean": bs["cum_return_pct"]["mean"],
                "mdd_pct_mean": bs["max_drawdown_pct"]["mean"],
            }
        )
    csv_path = res_dir / "summary_tables.csv"
    pd.DataFrame(rows).to_csv(csv_path, index=False)
    print(f"\nSaved {json_path} and {csv_path} in {total_runtime}s")


if __name__ == "__main__":
    main()

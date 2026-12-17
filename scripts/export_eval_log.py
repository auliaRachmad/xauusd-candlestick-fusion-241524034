"""
Exports complete, reproducible human-readable evaluation logs from
experiment_results.json, data_metadata.json, pytest_leakage.log, and SHA256SUMS.txt
into project_xauusd/logs/evaluation_log.md.
"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _fmt_mean_sd(summary: dict, key: str, digits: int = 2) -> str:
    d = summary[key]
    return f"{d['mean']:.{digits}f} +/- {d['std']:.{digits}f}"


def build_evaluation_log() -> Path:
    meta = json.loads((ROOT / "data" / "data_metadata.json").read_text(encoding="utf-8"))
    exp = json.loads((ROOT / "results" / "experiment_results.json").read_text(encoding="utf-8"))
    pytest_log = (ROOT / "logs" / "pytest_leakage.log").read_text(encoding="utf-8").strip()
    sha_txt = (ROOT / "SHA256SUMS.txt").read_text(encoding="utf-8").strip()
    try:
        git_hash = subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], cwd=str(ROOT), text=True).strip()
    except Exception:
        git_hash = "HEAD"

    env = exp["environment"]
    sp1h = exp["splits_info"]["1h"]
    sp1d = exp["splits_info"]["1d"]
    m1h = meta["datasets"]["xauusd_1h"]
    m1d = meta["datasets"]["xauusd_1d"]

    lines: list[str] = []
    lines.append("# Evaluation & Audit Log — XAU/USD Candlestick-LSTM Comparative Benchmark")
    lines.append("")
    lines.append("- **Peneliti / NIM:** Aulia Rachmad Adiwinarta (`241524034`)")
    lines.append("- **Mata Kuliah:** 25TI3102 Metodologi Penelitian — D4 Teknik Informatika, JTK POLBAN")
    lines.append(f"- **Git Revision (pra-komit log):** `{git_hash}`")
    lines.append(f"- **Dataset Fetched At (UTC):** `{meta['fetched_at_utc']}` (`{meta['source']}`)")
    lines.append(
        f"- **Runtime Environment:** Python `{env['python']}` | PyTorch `{env['torch']}` | "
        f"Device `{env['device']}` (`{env['gpu_name']}`) | Seeds `{env['seeds_5']}` (WF/LB: `{env['seeds_3']}`) | "
        f"Spread Cost `{env['cost_bps']} bps` | Runtime `{env['total_runtime_s']} s`"
    )
    lines.append("")

    lines.append("## 1. Dataset Metadata & Chronological Splits (Embargo Gap L=24)")
    lines.append("")
    lines.append("| Timeframe | Clean Bars | Effective Bars | Train | Val | Test | Test Bullish (%) | Range Test (UTC) |")
    lines.append("| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |")
    lines.append(
        f"| `1H` | {m1h['clean_rows']:,} | {sp1h['feat_rows']:,} | {sp1h['train_n']:,} | {sp1h['val_n']:,} | "
        f"{sp1h['test_n']:,} | {sp1h['test_bull_pct']:.2f}% | `{sp1h['test_start'][:16]}` .. `{sp1h['test_end'][:16]}` |"
    )
    lines.append(
        f"| `1D` | {m1d['clean_rows']:,} | {sp1d['feat_rows']:,} | {sp1d['train_n']:,} | {sp1d['val_n']:,} | "
        f"{sp1d['test_n']:,} | {sp1d['test_bull_pct']:.2f}% | `{sp1d['test_start'][:10]}` .. `{sp1d['test_end'][:10]}` |"
    )
    lines.append("")

    lines.append("## 2. Experiment 1 — Primary Apple-to-Apple Benchmark (`1H`, `r=5` seeds, `2.5 bps` Spread)")
    lines.append("")
    lines.append("| Model | Params | DA (%) | Macro-F1 (%) | ROC-AUC | Sharpe (Net) | Net Return (%) | Max DD (%) |")
    lines.append("| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
    cl1 = exp["exp1_1h_classical"]
    for mk in ("M0a_Persistence", "M0b_LogisticReg"):
        d = cl1[mk]
        lines.append(
            f"| `{mk}` | {d['params']} | {d['metrics']['directional_accuracy']:.2f} | {d['metrics']['macro_f1']:.2f} | "
            f"{d['metrics']['roc_auc']:.4f} | {d['backtest']['sharpe_ratio']:.2f} | {d['backtest']['cum_return_pct']:+.2f}% | "
            f"{d['backtest']['max_drawdown_pct']:.2f}% |"
        )
    ne1 = exp["exp1_1h_neural"]
    for mk in ("M1_BaselineLSTM", "M2_Conv1DLSTM", "M3_CandlestickCNN2D", "M4_CandleFusionNet"):
        d = ne1[mk]
        lines.append(
            f"| `{mk}` | {d['params']:,} | {_fmt_mean_sd(d['metrics_summary'], 'directional_accuracy')} | "
            f"{_fmt_mean_sd(d['metrics_summary'], 'macro_f1')} | {_fmt_mean_sd(d['metrics_summary'], 'roc_auc', 4)} | "
            f"{_fmt_mean_sd(d['backtest_summary'], 'sharpe_ratio')} | "
            f"{d['backtest_summary']['cum_return_pct']['mean']:+.2f}% +/- {d['backtest_summary']['cum_return_pct']['std']:.2f}% | "
            f"{d['backtest_summary']['max_drawdown_pct']['mean']:.2f}% |"
        )
    bh1 = ne1["M1_BaselineLSTM"]
    lines.append(f"| `Buy & Hold (1H Test Ref.)` | - | - | - | - | {bh1['buy_hold_sharpe']:.2f} | {bh1['buy_hold_return_pct']:+.2f}% | {bh1['buy_hold_max_dd_pct']:.2f}% |")
    lines.append("")

    lines.append("### 2.1 Per-Seed Breakdown (`1H`)")
    lines.append("")
    lines.append("| Model | Seed | Best Epoch | DA (%) | Macro-F1 (%) | ROC-AUC | tau | Trades | Sharpe | Net Return (%) |")
    lines.append("| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
    for mk in ("M1_BaselineLSTM", "M2_Conv1DLSTM", "M3_CandlestickCNN2D", "M4_CandleFusionNet"):
        for r in ne1[mk]["raw_seeds"]:
            m, b = r["metrics"], r["backtest"]
            lines.append(
                f"| `{mk}` | {r['seed']} | {r['best_epoch']} | {m['directional_accuracy']:.2f} | {m['macro_f1']:.2f} | "
                f"{m['roc_auc']:.5f} | {b['tau']:.2f} | {b['total_trades']} | {b['sharpe_ratio']:.3f} | {b['cum_return_pct']:+.3f}% |"
            )
    lines.append("")

    lines.append("### 2.2 Statistical Significance Tests vs `M1_BaselineLSTM` (`1H`, alpha=0.05)")
    lines.append("")
    lines.append("| Comparison | Metric | Mean Diff | Paired t (p-val) | Wilcoxon (p-val) | McNemar Ensemble (p-val) |")
    lines.append("| :--- | :--- | ---: | ---: | ---: | ---: |")
    for ck, cd in exp["exp1_stats_vs_m1"].items():
        mc = cd["mcnemar_ensemble"]
        for metric in ("roc_auc", "macro_f1", "directional_accuracy"):
            st = cd[metric]
            mc_str = f"chi2={mc['chi2']:.3f} (p={mc['p_value']:.4f})" if metric == "roc_auc" else "-"
            lines.append(
                f"| `{ck}` | `{metric}` | {st['mean_diff']:+.5f} | {st['t_stat']:.4f} (`p={st['t_pvalue']:.4f}`) | "
                f"{st['wilcoxon_pvalue']:.4f} | {mc_str} |"
            )
    lines.append("")

    lines.append("## 3. Experiment 2 — Ablation & Lookback Sensitivity (`1H`)")
    lines.append("")
    lines.append("| Variant / Lookback | DA (%) | Macro-F1 (%) | ROC-AUC | Sharpe | Net Return (%) |")
    lines.append("| :--- | ---: | ---: | ---: | ---: | ---: |")
    for ak, ad in exp["exp2_ablation"].items():
        lines.append(
            f"| Ablation `{ak}` (L=24) | {_fmt_mean_sd(ad['metrics_summary'], 'directional_accuracy')} | "
            f"{_fmt_mean_sd(ad['metrics_summary'], 'macro_f1')} | {_fmt_mean_sd(ad['metrics_summary'], 'roc_auc', 4)} | "
            f"{ad['backtest_summary']['sharpe_ratio']['mean']:.2f} | {ad['backtest_summary']['cum_return_pct']['mean']:+.2f}% |"
        )
    for lb_k, lb_d in exp["exp2_lookback"].items():
        for mk, md in lb_d.items():
            lines.append(
                f"| Lookback L={lb_k} `{mk}` | {_fmt_mean_sd(md['metrics_summary'], 'directional_accuracy')} | "
                f"{_fmt_mean_sd(md['metrics_summary'], 'macro_f1')} | {_fmt_mean_sd(md['metrics_summary'], 'roc_auc', 4)} | "
                f"{md['backtest_summary']['sharpe_ratio']['mean']:.2f} | {md['backtest_summary']['cum_return_pct']['mean']:+.2f}% |"
            )
    lines.append("")

    lines.append("## 4. Experiment 3 — Chronological 3-Fold Walk-Forward (`1H`, `n=3` seeds/fold)")
    lines.append("")
    lines.append("| Model | Fold 1 AUC | Fold 2 AUC | Fold 3 AUC | Pooled AUC (Mean +/- SD) | Pooled F1 (%) | Pooled Sharpe |")
    lines.append("| :--- | ---: | ---: | ---: | ---: | ---: | ---: |")
    wf = exp["exp3_walk_forward"]
    for mk in ("M1_BaselineLSTM", "M2_Conv1DLSTM", "M3_CandlestickCNN2D", "M4_CandleFusionNet"):
        fl = wf["folds"][mk]
        ps = wf["pooled_summary"][mk]
        lines.append(
            f"| `{mk}` | {fl[0]['metrics_summary']['roc_auc']['mean']:.4f} | {fl[1]['metrics_summary']['roc_auc']['mean']:.4f} | "
            f"{fl[2]['metrics_summary']['roc_auc']['mean']:.4f} | {ps['roc_auc']['mean']:.4f} +/- {ps['roc_auc']['std']:.4f} | "
            f"{ps['macro_f1']['mean']:.2f}% | {ps['sharpe_ratio']['mean']:.2f} |"
        )
    lines.append("")

    lines.append("## 5. Experiment 4 — Cross-Timeframe Generalization (`1D`, `r=5` seeds, `2.5 bps` Spread)")
    lines.append("")
    lines.append("| Model | DA (%) | Macro-F1 (%) | ROC-AUC | Sharpe (Net) | Net Return (%) | Max DD (%) |")
    lines.append("| :--- | ---: | ---: | ---: | ---: | ---: | ---: |")
    ne4 = exp["exp4_1d_neural"]
    for mk in ("M1_BaselineLSTM", "M2_Conv1DLSTM", "M3_CandlestickCNN2D", "M4_CandleFusionNet"):
        d = ne4[mk]
        lines.append(
            f"| `{mk}` | {_fmt_mean_sd(d['metrics_summary'], 'directional_accuracy')} | "
            f"{_fmt_mean_sd(d['metrics_summary'], 'macro_f1')} | {_fmt_mean_sd(d['metrics_summary'], 'roc_auc', 4)} | "
            f"{_fmt_mean_sd(d['backtest_summary'], 'sharpe_ratio')} | "
            f"{d['backtest_summary']['cum_return_pct']['mean']:+.2f}% +/- {d['backtest_summary']['cum_return_pct']['std']:.2f}% | "
            f"{d['backtest_summary']['max_drawdown_pct']['mean']:.2f}% |"
        )
    bh4 = ne4["M1_BaselineLSTM"]
    lines.append(f"| `Buy & Hold (1D Test Ref.)` | - | - | - | {bh4['buy_hold_sharpe']:.2f} | {bh4['buy_hold_return_pct']:+.2f}% | {bh4['buy_hold_max_dd_pct']:.2f}% |")
    lines.append("")

    lines.append("## 6. Inference Latency Benchmark (GPU CUDA Sync, 800 Samples)")
    lines.append("")
    lines.append("| Model | Single Mean (ms) | Single Median (ms) | Single P95 (ms) | Batch-32 Throughput (candles/s) |")
    lines.append("| :--- | ---: | ---: | ---: | ---: |")
    for mk, ld in exp["latency_benchmark"].items():
        lines.append(
            f"| `{mk}` | {ld['single_mean_ms']:.3f} | {ld['single_median_ms']:.3f} | "
            f"{ld['single_p95_ms']:.3f} | {ld['batch32_throughput_cps']:.1f} |"
        )
    lines.append("")

    lines.append("## 7. Data Leakage Unit Test Audit (`pytest -v tests/test_leakage.py`)")
    lines.append("")
    lines.append("```text")
    lines.append(pytest_log)
    lines.append("```")
    lines.append("")

    lines.append("## 8. Baseline Artifact Checksums (`SHA256SUMS.txt` extract)")
    lines.append("")
    lines.append("```text")
    lines.append(sha_txt)
    lines.append("```")

    out = ROOT / "logs" / "evaluation_log.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out


if __name__ == "__main__":
    p = build_evaluation_log()
    print("Exported:", p, "| bytes:", p.stat().st_size)

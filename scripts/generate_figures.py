"""
Generates 6 publication-quality (300 DPI) academic figures in results/figures/
directly from real datasets and measured experiment_results.json.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.candle_renderer import render_candlestick_window
from src.features import compute_causal_features

FIG_DIR = ROOT / "results" / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9.5,
    "axes.titlesize": 10.5,
    "axes.titleweight": "bold",
    "axes.labelsize": 9.5,
    "xtick.labelsize": 8.5,
    "ytick.labelsize": 8.5,
    "legend.fontsize": 8.2,
    "figure.dpi": 300,
    "savefig.dpi": 300,
    "savefig.bbox": "tight",
})

NAVY = "#1B365D"
BLUE = "#2B6CB0"
TEAL = "#0D9488"
AMBER = "#D97706"
CRIMSON = "#DC2626"
SLATE = "#475569"
GREEN = "#15803D"


def make_fig1_pipeline() -> None:
    fig, ax = plt.subplots(figsize=(11.5, 5.4))
    ax.set_xlim(0, 11.5)
    ax.set_ylim(0, 5.4)
    ax.axis("off")

    def draw_box(x, y, w, h, title, body, fc="#F1F5F9", ec=NAVY, title_color=NAVY):
        rect = patches.FancyBboxPatch(
            (x, y), w, h,
            boxstyle="round,pad=0.08,rounding_size=0.12",
            facecolor=fc, edgecolor=ec, linewidth=1.4,
        )
        ax.add_patch(rect)
        ax.text(x + w / 2, y + h - 0.22, title, ha="center", va="top", fontsize=9, fontweight="bold", color=title_color)
        ax.text(x + w / 2, y + h / 2 - 0.14, body, ha="center", va="center", fontsize=7.8, color="#1E293B", linespacing=1.25)

    def arrow(x1, y1, x2, y2, color=NAVY):
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="-|>", color=color, lw=1.4))

    ax.text(5.75, 5.18, "Alur Eksperimen Komputasional Terkontrol & Arsitektur Dual-Stream CandleFusionNet (M4)", ha="center", va="center", fontsize=11, fontweight="bold", color=NAVY)

    # Top row: Data & Split pipeline
    draw_box(0.25, 3.65, 2.1, 1.15, "1. Akuisisi Data", "GC=F Proxy XAU/USD\n1H: 11.488 bar (2 thn)\n1D: 2.516 bar (10 thn)\nCek OHLC & UTC", fc="#EFF6FF")
    draw_box(2.75, 3.65, 2.35, 1.15, "2. Fitur Kausal (t<=t)", "10 Fitur Dasar + 6 Morfologi\nRender Candlestick 48x48 RGB\nNormalisasi per-window\nTanpa informasi masa depan", fc="#EFF6FF")
    draw_box(5.5, 3.65, 2.55, 1.15, "3. Partisi & Embargo", "Kronologis 70 / 15 / 15%\nGap Embargo L=24 bar\nScaler fit HANYA di Train\nAudit Pytest (4/4 Passed)", fc="#ECFDF5", ec=TEAL, title_color=TEAL)
    draw_box(8.45, 3.65, 2.8, 1.15, "4. Evaluasi & Statistik", "M0a/b, M1, M2, M3, M4 (r=5)\nPaired t-test, Wilcoxon, McNemar\nBacktest 2,5 bps & Latensi\nWalk-Forward 3-Fold + Uji 1D", fc="#FFF7ED", ec=AMBER, title_color="#9A3412")

    arrow(2.43, 4.22, 2.67, 4.22)
    arrow(5.18, 4.22, 5.42, 4.22)
    arrow(8.13, 4.22, 8.37, 4.22)

    # Bottom section: CandleFusionNet (M4) Architecture
    bg = patches.FancyBboxPatch((0.25, 0.25), 11.0, 2.95, boxstyle="round,pad=0.06,rounding_size=0.12", facecolor="#F8FAFC", edgecolor="#CBD5E1", linewidth=1.2, linestyle="--")
    ax.add_patch(bg)
    ax.text(5.75, 2.98, "Arsitektur Usulan M4: CandleFusionNet (Dual-Stream Gated Multimodal Fusion)", ha="center", va="center", fontsize=9.8, fontweight="bold", color=NAVY)

    # Stream A (Visual)
    draw_box(0.55, 1.75, 2.1, 0.95, "Input Visual (48x48x3)", "Jendela L=24 candlestick\n+ lintasan EMA-9 kausal", fc="#FFFFFF", ec=BLUE, title_color=BLUE)
    draw_box(3.15, 1.75, 2.5, 0.95, "Stream A: 2D-CNN", "Conv2d (3->24->48->96)\nBN + GELU + MaxPool\nAdaptiveAvgPool -> z_img (64-d)", fc="#DBEAFE", ec=BLUE, title_color=BLUE)
    arrow(2.73, 2.22, 3.07, 2.22, BLUE)

    # Stream B (Temporal)
    draw_box(0.55, 0.48, 2.1, 0.95, "Input Sekuens (L x 16)", "10 Fitur Teknikal/OHLC\n+ 6 Morfologi Candlestick", fc="#FFFFFF", ec=TEAL, title_color=TEAL)
    draw_box(3.15, 0.48, 2.5, 0.95, "Stream B: 1D-CNN-LSTM", "Multi-scale Conv1d (k=3 & k=5)\n2-Layer LSTM (hidden=64)\nLayerNorm -> z_ts (64-d)", fc="#CCFBF1", ec=TEAL, title_color=TEAL)
    arrow(2.73, 0.95, 3.07, 0.95, TEAL)

    # GMU Fusion + Head
    draw_box(6.25, 0.98, 2.35, 1.30, "Gated Multimodal Unit", "g = sigmoid(W_g [z_img || z_ts])\nz_f = g*tanh(W_v z_img) +\n      (1-g)*tanh(W_t z_ts)\n+ Residual LayerNorm", fc="#FEF3C7", ec=AMBER, title_color="#9A3412")
    arrow(5.73, 2.15, 6.17, 1.80, BLUE)
    arrow(5.73, 1.05, 6.17, 1.45, TEAL)

    draw_box(9.1, 1.08, 1.9, 1.10, "Prediksi Arah", "Linear(64,32)+GELU\nDropout(0.25)\nLinear(32,1) -> P(Up)", fc="#E0E7FF", ec=NAVY, title_color=NAVY)
    arrow(8.68, 1.63, 9.02, 1.63, NAVY)

    fig.savefig(FIG_DIR / "fig1_pipeline_architecture.png")
    plt.close(fig)


def make_fig2_candlestick_samples() -> None:
    df = pd.read_csv(ROOT / "data" / "xauusd_1h.csv")
    feat = compute_causal_features(df)
    bull_idx = feat.index[feat["y_dir"] == 1].to_numpy()
    bear_idx = feat.index[feat["y_dir"] == 0].to_numpy()

    # Pick 3 well-spaced indices from the Test region (last 15%)
    n = len(feat)
    test_start = int(n * 0.85) + 30
    bull_picks = [i for i in bull_idx if i >= test_start][::max(1, len([i for i in bull_idx if i >= test_start]) // 4)][:3]
    bear_picks = [i for i in bear_idx if i >= test_start][::max(1, len([i for i in bear_idx if i >= test_start]) // 4)][:3]

    fig, axes = plt.subplots(2, 3, figsize=(9.2, 6.0))
    for col, idx in enumerate(bull_picks):
        win = feat.loc[idx - 23 : idx, ["open", "high", "low", "close"]].to_numpy()
        ema = feat.loc[idx - 23 : idx, "ema9"].to_numpy()
        img = render_candlestick_window(win, ema, img_size=48)
        ts = str(feat.loc[idx, "timestamp"])[:16]
        ret_bps = feat.loc[idx, "y_ret"] * 1e4
        axes[0, col].imshow(img, interpolation="nearest")
        axes[0, col].set_title(f"Bullish Next (+{ret_bps:.1f} bps)\n{ts} UTC", fontsize=8.5, color=GREEN)
        axes[0, col].set_xticks([])
        axes[0, col].set_yticks([])

    for col, idx in enumerate(bear_picks):
        win = feat.loc[idx - 23 : idx, ["open", "high", "low", "close"]].to_numpy()
        ema = feat.loc[idx - 23 : idx, "ema9"].to_numpy()
        img = render_candlestick_window(win, ema, img_size=48)
        ts = str(feat.loc[idx, "timestamp"])[:16]
        ret_bps = feat.loc[idx, "y_ret"] * 1e4
        axes[1, col].imshow(img, interpolation="nearest")
        axes[1, col].set_title(f"Bearish Next ({ret_bps:.1f} bps)\n{ts} UTC", fontsize=8.5, color=CRIMSON)
        axes[1, col].set_xticks([])
        axes[1, col].set_yticks([])

    fig.suptitle("Sampel Citra Candlestick XAU/USD (48x48 RGB, Jendela L=24 Bar + EMA-9 Kausal)", fontsize=11, fontweight="bold", color=NAVY, y=0.98)
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    fig.savefig(FIG_DIR / "fig2_candlestick_samples.png")
    plt.close(fig)


def make_fig3_model_comparison(res: dict) -> None:
    models_order = [
        ("M0b_LogisticReg", "M0b\nLogReg"),
        ("M1_BaselineLSTM", "M1\nLSTM"),
        ("M2_Conv1DLSTM", "M2\n1D-CNN-LSTM"),
        ("M3_CandlestickCNN2D", "M3\n2D-CNN"),
        ("M4_CandleFusionNet", "M4\nFusionNet"),
    ]
    da_means, da_cis = [], []
    f1_means, f1_cis = [], []
    auc_means, auc_cis = [], []

    for key, _ in models_order:
        if key == "M0b_LogisticReg":
            d = res["exp1_1h_classical"][key]["metrics"]
            da_means.append(d["directional_accuracy"])
            da_cis.append(0.0)
            f1_means.append(d["macro_f1"])
            f1_cis.append(0.0)
            auc_means.append(d["roc_auc"] * 100.0)
            auc_cis.append(0.0)
        else:
            ms = res["exp1_1h_neural"][key]["metrics_summary"]
            da_means.append(ms["directional_accuracy"]["mean"])
            da_cis.append(ms["directional_accuracy"]["ci95"])
            f1_means.append(ms["macro_f1"]["mean"])
            f1_cis.append(ms["macro_f1"]["ci95"])
            auc_means.append(ms["roc_auc"]["mean"] * 100.0)
            auc_cis.append(ms["roc_auc"]["ci95"] * 100.0)

    x = np.arange(len(models_order))
    w = 0.25

    fig, ax = plt.subplots(figsize=(9.5, 4.6))
    b1 = ax.bar(x - w, da_means, width=w, yerr=da_cis, capsize=3, label="Directional Accuracy (%)", color=BLUE, alpha=0.9)
    b2 = ax.bar(x, f1_means, width=w, yerr=f1_cis, capsize=3, label="Macro F1-Score (%)", color=TEAL, alpha=0.9)
    b3 = ax.bar(x + w, auc_means, width=w, yerr=auc_cis, capsize=3, label="ROC-AUC (x100 %)", color=AMBER, alpha=0.9)

    ax.axhline(50.0, color=CRIMSON, linestyle="--", linewidth=1.0, alpha=0.7, label="Random Baseline (50%)")
    all_vals = da_means + f1_means + auc_means
    ymin = max(35.0, min(all_vals) - 4.0)
    ymax = min(75.0, max(all_vals) + 6.5)
    ax.set_ylim(ymin, ymax)
    ax.set_xticks(x)
    ax.set_xticklabels([lbl for _, lbl in models_order])
    ax.set_ylabel("Skor Evaluasi (%)")
    ax.set_title("Perbandingan Performa Apple-to-Apple pada Test Set 1H XAU/USD (Mean +/- 95% CI, r=5)")
    ax.grid(axis="y", linestyle=":", alpha=0.5)
    ax.legend(loc="upper left", ncol=2, frameon=True)

    for bars, cis in ((b1, da_cis), (b2, f1_cis), (b3, auc_cis)):
        for bar, ci in zip(bars, cis):
            h = bar.get_height()
            ax.text(bar.get_x() + bar.get_width() / 2, h + ci + 0.45, f"{h:.2f}", ha="center", va="bottom", fontsize=7.2, rotation=90)

    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig3_model_comparison.png")
    plt.close(fig)


def make_fig4_equity_curve(res: dict) -> None:
    neural = res["exp1_1h_neural"]
    bh = np.asarray(neural["M1_BaselineLSTM"]["buy_hold_curve"]) * 100.0
    x = np.arange(len(bh))

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(9.6, 6.2), sharex=True, gridspec_kw={"height_ratios": [2.2, 1.0]})

    styles = [
        ("M1_BaselineLSTM", "M1: Baseline LSTM", SLATE, "--"),
        ("M2_Conv1DLSTM", "M2: 1D-CNN-LSTM", BLUE, "-."),
        ("M3_CandlestickCNN2D", "M3: 2D-CNN Candlestick", AMBER, ":"),
        ("M4_CandleFusionNet", "M4: CandleFusionNet (Usulan)", TEAL, "-"),
    ]

    ax1.plot(x, bh, color="#94A3B8", linewidth=1.3, label=f"Buy & Hold XAU/USD ({bh[-1]-100:.2f}%)")
    for key, label, col, ls in styles:
        eq = np.asarray(neural[key]["rep_equity_curve"]) * 100.0
        rep_seed = neural[key]["rep_seed"]
        rmax = np.maximum.accumulate(np.concatenate([[100.0], eq]))[1:]
        dd = (eq - rmax) / rmax * 100.0
        lw = 2.0 if key == "M4_CandleFusionNet" else 1.35
        ax1.plot(x, eq, color=col, linestyle=ls, linewidth=lw, label=f"{label} [seed {rep_seed}] ({eq[-1]-100:.2f}%)")
        ax2.plot(x, dd, color=col, linestyle=ls, linewidth=lw * 0.9)

    ax1.axhline(100.0, color="black", linewidth=0.7, alpha=0.4)
    ax1.set_ylabel("Nilai Ekuitas (Awal = 100)")
    ax1.set_title("Kurva Ekuitas & Drawdown (Seed Median-AUC, Test Set 1H XAU/USD, Biaya 2,5 bps)")
    ax1.grid(True, linestyle=":", alpha=0.5)
    ax1.legend(loc="upper left", frameon=True)

    ax2.set_ylabel("Drawdown (%)")
    ax2.set_xlabel("Indeks Bar Test Set (1H XAU/USD)")
    ax2.grid(True, linestyle=":", alpha=0.5)

    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig4_equity_curve.png")
    plt.close(fig)


def make_fig5_latency_tradeoff(res: dict) -> None:
    neural = res["exp1_1h_neural"]
    lat = res["latency_benchmark"]
    items = [
        ("M1_BaselineLSTM", "M1 LSTM", SLATE),
        ("M2_Conv1DLSTM", "M2 1D-CNN-LSTM", BLUE),
        ("M3_CandlestickCNN2D", "M3 2D-CNN", AMBER),
        ("M4_CandleFusionNet", "M4 FusionNet", TEAL),
    ]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.2, 4.3))

    # Left: AUC vs Latency scatter
    offsets = {
        "M1_BaselineLSTM": (6, 12),
        "M2_Conv1DLSTM": (10, -14),
        "M3_CandlestickCNN2D": (12, -8),
        "M4_CandleFusionNet": (-58, 15),
    }
    for key, lbl, col in items:
        auc = neural[key]["metrics_summary"]["roc_auc"]["mean"]
        ms = lat[key]["single_mean_ms"]
        params_k = neural[key]["params"] / 1000.0
        ax1.scatter(ms, auc, s=params_k * 2.2, color=col, alpha=0.88, edgecolors="black", linewidth=0.8)
        ax1.annotate(f"{lbl}\n({params_k:.0f}K params)", (ms, auc), textcoords="offset points", xytext=offsets[key], fontsize=8.0, color=col, fontweight="bold")

    ax1.set_xlim(0.3, 5.8)
    ax1.set_ylim(0.498, 0.5295)
    ax1.set_xlabel("Rata-rata Latensi Inferensi Tunggal (ms/candle)")
    ax1.set_ylabel("ROC-AUC Mean (Test Set 1H)")
    ax1.set_title("(a) Trade-off ROC-AUC vs Latensi Inferensi")
    ax1.grid(True, linestyle=":", alpha=0.5)

    # Right: Boxplot of latency samples
    data_box = [lat[k]["samples_ms"] for k, _, _ in items]
    bp = ax2.boxplot(data_box, tick_labels=[lbl for _, lbl, _ in items], patch_artist=True, showfliers=False)
    for patch, (_, _, col) in zip(bp["boxes"], items):
        patch.set_facecolor(col)
        patch.set_alpha(0.65)
    ax2.set_ylabel("Latensi Inferensi Tunggal (ms)")
    ax2.set_title("(b) Distribusi Latensi Inferensi per Candle")
    ax2.grid(axis="y", linestyle=":", alpha=0.5)

    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig5_latency_tradeoff.png")
    plt.close(fig)


def make_fig6_ablation_walkforward(res: dict) -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.4, 4.4))

    # Left: Ablation M4
    ab = res["exp2_ablation"]
    ab_keys = [
        ("M4_Full", "M4-Full\n(GMU+Morph+2D)"),
        ("M4_NoMorph", "M4-NoMorph\n(Tanpa Morfologi)"),
        ("M4_Concat", "M4-Concat\n(Tanpa Gate GMU)"),
    ]
    aucs = [ab[k]["metrics_summary"]["roc_auc"]["mean"] for k, _ in ab_keys]
    cis = [ab[k]["metrics_summary"]["roc_auc"]["ci95"] for k, _ in ab_keys]
    f1s = [ab[k]["metrics_summary"]["macro_f1"]["mean"] / 100.0 for k, _ in ab_keys]

    x = np.arange(len(ab_keys))
    w = 0.34
    ax1.bar(x - w / 2, aucs, width=w, yerr=cis, capsize=3, color=TEAL, label="ROC-AUC")
    ax1.bar(x + w / 2, f1s, width=w, color=BLUE, alpha=0.85, label="Macro-F1 / 100")
    ax1.axhline(0.5, color=CRIMSON, linestyle="--", linewidth=0.9, alpha=0.7)
    ax1.set_ylim(min(min(aucs), min(f1s)) - 0.04, max(max(aucs), max(f1s)) + 0.05)
    ax1.set_xticks(x)
    ax1.set_xticklabels([lbl for _, lbl in ab_keys], fontsize=8.0)
    ax1.set_ylabel("Skor (0 - 1)")
    ax1.set_title("(a) Studi Ablasi Arsitektur CandleFusionNet (1H)")
    ax1.legend(loc="upper right", frameon=True)
    ax1.grid(axis="y", linestyle=":", alpha=0.5)

    # Right: Walk-Forward 3-Fold stability
    wf = res["exp3_walk_forward"]["folds"]
    folds = [1, 2, 3]
    for key, lbl, col, marker in [
        ("M1_BaselineLSTM", "M1: Baseline LSTM", SLATE, "o"),
        ("M2_Conv1DLSTM", "M2: 1D-CNN-LSTM", BLUE, "s"),
        ("M3_CandlestickCNN2D", "M3: 2D-CNN", AMBER, "^"),
        ("M4_CandleFusionNet", "M4: CandleFusionNet", TEAL, "D"),
    ]:
        vals = [f["metrics_summary"]["roc_auc"]["mean"] for f in wf[key]]
        ax2.plot(folds, vals, marker=marker, linewidth=1.8 if key == "M4_CandleFusionNet" else 1.2, color=col, label=lbl)

    ax2.axhline(0.5, color=CRIMSON, linestyle="--", linewidth=0.9, alpha=0.7)
    ax2.set_xticks(folds)
    ax2.set_xticklabels(["Fold 1\n(45/10/15%)", "Fold 2\n(60/10/15%)", "Fold 3\n(70/15/15%)"])
    ax2.set_ylabel("ROC-AUC Mean (r=3/fold)")
    ax2.set_title("(b) Stabilitas Walk-Forward 3-Fold Kronologis (1H)")
    ax2.grid(True, linestyle=":", alpha=0.5)
    ax2.legend(loc="best", frameon=True)

    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig6_ablation_walkforward.png")
    plt.close(fig)


def main() -> None:
    res_path = ROOT / "results" / "experiment_results.json"
    res = json.loads(res_path.read_text(encoding="utf-8"))
    make_fig1_pipeline()
    make_fig2_candlestick_samples()
    make_fig3_model_comparison(res)
    make_fig4_equity_curve(res)
    make_fig5_latency_tradeoff(res)
    make_fig6_ablation_walkforward(res)
    print("Generated all 6 figures in:", FIG_DIR)


if __name__ == "__main__":
    main()

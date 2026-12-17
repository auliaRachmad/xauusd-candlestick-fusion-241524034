# Evaluation & Audit Log — XAU/USD Candlestick-LSTM Comparative Benchmark

- **Peneliti / NIM:** Aulia Rachmad Adiwinarta (`241524034`)
- **Mata Kuliah:** 25TI3102 Metodologi Penelitian — D4 Teknik Informatika, JTK POLBAN
- **Git Revision (pra-komit log):** `4464b5c`
- **Dataset Fetched At (UTC):** `2026-12-12T18:54:56.197420+00:00` (`Yahoo Finance Public Chart API (https://query1.finance.yahoo.com/v8/finance/chart/GC=F)`)
- **Runtime Environment:** Python `3.11.9` | PyTorch `2.6.0+cu124` | Device `cuda` (`NVIDIA GeForce RTX 4050 Laptop GPU`) | Seeds `[42, 102, 202, 302, 402]` (WF/LB: `[42, 102, 202]`) | Spread Cost `2.5 bps` | Runtime `1551.18 s`

## 1. Dataset Metadata & Chronological Splits (Embargo Gap L=24)

| Timeframe | Clean Bars | Effective Bars | Train | Val | Test | Test Bullish (%) | Range Test (UTC) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| `1H` | 11,488 | 11,461 | 8,000 | 1,695 | 1,695 | 46.55% | `2026-08-27 15:00` .. `2026-12-11 20:00` |
| `1D` | 2,516 | 2,489 | 1,719 | 350 | 349 | 53.01% | `2025-07-24` .. `2026-12-10` |

## 2. Experiment 1 — Primary Apple-to-Apple Benchmark (`1H`, `r=5` seeds, `2.5 bps` Spread)

| Model | Params | DA (%) | Macro-F1 (%) | ROC-AUC | Sharpe (Net) | Net Return (%) | Max DD (%) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `M0a_Persistence` | 0 | 49.26 | 49.02 | 0.4902 | -5.28 | -31.51% | -33.63% |
| `M0b_LogisticReg` | 71 | 52.27 | 50.87 | 0.5041 | -1.74 | -4.50% | -6.82% |
| `M1_BaselineLSTM` | 54,977 | 53.47 +/- 0.09 | 36.32 +/- 1.62 | 0.5014 +/- 0.0172 | 2.99 +/- 0.34 | +22.30% +/- 5.64% | -8.35% |
| `M2_Conv1DLSTM` | 73,089 | 53.57 +/- 0.15 | 36.01 +/- 1.96 | 0.5005 +/- 0.0213 | 1.21 +/- 2.14 | +10.67% +/- 12.27% | -6.57% |
| `M3_CandlestickCNN2D` | 61,441 | 53.59 +/- 0.32 | 35.44 +/- 1.36 | 0.5262 +/- 0.0123 | 3.17 +/- 0.48 | +23.86% +/- 3.25% | -10.33% |
| `M4_CandleFusionNet` | 149,121 | 53.26 +/- 0.16 | 39.22 +/- 4.56 | 0.5032 +/- 0.0126 | 1.49 +/- 2.79 | +11.02% +/- 14.21% | -8.50% |
| `Buy & Hold (1H Test Ref.)` | - | - | - | - | -3.07 | -19.74% | -25.63% |

### 2.1 Per-Seed Breakdown (`1H`)

| Model | Seed | Best Epoch | DA (%) | Macro-F1 (%) | ROC-AUC | tau | Trades | Sharpe | Net Return (%) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `M1_BaselineLSTM` | 42 | 1 | 53.39 | 35.92 | 0.48621 | 0.03 | 122 | 2.445 | +12.447% |
| `M1_BaselineLSTM` | 102 | 1 | 53.45 | 34.83 | 0.50817 | 0.01 | 21 | 2.931 | +23.173% |
| `M1_BaselineLSTM` | 202 | 2 | 53.45 | 38.39 | 0.48009 | 0.00 | 17 | 3.279 | +26.430% |
| `M1_BaselineLSTM` | 302 | 3 | 53.63 | 37.60 | 0.51624 | 0.00 | 33 | 3.021 | +24.131% |
| `M1_BaselineLSTM` | 402 | 4 | 53.45 | 34.83 | 0.51652 | 0.01 | 37 | 3.275 | +25.296% |
| `M2_Conv1DLSTM` | 42 | 1 | 53.63 | 39.41 | 0.47492 | 0.03 | 170 | 1.605 | +8.340% |
| `M2_Conv1DLSTM` | 102 | 1 | 53.45 | 34.83 | 0.49940 | 0.02 | 117 | 3.364 | +24.856% |
| `M2_Conv1DLSTM` | 202 | 2 | 53.81 | 36.00 | 0.48492 | 0.04 | 26 | -1.597 | -1.248% |
| `M2_Conv1DLSTM` | 302 | 3 | 53.45 | 34.83 | 0.51815 | 0.02 | 52 | -0.353 | -0.536% |
| `M2_Conv1DLSTM` | 402 | 1 | 53.51 | 34.97 | 0.52515 | 0.01 | 83 | 3.016 | +21.960% |
| `M3_CandlestickCNN2D` | 42 | 1 | 53.45 | 34.83 | 0.50865 | 0.03 | 35 | 3.178 | +24.728% |
| `M3_CandlestickCNN2D` | 102 | 1 | 53.45 | 34.83 | 0.52742 | 0.02 | 61 | 2.519 | +19.016% |
| `M3_CandlestickCNN2D` | 202 | 2 | 53.45 | 34.83 | 0.52530 | 0.01 | 29 | 2.889 | +22.413% |
| `M3_CandlestickCNN2D` | 302 | 7 | 54.16 | 37.87 | 0.52643 | 0.01 | 103 | 3.611 | +27.422% |
| `M3_CandlestickCNN2D` | 402 | 1 | 53.45 | 34.83 | 0.54345 | 0.02 | 97 | 3.636 | +25.698% |
| `M4_CandleFusionNet` | 42 | 1 | 53.27 | 38.21 | 0.49339 | 0.03 | 128 | 3.204 | +19.189% |
| `M4_CandleFusionNet` | 102 | 1 | 53.10 | 35.35 | 0.51412 | 0.01 | 95 | 2.193 | +14.375% |
| `M4_CandleFusionNet` | 202 | 2 | 53.45 | 34.83 | 0.48934 | 0.03 | 113 | 3.963 | +25.835% |
| `M4_CandleFusionNet` | 302 | 5 | 53.10 | 45.47 | 0.51805 | 0.01 | 195 | 1.204 | +6.913% |
| `M4_CandleFusionNet` | 402 | 8 | 53.39 | 42.23 | 0.50092 | 0.03 | 253 | -3.138 | -11.195% |

### 2.2 Statistical Significance Tests vs `M1_BaselineLSTM` (`1H`, alpha=0.05)

| Comparison | Metric | Mean Diff | Paired t (p-val) | Wilcoxon (p-val) | McNemar Ensemble (p-val) |
| :--- | :--- | ---: | ---: | ---: | ---: |
| `M2_Conv1DLSTM_vs_M1` | `roc_auc` | -0.00094 | -0.2416 (`p=0.8210`) | 0.8125 | chi2=0.000 (p=1.0000) |
| `M2_Conv1DLSTM_vs_M1` | `macro_f1` | -0.30626 | -0.2733 (`p=0.7982`) | 1.0000 | - |
| `M2_Conv1DLSTM_vs_M1` | `directional_accuracy` | +0.09440 | 1.0201 (`p=0.3653`) | 0.3750 | - |
| `M3_CandlestickCNN2D_vs_M1` | `roc_auc` | +0.02480 | 4.2825 (`p=0.0128`) | 0.0625 | chi2=0.000 (p=1.0000) |
| `M3_CandlestickCNN2D_vs_M1` | `macro_f1` | -0.87792 | -1.2366 (`p=0.2839`) | 0.5000 | - |
| `M3_CandlestickCNN2D_vs_M1` | `directional_accuracy` | +0.11800 | 1.1359 (`p=0.3194`) | 0.5000 | - |
| `M4_CandleFusionNet_vs_M1` | `roc_auc` | +0.00172 | 0.3821 (`p=0.7218`) | 0.6250 | chi2=0.000 (p=1.0000) |
| `M4_CandleFusionNet_vs_M1` | `macro_f1` | +2.90162 | 1.3480 (`p=0.2489`) | 0.3125 | - |
| `M4_CandleFusionNet_vs_M1` | `directional_accuracy` | -0.21240 | -2.1287 (`p=0.1004`) | 0.1250 | - |

## 3. Experiment 2 — Ablation & Lookback Sensitivity (`1H`)

| Variant / Lookback | DA (%) | Macro-F1 (%) | ROC-AUC | Sharpe | Net Return (%) |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Ablation `M4_Full` (L=24) | 53.26 +/- 0.16 | 39.22 +/- 4.56 | 0.5032 +/- 0.0126 | 1.49 | +11.02% |
| Ablation `M4_NoMorph` (L=24) | 53.42 +/- 0.59 | 41.00 +/- 3.35 | 0.5040 +/- 0.0127 | 1.06 | +7.75% |
| Ablation `M4_Concat` (L=24) | 53.05 +/- 0.96 | 37.65 +/- 5.89 | 0.5060 +/- 0.0142 | 1.13 | +9.51% |
| Lookback L=12 `M1_BaselineLSTM` | 53.41 +/- 0.12 | 39.15 +/- 3.85 | 0.5208 +/- 0.0034 | 1.82 | +15.52% |
| Lookback L=12 `M4_CandleFusionNet` | 53.00 +/- 0.67 | 43.96 +/- 8.30 | 0.5102 +/- 0.0135 | 1.72 | +11.47% |
| Lookback L=24 `M1_BaselineLSTM` | 53.43 +/- 0.03 | 36.38 +/- 1.82 | 0.4915 +/- 0.0148 | 2.88 | +20.68% |
| Lookback L=24 `M4_CandleFusionNet` | 53.27 +/- 0.18 | 36.13 +/- 1.82 | 0.4989 +/- 0.0133 | 3.12 | +19.80% |
| Lookback L=48 `M1_BaselineLSTM` | 53.04 +/- 0.31 | 39.14 +/- 3.59 | 0.4969 +/- 0.0074 | 1.77 | +9.07% |
| Lookback L=48 `M4_CandleFusionNet` | 53.28 +/- 0.42 | 37.63 +/- 3.88 | 0.5105 +/- 0.0020 | -0.24 | +0.71% |

## 4. Experiment 3 — Chronological 3-Fold Walk-Forward (`1H`, `n=3` seeds/fold)

| Model | Fold 1 AUC | Fold 2 AUC | Fold 3 AUC | Pooled AUC (Mean +/- SD) | Pooled F1 (%) | Pooled Sharpe |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `M1_BaselineLSTM` | 0.5084 | 0.5115 | 0.4915 | 0.5038 +/- 0.0128 | 41.46% | 0.80 |
| `M2_Conv1DLSTM` | 0.5051 | 0.5111 | 0.4864 | 0.5009 +/- 0.0130 | 41.95% | 0.32 |
| `M3_CandlestickCNN2D` | 0.4980 | 0.5055 | 0.5205 | 0.5080 +/- 0.0135 | 36.15% | 0.33 |
| `M4_CandleFusionNet` | 0.5012 | 0.5125 | 0.4989 | 0.5042 +/- 0.0099 | 41.69% | 0.83 |

## 5. Experiment 4 — Cross-Timeframe Generalization (`1D`, `r=5` seeds, `2.5 bps` Spread)

| Model | DA (%) | Macro-F1 (%) | ROC-AUC | Sharpe (Net) | Net Return (%) | Max DD (%) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `M1_BaselineLSTM` | 50.32 +/- 1.71 | 44.13 +/- 4.73 | 0.4836 +/- 0.0236 | -0.09 +/- 0.24 | -3.19% +/- 7.96% | -32.11% |
| `M2_Conv1DLSTM` | 52.38 +/- 1.08 | 48.40 +/- 4.69 | 0.5180 +/- 0.0123 | 0.62 +/- 0.48 | +23.66% +/- 20.57% | -21.14% |
| `M3_CandlestickCNN2D` | 52.89 +/- 0.26 | 34.91 +/- 0.59 | 0.4835 +/- 0.0307 | 0.33 +/- 0.55 | +6.20% +/- 10.19% | -22.04% |
| `M4_CandleFusionNet` | 50.66 +/- 1.38 | 42.38 +/- 4.17 | 0.4961 +/- 0.0043 | 0.60 +/- 0.24 | +24.58% +/- 12.58% | -31.30% |
| `Buy & Hold (1D Test Ref.)` | - | - | - | 0.27 | +10.97% | -33.90% |

## 6. Inference Latency Benchmark (GPU CUDA Sync, 800 Samples)

| Model | Single Mean (ms) | Single Median (ms) | Single P95 (ms) | Batch-32 Throughput (candles/s) |
| :--- | ---: | ---: | ---: | ---: |
| `M1_BaselineLSTM` | 0.900 | 0.560 | 2.768 | 70120.2 |
| `M2_Conv1DLSTM` | 1.846 | 1.609 | 4.027 | 24978.3 |
| `M3_CandlestickCNN2D` | 1.360 | 1.032 | 2.975 | 25481.3 |
| `M4_CandleFusionNet` | 5.016 | 4.967 | 7.467 | 8823.3 |

## 7. Data Leakage Unit Test Audit (`pytest -v tests/test_leakage.py`)

```text
============================= test session starts =============================
platform win32 -- Python 3.11.9, pytest-9.2.0, pluggy-1.7.0 -- C:\Users\Toruu\Kuliah\Semester5\Metodologi Penelitian\Praktek\project_xauusd\.venv\Scripts\python.exe
cachedir: .pytest_cache
rootdir: C:\Users\Toruu\Kuliah\Semester5\Metodologi Penelitian\Praktek\project_xauusd
collecting ... collected 4 items

tests/test_leakage.py::test_ohlc_integrity_real_datasets PASSED          [ 25%]
tests/test_leakage.py::test_chronological_embargo_no_overlap PASSED      [ 50%]
tests/test_leakage.py::test_scaler_fit_only_on_train PASSED              [ 75%]
tests/test_leakage.py::test_features_and_candlestick_image_causality PASSED [100%]

============================= 4 passed in 15.67s ==============================
```

## 8. Baseline Artifact Checksums (`SHA256SUMS.txt` extract)

```text
f07ef3199081269798ca6a707e825a9d62b79f91f14801ce303800c58dd2540b  data/xauusd_1h.csv
0babe9f6dcde0978db3723cabb365fc06037a903ed010f139f43a03c95a027ee  data/xauusd_1d.csv
49134f93cfa5a76f9a7324c534b49497ce84ae97db3a36cd87b42d2879923fdd  data/data_metadata.json
2cb00dc7f4806b327e8fdded46593f061abd9e3e071ce129dd0d6cf2665941b7  src/features.py
4f4421ece891197c86dc4a7c4907c21a88565a59d2c87b04ae11e6eebdf91da2  src/candle_renderer.py
73b79471db9d23bfd69db808df9cb6f74af3f222ab80374938619d006c99e5e1  src/dataset.py
a0222af643668b4b935338d0c1c494f9be768827a90830f429c30f69235e93bf  src/models.py
89d02ef8469ee954e86980b173d5ce9b35f98d69507dfcf268aa933b16e849ac  src/evaluate.py
52fafdc9ada82fa031803e7539c5abc0f27a709d02a01c2aaf6d26e9f893d090  src/train_experiments.py
b4310e745108ea404cf972fac75244e92a0f696dccf28ccebdef100a2159e8c3  tests/test_leakage.py
5800750fd5a1e01211126656a9cf22d321f4059be84f95f620db83f3baeae03b  results/experiment_results.json
836b2d31dc910e31ae67227c602a4f828dcca50f5e86a01a134278ead5a15d11  results/summary_tables.csv
a52fc16fd942fb3d4ac54907aad165216e34792baa0b9740940db8571cd6ed14  references.bib
a91bbf7e031b575332eca8fd787f2a45d0a4562501387050bbd9c7cb27da8e92  requirements.txt
```

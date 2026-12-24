# XAU/USD Apple-to-Apple Benchmark & Multimodal 2D-CNN Candlestick–LSTM (`CandleFusionNet`)

> **Evaluasi Komparatif Apple-to-Apple dan Arsitektur Fusi Multimodal 2D-CNN Candlestick–LSTM untuk Prediksi Arah Pergerakan Harga XAU/USD Bebas Kebocoran Data**  
> *Apple-to-Apple Comparative Evaluation and Multimodal 2D-CNN Candlestick–LSTM Fusion Architecture for Leakage-Free XAU/USD Directional Price Forecasting*

| Atribut | Detail |
| :--- | :--- |
| **Peneliti / NIM** | **Aulia Rachmad Adiwinarta** (`241524034`) |
| **Program Studi** | Sarjana Terapan (D4) Teknik Informatika — JTK POLBAN |
| **Mata Kuliah** | `25TI3102` Metodologi Penelitian (Semester 5, TA 2026/2027) |
| **Repositori GitHub** | [`auliaRachmad/xauusd-candlestick-fusion-241524034`](https://github.com/auliaRachmad/xauusd-candlestick-fusion-241524034) |
| **Lingkungan Eksekusi** | Python `3.11.9` · PyTorch `2.6.0+cu124` · NVIDIA GeForce RTX 4050 Laptop GPU |
| **Audit Kebocoran Data** | `pytest -v tests/test_leakage.py` → **4/4 PASSED** ([`logs/pytest_leakage.log`](logs/pytest_leakage.log)) |
| **Verifikasi Anti-Leakage** | [`src/dataset.py`](src/dataset.py) · [`src/features.py`](src/features.py) · [`src/candle_renderer.py`](src/candle_renderer.py) · [`src/evaluate.py`](src/evaluate.py) · [`tests/test_leakage.py`](tests/test_leakage.py) |
| **Log Evaluasi Lengkap** | [`logs/evaluation_log.md`](logs/evaluation_log.md) |
| **Lisensi** | [MIT License](LICENSE) *(data historis `GC=F` Yahoo Finance untuk riset akademik non-komersial)* |

---

## 1. Ringkasan Temuan Eksperimen (Bebas Data Leakage, `r = 5` Seed, Biaya `2,5 bps`)

Eksperimen membandingkan secara terkontrol (`apple-to-apple`, partisi kronologis `70/15/15%` + **Embargo Gap `L = 24` bar**, `StandardScaler` khusus *Train*, normalisasi citra `48×48×3` per-jendela) empat arsitektur utama dengan anggaran parameter seimbang serta dua baseline klasik pada proxy terbuka XAU/USD (**COMEX Gold Futures `GC=F`**) untuk timeframe **`1H`** (`11.488` bar bersih, Test `1.695` bar) dan **`1D`** (`2.516` bar bersih, Test `349` bar):

### Hasil Utama `1H` (Exp 1 — Test Rezim Bearish, `Buy & Hold: -19,74%`)

| Model | Params | DA (%) | Macro-F1 (%) | ROC-AUC | Net Sharpe | Net Return (%) | Max DD (%) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `M0a_Persistence` | 0 | `49,26` | `49,02` | `0,4902` | `-5,28` | `-31,51%` | `-33,63%` |
| `M0b_LogisticReg` | 71 | `52,27` | `50,87` | `0,5041` | `-1,74` | `-4,50%` | `-6,82%` |
| `M1_BaselineLSTM` | 54.977 | `53,47 ± 0,09` | `36,32 ± 1,62` | `0,5014 ± 0,0172` | `2,99` | `+22,30%` | `-8,35%` |
| `M2_Conv1DLSTM` | 73.089 | `53,57 ± 0,15` | `36,01 ± 1,96` | `0,5005 ± 0,0213` | `1,21` | `+10,67%` | `-6,57%` |
| **`M3_CandlestickCNN2D`** | 61.441 | **`53,59 ± 0,32`** | `35,44 ± 1,36` | **`0,5262 ± 0,0123`** *(p=0,0128 vs M1)* | **`3,17`** | **`+23,86%`** | `-10,33%` |
| `M4_CandleFusionNet` *(GMU)* | 149.121 | `53,26 ± 0,16` | **`39,22 ± 4,56`** | `0,5032 ± 0,0126` | `1,49` | `+11,02%` | `-8,50%` |

### Generalisasi Lintas-Timeframe `1D` (Exp 4 — Test Bullish, `Buy & Hold: +10,97%`)

| Model | Params | DA (%) | Macro-F1 (%) | ROC-AUC | Net Sharpe | Net Return (%) | Max DD (%) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `M1_BaselineLSTM` | 54.977 | `50,32 ± 1,71` | `44,13 ± 4,73` | `0,4836 ± 0,0236` | `-0,09` | `-3,19%` | `-32,11%` |
| **`M2_Conv1DLSTM`** | 73.089 | `52,38 ± 1,08` | **`48,40 ± 4,69`** | **`0,5180 ± 0,0123`** | **`0,62`** | `+23,66%` | **`-21,14%`** |
| `M3_CandlestickCNN2D` | 61.441 | `52,89 ± 0,26` | `34,91 ± 0,59` | `0,4835 ± 0,0307` | `0,33` | `+6,20%` | `-22,04%` |
| **`M4_CandleFusionNet`** *(GMU)* | 149.121 | `50,66 ± 1,38` | `42,38 ± 4,17` | `0,4961 ± 0,0043` | `0,60` | **`+24,58%`** | `-31,30%` |

---

## 2. Visualisasi Output Eksperimen (`results/figures/`)

![Pipeline & Arsitektur CandleFusionNet](results/figures/fig1_pipeline_architecture.png)
*Gambar 1: Alur eksperimen terkontrol bebas kebocoran data dan arsitektur dual-stream CandleFusionNet (M4).*

![Sampel Citra Candlestick](results/figures/fig2_candlestick_samples.png)
*Gambar 2: Sampel aktual citra candlestick 48×48 RGB (L=24 bar + EMA-9 kausal) pada Test Set 1H XAU/USD.*

![Perbandingan Performa Model 1H](results/figures/fig3_model_comparison.png)
*Gambar 3: Perbandingan Directional Accuracy, Macro-F1, dan ROC-AUC antar model pada Test Set 1H (Mean ± 95% CI, r=5).*

![Kurva Ekuitas & Drawdown](results/figures/fig4_equity_curve.png)
*Gambar 4: Kurva ekuitas dan drawdown bersih pasca-spread 2,5 bps (seed median-AUC) pada Held-Out Test Set 1H.*

![Trade-off Latensi Inferensi GPU](results/figures/fig5_latency_tradeoff.png)
*Gambar 5: Trade-off ROC-AUC vs latensi inferensi tunggal GPU RTX 4050 (`0,90–5,02 ms/candle`, batch-32 `8.823–70.120 cps`).*

![Ablasi & Walk-Forward 3-Fold](results/figures/fig6_ablation_walkforward.png)
*Gambar 6: Studi ablasi M4 (`Full` / `NoMorph` / `Concat`) serta stabilitas ROC-AUC pada Walk-Forward 3-Fold 1H (`M4 std = 0,0099`).*

---

## 3. Struktur Direktori Repositori (Kode, Dataset, Hasil Output, & Log)

```text
project_xauusd/
├── data/
│   ├── fetch_data.py                # Unduh & bersihkan GC=F 1H & 1D dari Yahoo Finance Chart API
│   ├── data_metadata.json           # Statistik empiris (wick 57,56%, R² ilusi 0,9996, autokorelasi)
│   ├── xauusd_1h.csv                # Dataset bersih 1H (11.488 bar UTC)
│   └── xauusd_1d.csv                # Dataset bersih 1D (2.516 bar UTC)
├── src/
│   ├── features.py                  # 10 fitur teknikal kausal + 6 morfologi candlestick
│   ├── candle_renderer.py           # Renderer jendela L bar -> citra RGB 48x48x3 per-jendela
│   ├── dataset.py                   # Split kronologis 70/15/15% + embargo L=24 + Walk-Forward 3-Fold
│   ├── models.py                    # M1 BaselineLSTM, M2 Conv1DLSTM, M3 CandlestickCNN2D, M4 CandleFusionNet
│   ├── evaluate.py                  # Metrik, Paired t-test/Wilcoxon/McNemar, backtest 2,5 bps, latensi
│   └── train_experiments.py         # Runner lengkap Exp 1–4 multi-seed di GPU/CPU
├── tests/
│   └── test_leakage.py              # 4 unit test anti-leakage (pytest)
├── results/
│   ├── experiment_results.json      # Output mentah lengkap Exp 1–4, per-seed, statistik, & latensi
│   ├── summary_tables.csv           # Tabel ringkasan CSV Exp 1 (1H) & Exp 4 (1D)
│   └── figures/                     # 6 grafik hasil eksperimen resolusi 300 DPI (fig1..fig6.png)
├── logs/
│   ├── evaluation_log.md            # Log evaluasi lengkap Exp 1–4, per-seed, latensi & checksum
│   └── pytest_leakage.log           # Output verbatim `pytest -v tests/test_leakage.py` (4/4 PASSED)
├── scripts/
│   ├── generate_figures.py          # Generator 6 grafik 300 DPI dari experiment_results.json
│   ├── export_eval_log.py           # Ekspor otomatis logs/evaluation_log.md
│   ├── docx_helpers.py              # Helper format dokumen POLBAN & 14 bibliografi terverifikasi DOI
│   ├── build_mod_1_to_10.py         # Builder Modul 01–10 (.docx)
│   ├── build_mod_11_to_15.py        # Builder Modul 11–15 (.docx) + Lampiran A–C UAS
│   ├── build_all_modules.py         # Orkestrator pembuatan seluruh 15 modul .docx
│   └── verify_docx.py               # Verifikator integritas 15 modul .docx
├── LICENSE                          # MIT License + Academic Data Notice
├── README.md                        # Dokumentasi utama repositori
├── references.bib                   # 14 referensi BibTeX terverifikasi DOI (OpenAlex API)
├── requirements.txt                 # Daftar dependensi Python tersemat versi
├── reproduce_all.ps1                # Skrip reproduksi end-to-end (PowerShell)
└── SHA256SUMS.txt                   # Sidik jari kriptografis SHA-256 dataset, kode, & output
```

---

## 4. Cara Reproduksi & Verifikasi Integritas

### Prasyarat & Instalasi
```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### Jalankan Audit Kebocoran Data (`pytest`)
```powershell
.\.venv\Scripts\python.exe -m pytest -v tests\test_leakage.py
```

### Reproduksi Penuh (Fetch → Test → Train Exp 1–4 → Figures → Build & Verify 15 DOCX)
```powershell
.\reproduce_all.ps1
```

### Verifikasi Checksum SHA-256 Artefak
```powershell
Get-Content SHA256SUMS.txt | ForEach-Object {
    $expected, $path = $_ -split '\s+', 2
    $actual = (Get-FileHash -Algorithm SHA256 $path).Hash.ToLower()
    "{0}  {1}" -f ($(if ($actual -eq $expected) { "OK" } else { "MISMATCH" }), $path)
}
```

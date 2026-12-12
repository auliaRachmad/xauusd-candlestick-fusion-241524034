# Proyek Riset XAU/USD: Apple-to-Apple Evaluation & Multimodal 2D-CNN Candlestick-LSTM

**Peneliti:** Aulia Rachmad Adiwinarta (NIM: `241524034`)  
**Mata Kuliah:** 25TI3102 Metodologi Penelitian — Program Studi Sarjana Terapan (D4) Teknik Informatika, JTK POLBAN (Semester 5 TA 2026/2027)

## Struktur Direktori
- `data/fetch_data.py`: Pengambilan & pembersihan data historis `GC=F` (proxy terbuka XAU/USD) 1H (`xauusd_1h.csv`) dan 1D (`xauusd_1d.csv`).
- `src/features.py`: Rekayasa 10 fitur teknikal/OHLC dasar + 6 fitur morfologi candlestick secara kausal ($t \le t$).
- `src/candle_renderer.py`: Renderer deterministik jendela candlestick $L=24$ ke citra $48 \times 48 \times 3$ RGB.
- `src/dataset.py`: Partisi kronologis 70/15/15% dengan *embargo gap* $L$ bar, `StandardScaler` fit-only-on-train, dan splitter *Walk-Forward* 3-Fold.
- `src/models.py`: Implementasi *apple-to-apple* `BaselineLSTM` (M1), `Conv1DLSTM` (M2), `CandlestickCNN2D` (M3), dan `CandleFusionNet` (M4).
- `src/evaluate.py`: Metrik klasifikasi, uji statistik (Paired $t$-test, Wilcoxon, McNemar), *backtest* dengan biaya transaksi 2,5 bps, dan benchmark latensi inferensi.
- `src/train_experiments.py`: Eksekusi Exp 1–4 (*multi-seed* $r=5$, ablasi, *walk-forward*, dan generalisasi lintas-*timeframe* 1D).
- `tests/test_leakage.py`: Audit otomatis kebocoran data (`pytest`).
- `scripts/generate_figures.py`: Pembuatan 6 grafik resolusi 300 DPI di `results/figures/`.
- `scripts/build_all_modules.py`: Generator otomatis seluruh 15 dokumen `.docx` pada folder `Modul 1` s.d. `Modul 15`.
- `scripts/verify_docx.py`: Verifikasi integritas 15 dokumen `.docx`.

## Reproduksi Penuh
Jalankan dari folder `project_xauusd`:
```powershell
.\reproduce_all.ps1
```
Atau jalankan audit kebocoran data saja:
```powershell
.\.venv\Scripts\python.exe -m pytest -v tests\test_leakage.py
```

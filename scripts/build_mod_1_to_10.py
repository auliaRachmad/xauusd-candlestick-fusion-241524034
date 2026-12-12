"""
Builders for Modul 01 through Modul 10 (.docx).
"""
from __future__ import annotations

from pathlib import Path

from docx_helpers import (
    RESEARCH_TITLE_EN,
    RESEARCH_TITLE_ID,
    VERIFIED_PAPERS,
    WORKSPACE,
    add_banner_title,
    add_bullets,
    add_callout,
    add_figure,
    add_h1,
    add_h2,
    add_identity_box,
    add_para,
    add_styled_table,
    create_polban_doc,
)


def build_modul_01(ctx: dict) -> Path:
    doc = create_polban_doc(header_left="Modul 01 — Eksplorasi 22 Komponen Research Canvas")
    add_banner_title(
        doc,
        "MODUL 01 — PRAKTIKUM METODOLOGI PENELITIAN (25TI3102)",
        "Eksplorasi 22 Komponen Research Canvas & Alur Riset",
        "Siklus 1: Perumusan Masalah, Kajian Literatur, dan Desain Riset",
    )
    add_identity_box(
        doc,
        "Minggu Ke-1",
        "Mahasiswa mampu memetakan alur kerja penelitian dari masalah hingga laporan menggunakan 22 komponen Research Canvas.",
        "4,00% (Quiz & Case Method)",
    )

    add_h1(doc, "1. Pemahaman Alur Logis 5 Tahapan Riset Informatika")
    add_para(
        doc,
        "Penelitian ilmiah di bidang Teknik Informatika bukanlah sekadar kegiatan membangun aplikasi atau melatih model deep learning secara coba-coba, melainkan rangkaian pembuktian logis yang bergerak sistematis melalui lima tahapan berantai: "
        "(1) Masalah (identifikasi kesenjangan empiris antara kondisi ideal dan aktual pada peramalan XAU/USD); "
        "(2) Pengetahuan (sintesis literatur terverifikasi terkait LSTM, 2D-CNN candlestick, fitur morfologi, dan jebakan evaluasi); "
        "(3) Rancangan (desain eksperimen apple-to-apple dengan kontrol parameter, partisi kronologis, dan embargo kebocoran data); "
        "(4) Pembuktian (pengujian statistik multi-seed, studi ablasi, walk-forward, backtest berbiaya spread, dan benchmark latensi); serta "
        "(5) Komunikasi (integrasi Research Canvas 1 halaman, Mini Proposal/Paper, dan pertahanan di depan penguji).",
    )
    add_callout(
        doc,
        "Hukum Utama Metodologi (RQ Menentukan Metode)",
        "Prinsip 'Research Question menentukan Metode, bukan sebaliknya' berarti pemilihan arsitektur (LSTM, 1D-CNN-LSTM, 2D-CNN Candlestick, atau fusi multimodal) wajib diturunkan dari pertanyaan penelitian. Karena peneliti ingin menguji apakah pembacaan struktur visual candlestick melengkapi memori sekuensial LSTM secara adil (apple-to-apple) pada XAU/USD, maka desain eksperimen terkontrol lintas empat arsitektur dengan dataset, partisi, dan metrik identik menjadi konsekuensi metodologis yang tak terhindarkan.",
    )

    add_h1(doc, "2. Lembar Kerja Modul 01: Bedah Komponen Awal")
    add_styled_table(
        doc,
        ["Pertanyaan Pemantik Lembar Kerja", "Jawaban Terstruktur Mahasiswa"],
        [
            [
                "1. Domain spesifik minat riset",
                "Financial Machine Learning, Computer Vision untuk Grafik Keuangan (Candlestick Imaging), dan Algorithmic Trading pada pasar komoditas/valas XAU/USD (Emas vs Dolar AS).",
            ],
            [
                "2. Pertanyaan awal yang penting dijawab",
                "Sejauh mana representasi visual grafik Japanese candlestick (melalui 2D-CNN) serta fitur morfologi candle eksplisit mampu meningkatkan akurasi arah, ROC-AUC, dan kinerja trading bersih pasca-spread dibandingkan model sekuensial LSTM standar pada pergerakan harga XAU/USD dalam evaluasi bebas kebocoran data?",
            ],
            [
                "3. Mengapa memerlukan penelitian ilmiah (bukan tutorial biasa)?",
                "Tutorial umum di internet sering mengandung data leakage (normalisasi sebelum split, pengacakan baris deret waktu, atau metrik R² regresi harga yang semu >0,99) sehingga mengklaim akurasi tinggi palsu. Menentukan metode mana yang unggul secara apple-to-apple di bawah non-stasioneritas XAU/USD dan biaya spread 2,5 bps membutuhkan protokol eksperimen terkontrol, uji signifikansi statistik, dan validasi lintas rezim.",
            ],
        ],
        col_widths_cm=[5.2, 11.4],
        font_size=9.5,
    )

    add_h1(doc, "3. Pemetaan Awal 22 Komponen Research Canvas")
    canvas_map = [
        ["1. Topik / Domain", "Prediksi arah pergerakan harga XAU/USD berbasis Deep Learning Multimodal (2D-CNN Candlestick & LSTM).", "Modul 01"],
        ["2. Masalah Penelitian", "Kelemahan model sekuensial LSTM murni menangkap struktur visual sumbu/bodi candle serta maraknya hasil bias akibat data leakage.", "Modul 02"],
        ["3. Bukti Masalah", "Data GC=F 1H (11.488 bar): R² persistence 0,999581 namun DA hanya 49,94%; rata-rata proporsi wick 57,56% terabaikan jika hanya memakai Close.", "Modul 02"],
        ["4–5. Tujuan & RQ", "Menjawab RQ1 (komparasi apple-to-apple M0–M4), RQ2 (ablasi, walk-forward, 1D), dan RQ3 (profitabilitas 2,5 bps & latensi).", "Modul 03"],
        ["6–7. Literatur & Teori", "14 artikel primer terverifikasi (71,4% terbit 2022–2026); teori 2D-CNN citra candlestick, 1D-CNN-LSTM, dan Gated Multimodal Unit.", "Modul 04"],
        ["8–9. Gap & Novelty", "Evaluasi apple-to-apple bebas leakage pada XAU/USD + fusi GMU (CandleFusionNet) antara citra 48x48 dan 16 fitur kausal.", "Modul 05"],
        ["10–11. Variabel & Def. Op.", "Variabel bebas (arsitektur M1–M4, lookback L, fitur morfologi); terikat (DA, Macro-F1, ROC-AUC, Sharpe, latensi); kontrol (seed, embargo, hardware).", "Modul 06"],
        ["12–13. Hipotesis & Desain", "Eksperimen Komputasional Terkontrol & Benchmark Komparatif (5 seed + 3-fold Walk-Forward + uji lintas-timeframe 1D, alpha=0,05).", "Modul 07"],
        ["14–16. Data & Kualitas", "Dataset GC=F 1H (11.488 bar) & 1D (2.516 bar); partisi kronologis 70/15/15% + embargo L=24; audit pytest 4/4 lulus.", "Modul 08–09"],
        ["17–18. Analisis & Etika", "Paired t-test, Wilcoxon, McNemar, simulasi spread 2,5 bps, repositori Git (d6bbad0), SHA256SUMS, dan bebas PII.", "Modul 10–11"],
        ["19–22. Hasil & Simpulan", "Sintesis hasil empiris terukur (M3 unggul di 1H AUC 0,5262, p=0,0128; M4 tertinggi di 1H F1 39,22% & 1D return +24,58%).", "Modul 12–15"],
    ]
    add_styled_table(doc, ["Komponen Canvas", "Rencana Operasional Topik XAU/USD", "Modul"], canvas_map, [4.0, 10.6, 2.0], 8.8)

    out = WORKSPACE / "Modul 1" / "Modul_01_Eksplorasi_Research_Canvas_241524034.docx"
    doc.save(str(out))
    return out


def build_modul_02(ctx: dict) -> Path:
    m1h = ctx["meta"]["datasets"]["xauusd_1h"]
    m1d = ctx["meta"]["datasets"]["xauusd_1d"]

    doc = create_polban_doc(header_left="Modul 02 — Perumusan Problem Statement & Bukti Masalah Empiris")
    add_banner_title(
        doc,
        "MODUL 02 — PRAKTIKUM METODOLOGI PENELITIAN (25TI3102)",
        "Perumusan Problem Statement & Bukti Masalah Empiris",
        "Identifikasi Kesenjangan Kondisi Ideal (das Sollen) vs Kondisi Aktual (das Sein)",
    )
    add_identity_box(
        doc,
        "Minggu Ke-2",
        "Mahasiswa mampu merumuskan problem statement yang terukur dan menyajikan bukti masalah berbasis fakta empiris.",
        "6,00%",
    )

    add_h1(doc, "1. Lembar Kerja Modul 02: Perumusan Masalah dan Bukti")
    add_h2(doc, "A. Deskripsi Kondisi Ideal (das Sollen)")
    add_para(
        doc,
        "Pada kondisi ideal, model kecerdasan buatan untuk peramalan perdagangan XAU/USD mampu memanfaatkan informasi numerik deret waktu sekaligus struktur pola visual Japanese candlestick (tubuh candle, bayangan atas/bawah, serta konteks tren jangka pendek) secara bersamaan untuk menghasilkan sinyal arah pergerakan harga (Bullish vs Bearish) yang stabil, teruji secara statistik di berbagai rezim pasar, bebas dari kebocoran data masa depan (data leakage), serta tetap menghasilkan nilai ekspektasi positif (Sharpe Ratio > 0) setelah memperhitungkan biaya transaksi spread dan slippage realistis.",
    )

    add_h2(doc, "B. Fakta Kondisi Aktual & Kerugian yang Timbul (das Sein)")
    add_para(
        doc,
        "Pada kondisi aktual, pendekatan prediksi XAU/USD mayoritas bertumpu pada model sekuensial LSTM berbasis fitur harga numerik (sering kali hanya harga Close dan indikator turunan). Pengukuran langsung pada dataset historis XAU/USD proxy COMEX (GC=F) selama 2 tahun interval 1 jam (n = 11.488 bar) dan 10 tahun interval harian (n = 2.516 bar) menyingkap empat bukti empiris kegagalan sekaligus: "
        "(1) Dominasi sumbu/wick candlestick sebesar 57,56% dari rentang High–Low per jam (50,91% pada data harian) tidak terekam oleh model berbasis harga Close; "
        "(2) Rasio sinyal terhadap derau (signal-to-noise ratio) sangat rendah dengan autokorelasi return lag-1 mendekati nol (-0,03187 pada 1H dan -0,03029 pada 1D) sehingga strategi naive persistence hanya meraih akurasi arah 49,94% (1H) dan 48,21% (1D); "
        "(3) Banyak studi sebelumnya memprediksi level harga absolut yang memunculkan ilusi R² = 0,999581 (1H) padahal akurasi arahnya tidak lebih baik dari lemparan koin [12]; serta "
        "(4) Lonjakan volatilitas ekstrem—tercermin dari rasio ATR-14 terhadap harga pada 1H yang melonjak dari rata-rata 0,4862% menjadi 1,0091% (p95) hingga puncak 3,2233% (6,6× rata-rata)—menyebabkan model tanpa kalibrasi dan pembandingan apple-to-apple rentan overfit dan merugi saat terkena biaya transaksi.",
    )

    add_h2(doc, "C. Tabel Bukti Empiris Pendukung (Data & Sitasi Terverifikasi)")
    rows = [
        [
            "Pengukuran Empiris 1 (Dataset 1H XAU/USD Proxy GC=F)",
            "Yahoo Finance Public API (12 Des 2024 – 11 Des 2026)",
            f"n={m1h['clean_rows']:,} bar; Persistence R²={m1h['persistence_price_r2']} namun DA={m1h['persistence_dir_acc_pct']}%; Lag-1 autocorr={m1h['lag1_return_autocorr']}; Proporsi wick={m1h['mean_wick_share_pct']}%.",
        ],
        [
            "Pengukuran Empiris 2 (Dataset 1D XAU/USD Proxy GC=F)",
            "Yahoo Finance Public API (12 Des 2016 – 11 Des 2026)",
            f"n={m1d['clean_rows']:,} bar; Persistence R²={m1d['persistence_price_r2']} namun DA={m1d['persistence_dir_acc_pct']}%; ATR14/Close rata-rata {m1d['atr14_ratio_mean_pct']}% (maks {m1d['atr14_ratio_max_pct']}%).",
        ],
        [
            "Studi Terdahulu 1 (Jebakan Evaluasi & Data Leakage)",
            "Hewamalage et al. (2022), Data Mining & Knowledge Discovery [12]",
            "Membuktikan kesalahan umum evaluasi deret waktu (penggunaan metrik berbasis level harga, scaler leakage, dan window overlap) menciptakan akurasi semu yang gagal saat produksi.",
        ],
        [
            "Studi Terdahulu 2 (Backtesting & Biaya Transaksi)",
            "Olorunnimbe & Viktor (2022), Artificial Intelligence Review [13]",
            "Menunjukkan sebagian besar studi deep learning pasar finansial mengabaikan spread/biaya transaksi dan walk-forward validation sehingga performa backtest tidak realistis.",
        ],
        [
            "Studi Terdahulu 3 (Representasi Citra Candlestick vs LSTM)",
            "Chen & Tsai (2020) [7]; Jiang et al. (2023) [8]; Singh et al. (2026) [5]",
            "Menunjukkan CNN mampu mengekstrak pola candlestick dan tren harga secara spasial, namun belum ada perbandingan terkontrol apple-to-apple terhadap LSTM dan fusi multimodal pada XAU/USD.",
        ],
    ]
    add_styled_table(doc, ["Bentuk Bukti", "Sumber & Tahun", "Temuan / Data Kuantitatif Terverifikasi"], rows, [3.8, 4.4, 8.4], 8.8)

    add_h1(doc, "2. Pemisahan Fakta Empiris vs Asumsi Penulis")
    add_styled_table(
        doc,
        ["Fakta Empiris (Didukung Data & Sitasi)", "Asumsi/Hipotesis Awal yang Harus Diuji"],
        [
            [
                "Sumbu/wick menyusun 57,56% rentang candle 1H XAU/USD dan persistence directional accuracy hanya 49,94% (GC=F 2024–2026).",
                "Menambahkan cabang 2D-CNN pembaca citra candlestick + fitur morfologi ke LSTM diasumsikan selalu meningkatkan DA di atas baseline.",
            ],
            [
                "Evaluasi deret waktu tanpa embargo dan normalisasi pasca-split menyebabkan kebocoran informasi (Hewamalage et al., 2022) [12].",
                "Fusi multimodal (CandleFusionNet) diasumsikan lebih stabil lintas rezim daripada model unimodal (2D-CNN atau LSTM saja).",
            ],
        ],
        [8.3, 8.3],
        9.0,
    )

    add_h1(doc, "3. Formulasi Problem Statement")
    add_para(
        doc,
        "Pada sistem peramalan arah pergerakan harga komoditas/valas XAU/USD berbasis deep learning, pendekatan konvensional yang hanya mengandalkan model sekuensial LSTM dengan masukan harga numerik standar menghadapi keterbatasan struktural dalam menangkap geometri candlestick (tubuh, bayangan atas/bawah yang mencakup 57,56% rentang bar 1H, serta relasi antar-bar). Selain itu, banyak studi komparasi sebelumnya gagal menjaga kesetaraan protokol pelatihan (apple-to-apple) atau mengandung kebocoran data kronologis sehingga menghasilkan kinerja semu.",
    )
    add_para(
        doc,
        "Oleh karena itu, masalah penelitian ini dirumuskan sebagai berikut: \"Pada perdagangan XAU/USD interval 1 jam dan harian dengan tingkat autokorelasi return mendekati nol (-0,03187) dan lonjakan volatilitas ATR hingga 6,6 kali rata-rata, terjadi ketidakkonsistenan performa dan kesenjangan bukti empiris mengenai apakah model visual 2D-CNN pembaca candlestick, model 1D-CNN-LSTM bermorfologi candle, atau arsitektur fusi multimodal (2D-CNN + LSTM) yang paling unggul secara apple-to-apple. Metode evaluasi saat ini belum memadai karena belum memisahkan kontribusi representasi visual vs numerik secara adil di bawah protokol bebas kebocoran data (embargo 24-bar) dan simulasi biaya transaksi 2,5 bps.\"",
    )

    out = WORKSPACE / "Modul 2" / "Modul_02_Problem_Statement_dan_Bukti_Empiris_241524034.docx"
    doc.save(str(out))
    return out


def build_modul_03(ctx: dict) -> Path:
    doc = create_polban_doc(header_left="Modul 03 — Penyusunan Research Questions & Tujuan Terukur")
    add_banner_title(
        doc,
        "MODUL 03 — PRAKTIKUM METODOLOGI PENELITIAN (25TI3102)",
        "Penyusunan Research Questions (RQ) & Tujuan Terukur",
        "Matriks Keselarasan Masalah – RQ (FINER) – Tujuan – Indikator Ketercapaian",
    )
    add_identity_box(
        doc,
        "Minggu Ke-3",
        "Mahasiswa mampu menyusun pertanyaan penelitian (RQ1–RQ3) dengan kata kerja operasional dan tujuan penelitian yang selaras.",
        "6,00%",
    )

    add_h1(doc, "1. Evaluasi Kriteria FINER")
    add_bullets(
        doc,
        [
            ("Feasible (Layak): ", "Dataset XAU/USD (GC=F) 1H (11.488 bar) dan 1D (2.516 bar) tersedia terbuka tanpa API key berbayar, serta pelatihan 4 arsitektur ringan (~55K–149K parameter) dapat dijalankan penuh pada GPU NVIDIA RTX 4050 Laptop (6 GB VRAM)."),
            ("Interesting (Menarik): ", "Menjawab langsung kebingungan praktis peneliti dan praktisi kuantitatif antara memilih LSTM, 1D-CNN-LSTM, 2D-CNN berbasis gambar candle, atau menggabungkannya secara multimodal."),
            ("Novel (Mutakhir): ", "Menghadirkan perbandingan apple-to-apple pertama pada XAU/USD bebas kebocoran data beserta arsitektur fusi tergerbang CandleFusionNet (GMU) yang mengintegrasikan citra 48×48 candlestick dan 16 fitur kausal."),
            ("Ethical (Etis): ", "Bebas data personal (PII), bebas fabrikasi metrik, melaporkan seluruh hasil apa adanya termasuk ketidak-signifikanan statistik bila terjadi, serta menyertakan penafian bukan saran finansial."),
            ("Relevant (Relevan): ", "Relevan langsung dengan topik Tugas Akhir/Skripsi bidang Machine Learning & Financial Analytics di Program Studi D4 Teknik Informatika POLBAN."),
        ],
    )

    add_h1(doc, "2. Lembar Kerja Modul 03: Matriks Keselarasan Masalah – RQ – Tujuan")
    rows = [
        [
            "Tujuan Utama",
            "Merancang, mengimplementasikan dalam proyek Python/PyTorch reproducible, serta mengevaluasi secara apple-to-apple dan bebas kebocoran data performa prediksi arah pergerakan harga XAU/USD antara Baseline LSTM (M1), 1D-CNN-LSTM bermorfologi (M2), 2D-CNN pembaca citra candlestick (M3), dan arsitektur fusi multimodal CandleFusionNet (M4) pada skenario 1H, Walk-Forward 3-Fold, dan lintas-timeframe 1D.",
            "Tersedianya repositori eksperimen teraudit (pytest 4/4 lulus), perbandingan multi-seed (r=5) dengan uji statistik alpha=0,05, serta evaluasi profitabilitas pasca-spread 2,5 bps.",
        ],
        [
            "RQ 1\n(Komparasi Apple-to-Apple)",
            "Sejauh mana representasi visual citra Japanese candlestick (M3: 2D-CNN), fitur morfologi numerik (M2: 1D-CNN-LSTM), dan fusi multimodal tergerbang (M4: CandleFusionNet) meningkatkan Directional Accuracy, Macro F1-Score, dan ROC-AUC prediksi arah bar berikutnya pada XAU/USD 1H dibandingkan Baseline LSTM (M1) dan baseline klasik (M0a/M0b) di bawah partisi kronologis ber-embargo?",
            "Perbedaan nilai mean ± SD, 95% CI pada r=5 seed untuk DA (%), Macro-F1 (%), ROC-AUC, serta p-value Paired t-test, Wilcoxon, dan McNemar terhadap M1 (alpha=0,05).",
        ],
        [
            "RQ 2\n(Ketahanan, Ablasi & Generalisasi)",
            "Bagaimana kontribusi komponen arsitektural (penghapusan fitur morfologi, penggantian GMU dengan konkatenasi, serta variasi lookback L ∈ {12, 24, 48}) dan ketahanan generalisasi antar-model pada evaluasi Walk-Forward 3-Fold (1H) serta lintas-timeframe harian (1D)?",
            "Hasil studi ablasi M4_Full vs M4_NoMorph vs M4_Concat, sensitivitas L=12/24/48, skor ROC-AUC/DA/F1 pada Fold 1–3, dan metrik lintas-timeframe 1D (2.516 bar).",
        ],
        [
            "RQ 3\n(Efisiensi Finansial & Trade-off Komputasi)",
            "Bagaimana performa ekonomi bersih (Cumulative Return, Sharpe Ratio, Maximum Drawdown) seluruh model dalam simulasi backtesting XAU/USD berbiaya transaksi 2,5 bps dibandingkan Buy-and-Hold, serta bagaimana trade-off-nya terhadap jumlah parameter dan latensi inferensi per candle?",
            "Sharpe Ratio, Return (%), MDD (%) pada held-out test set (threshold tau disetel khusus di Validation), serta distribusi latensi inferensi tunggal (ms/candle) dan throughput batch-32 (candles/s).",
        ],
    ]
    add_styled_table(doc, ["Komponen", "Rumusan Teks Operasional", "Indikator Ketercapaian Terukur"], rows, [3.0, 8.6, 5.0], 8.8)

    out = WORKSPACE / "Modul 3" / "Modul_03_Research_Questions_dan_Tujuan_Terukur_241524034.docx"
    doc.save(str(out))
    return out


def build_modul_04(ctx: dict) -> Path:
    doc = create_polban_doc(header_left="Modul 04 — Penelusuran Database Ilmiah & Matriks Literatur")
    add_banner_title(
        doc,
        "MODUL 04 — PRAKTIKUM METODOLOGI PENELITIAN (25TI3102)",
        "Penelusuran Database Ilmiah & Matriks Sintesis Literatur",
        "14 Artikel Primer Bereputasi Terverifikasi DOI (71,4% Terbit Tahun 2022–2026)",
    )
    add_identity_box(
        doc,
        "Minggu Ke-4",
        "Mahasiswa mampu mencari artikel primer bereputasi dan menyusun matriks sintesis literatur (minimal 10 referensi inti).",
        "7,00%",
    )

    add_h1(doc, "1. Strategi Penelusuran & Kueri Boolean")
    add_para(
        doc,
        "Penelusuran literatur dilakukan melalui database ilmiah terindeks (OpenAlex, IEEE Xplore, ScienceDirect/Elsevier, SpringerLink, ACM Digital Library, dan PLOS) dengan pengelolaan sitasi terstruktur pada berkas BibTeX (`references.bib` kompatibel Zotero/Mendeley). Kueri Boolean yang digunakan meliputi:",
    )
    add_bullets(
        doc,
        [
            ("Klaster 1 (XAU/USD & Gold Forecasting): ", '("XAUUSD" OR "XAU/USD" OR "gold price") AND ("LSTM" OR "deep learning" OR "CNN-LSTM") AND ("forecasting" OR "prediction")'),
            ("Klaster 2 (Candlestick Visual & Multimodal): ", '("candlestick" OR "chart image" OR "OHLC image") AND ("CNN" OR "convolutional neural network" OR "feature fusion") AND ("forex" OR "financial" OR "stock")'),
            ("Klaster 3 (Evaluasi & Mitigasi Leakage): ", '("forecast evaluation" OR "backtesting" OR "data leakage") AND ("time series" OR "financial forecasting" OR "deep learning")'),
        ],
    )
    recent_cnt = sum(1 for p in VERIFIED_PAPERS if p["year"] >= 2022)
    pct_recent = recent_cnt / len(VERIFIED_PAPERS) * 100.0
    add_callout(
        doc,
        "Statistik Korpus Literatur Terverifikasi",
        f"Total {len(VERIFIED_PAPERS)} artikel primer jurnal/konferensi bereputasi dengan DOI valid yang diverifikasi langsung melalui API OpenAlex. Sebanyak {recent_cnt} dari {len(VERIFIED_PAPERS)} artikel ({pct_recent:.1f}%) terbit dalam rentang 5 tahun terakhir (2022–2026), melampaui syarat minimal 70% pada buku panduan.",
    )

    add_h1(doc, "2. Lembar Kerja Modul 04: Matriks Ekstraksi Literatur (14 Artikel Primer)")
    rows = []
    for p in VERIFIED_PAPERS:
        rows.append([
            f"[{p['id']}] {p['cite_short']}",
            p["tujuan"],
            p["metode"],
            p["dataset"],
            p["gap"],
        ])
    add_styled_table(
        doc,
        ["Penulis & Thn", "Tujuan Penelitian", "Metode / Algoritma", "Dataset / Evaluasi", "Kelemahan / Gap"],
        rows,
        [2.6, 3.3, 3.2, 3.1, 4.4],
        8.0,
    )

    add_h1(doc, "3. Sintesis Kritis Lintas Klaster")
    add_para(
        doc,
        "Berdasarkan ekstraksi 14 artikel di atas, sintesis literatur mengidentifikasi tiga pola utama: (1) Studi peramalan emas/XAUUSD [1]–[5] membuktikan kemampuan LSTM dan 1D-CNN-LSTM menangkap tren harga, namun umumnya beroperasi pada representasi angka deret waktu dan baru segelintir yang mengevaluasi arah pergerakan intraday; (2) Studi visualisasi candlestick [6]–[11] menunjukkan bahwa mengubah OHLC menjadi citra 2D memungkinkan CNN membaca pola geometris candlestick (sumbu, engulfing, tren lokal), tetapi pengujiannya masih terisolasi di pasar saham/kripto dan jarang dibandingkan secara apple-to-apple terhadap LSTM bermorfologi pada XAU/USD; (3) Literatur metodologi evaluasi [12]–[14] menegaskan bahwa tanpa partisi kronologis ber-embargo, penskalaan khusus train, serta backtest berbiaya transaksi, keunggulan model deep learning kerap hanyalah artefak kebocoran data.",
    )

    add_h1(doc, "4. Daftar Pustaka Format IEEE")
    for p in VERIFIED_PAPERS:
        add_para(doc, p["ieee"], bold_prefix=f"[{p['id']}] ", justify=True, space_after=2.5)

    out = WORKSPACE / "Modul 4" / "Modul_04_Penelusuran_Literatur_dan_Matriks_Sintesis_241524034.docx"
    doc.save(str(out))
    return out


def build_modul_05(ctx: dict) -> Path:
    doc = create_polban_doc(header_left="Modul 05 — Analisis Research Gap & Formulasi Kebaruan (Novelty)")
    add_banner_title(
        doc,
        "MODUL 05 — PRAKTIKUM METODOLOGI PENELITIAN (25TI3102)",
        "Analisis Research Gap & Formulasi Kebaruan (Novelty)",
        "Pemetaan 4 Taksonomi Gap Bidang Informatika dan Kontribusi Riset",
    )
    add_identity_box(
        doc,
        "Minggu Ke-5",
        "Mahasiswa mampu mengidentifikasi taksonomi research gap dari matriks literatur dan merumuskan kontribusi kebaruan (novelty) penelitian.",
        "6,00%",
    )

    add_h1(doc, "1. Pemetaan Taksonomi Research Gap")
    gap_rows = [
        [
            "Methodological Gap",
            "[x] Diangkat",
            "Arsitektur LSTM konvensional [1], [4], [5] kehilangan informasi geometri spasial candlestick (proporsi sumbu, perbandingan tubuh antar-bar), sedangkan arsitektur 2D-CNN visual [7]–[9] mengabaikan memori sekuensial jangka panjang indikator teknikal. Fusi konkatenasi sederhana [6] belum memanfaatkan pembobotan adaptif antar-modalitas seperti Gated Multimodal Unit (GMU).",
        ],
        [
            "Empirical / Performance Gap",
            "[x] Diangkat",
            "Belum adanya benchmark apple-to-apple yang menyamakan dataset, rentang waktu, jumlah parameter (~55K–149K), protokol pelatihan, dan biaya spread untuk menjawab apakah 2D-CNN candlestick, 1D-CNN-LSTM, atau multimodal fusi yang benar-benar unggul pada XAU/USD.",
        ],
        [
            "Contextual / Domain Gap",
            "[x] Diangkat",
            "Mayoritas riset citra candlestick [6], [8], [9] diuji pada pasar ekuitas/saham harian AS, sedangkan XAU/USD bergerak hampir 24 jam dengan volatilitas tinggi dan rezim tren-konsolidasi yang sangat berbeda pada timeframe intraday (1H) vs harian (1D).",
        ],
        [
            "Data & Evaluation Integrity Gap",
            "[x] Diangkat",
            "Banyak penelitian terdahulu tidak menyertakan embargo gap antar-jendela L-bar, melakukan scaling sebelum pemisahan data, atau mengklaim keberhasilan berdasar R² harga absolut tanpa memperhitungkan biaya spread [12], [13].",
        ],
    ]
    add_styled_table(doc, ["Taksonomi Gap", "Status", "Analisis Kesenjangan Spesifik dari Matriks Literatur"], gap_rows, [3.6, 2.0, 11.0], 9.0)

    add_h1(doc, "2. Lembar Kerja Modul 05: Formulasi Gap & Novelty")
    add_styled_table(
        doc,
        ["Butir Lembar Kerja Modul 05", "Isian Analitis Penelitian"],
        [
            [
                "1. Kelemahan utama metode mutakhir saat ini",
                "Model berbasis deret angka LSTM/TCN [1], [3], [5] tidak membaca bentuk visual candlestick, sementara model visual CNN [7]–[9] tidak memodelkan dinamika indikator sekuensial; kedua kubu jarang dibandingkan dalam lingkungan XAU/USD yang bebas leakage dengan biaya spread 2,5 bps.",
            ],
            [
                "2. Jenis Research Gap yang diangkat",
                "[x] Methodological   [x] Empirical   [x] Contextual   [x] Data / Evaluation Protocol",
            ],
            [
                "3. Pernyataan Kebaruan (Novelty) usulan",
                "Penelitian ini menghadirkan dua kontribusi terpadu: (a) Protokol Evaluasi Komparatif Apple-to-Apple Bebas Kebocoran Data (embargo 24-bar, scaling khusus train, audit unit pytest, uji statistik multi-seed, walk-forward 3-fold, lintas-timeframe 1H/1D, dan backtest spread 2,5 bps) untuk membandingkan Baseline LSTM (M1), 1D-CNN-LSTM bermorfologi (M2), 2D-CNN Candlestick (M3), dan Multimodal Fusion (M4); serta (b) Arsitektur CandleFusionNet (M4) yang menggabungkan encoder 2D-CNN pada citra candlestick 48×48 RGB ter-normalisasi per-jendela dengan encoder multi-scale 1D-CNN-LSTM pada 16 fitur kausal (10 teknikal + 6 morfologi candlestick) menggunakan Gated Multimodal Unit (GMU).",
            ],
        ],
        [4.8, 11.8],
        9.2,
    )

    out = WORKSPACE / "Modul 5" / "Modul_05_Analisis_Research_Gap_dan_Novelty_241524034.docx"
    doc.save(str(out))
    return out


def build_modul_06(ctx: dict) -> Path:
    env = ctx["exp"]["environment"]
    doc = create_polban_doc(header_left="Modul 06 — Identifikasi Variabel, Konstruk, & Definisi Operasional")
    add_banner_title(
        doc,
        "MODUL 06 — PRAKTIKUM METODOLOGI PENELITIAN (25TI3102)",
        "Identifikasi Variabel, Konstruk, & Definisi Operasional",
        "Klasifikasi Variabel Riset Komputasi & Instrumen Pengukuran Terukur",
    )
    add_identity_box(
        doc,
        "Minggu Ke-6",
        "Mahasiswa mampu mengidentifikasi variabel penelitian dan menyusun tabel definisi operasional yang terukur dan dapat direplikasi.",
        "7,00%",
    )

    add_h1(doc, "1. Klasifikasi Variabel Riset Komputasi")
    add_bullets(
        doc,
        [
            ("Variabel Bebas (Independent / Input): ", "Jenis arsitektur model (M0a Persistence, M0b LogReg, M1 BaselineLSTM, M2 Conv1DLSTM, M3 CandlestickCNN2D, M4 CandleFusionNet), skema ablasi (M4_Full, M4_NoMorph, M4_Concat), himpunan fitur (10 fitur dasar vs 16 fitur + morfologi vs citra 48×48×3 RGB), panjang jendela lookback L ∈ {12, 24, 48}, dan timeframe (1H vs 1D)."),
            ("Variabel Terikat (Dependent / Output): ", "Kinerja klasifikasi arah bar berikutnya (Directional Accuracy, Macro F1-Score, Precision, Recall, ROC-AUC, MCC, Brier Score), metrik ekonomi backtesting pasca-spread 2,5 bps (Cumulative Return %, Annualized Sharpe Ratio, Maximum Drawdown %), dan metrik efisiensi komputasi (Parameter, Latensi inferensi ms/candle, Throughput candles/s)."),
            ("Variabel Kontrol: ", f"Lingkungan komputasi terkunci (Python {env['python']}, PyTorch {env['torch']}, GPU {env['gpu_name']}), optimizer AdamW (lr=1e-3, weight_decay=1e-4), CosineAnnealingLR, BCEWithLogitsLoss(pos_weight), batch size 64, max epoch 35 (early stopping patience=7), 5 random seeds {env['seeds_5']}, serta embargo gap = L bar."),
        ],
    )

    add_h1(doc, "2. Lembar Kerja Modul 06: Tabel Operasionalisasi Variabel")
    rows = [
        [
            "Var. Bebas 1:\nArsitektur & Representasi Input",
            "Struktur jaringan saraf dan modalitas input (numerik 1D vs citra 2D candlestick vs fusi multimodal).",
            "M1 (54.977 param, 10 fitur), M2 (73.089 param, 16 fitur), M3 (61.441 param, citra 48×48×3), M4 (149.121 param, GMU fusi).",
            "Kategorikal / Diskrit (6 model + 2 varian ablasi)",
            "src/models.py, src/features.py, src/candle_renderer.py",
        ],
        [
            "Var. Bebas 2:\nFitur Morfologi Candlestick (6 fitur)",
            "Ekstraksi matematis rasio tubuh dan sumbu candlestick per bar secara kausal (t <= t).",
            "body_ratio, upper_wick_ratio, lower_wick_ratio, abs_body_rel_atr, engulfing_score, gap_open.",
            "Rasio kontinu ternormalisasi z-score (fit Train only)",
            "src/features.py (compute_causal_features)",
        ],
        [
            "Var. Bebas 3:\nLookback Window (L) & Timeframe",
            "Jumlah bar historis berurutan dalam satu sampel dan resolusi waktu candle.",
            "L ∈ {12, 24, 48} bar; Timeframe ∈ {1H, 1D}.",
            "Ordinal / Interval bar (jam atau hari)",
            "src/dataset.py (MultimodalCandleDataset)",
        ],
        [
            "Var. Terikat 1:\nPerforma Klasifikasi Arah",
            "Ketepatan memprediksi y_dir = I(ln(C_{t+1}/C_t) > 0) pada held-out test set.",
            "Directional Accuracy (%), Macro F1-Score (%), ROC-AUC, MCC, Brier Score.",
            "Persentase (0–100%) / Skala [0, 1]",
            "src/evaluate.py (compute_classification_metrics)",
        ],
        [
            "Var. Terikat 2:\nPerforma Finansial Bersih (Backtest)",
            "Keuntungan dan risiko strategi Long/Flat/Short pada Test set dengan biaya spread 2,5 bps round-trip.",
            "Cumulative Return (%), Annualized Sharpe Ratio, Max Drawdown (%), Win Rate (%).",
            "Persentase (%) / Rasio Sharpe tahunan",
            "src/evaluate.py (simulate_backtest, tau di Val)",
        ],
        [
            "Var. Terikat 3:\nEfisiensi Komputasional",
            "Kecepatan inferensi waktu nyata per candle dan kapasitas pemrosesan batch.",
            "Mean, Median, P95 latensi tunggal (ms); Throughput batch-32 (candles/s).",
            "Milidetik (ms) & candles/detik",
            "src/evaluate.py (benchmark_inference_latency)",
        ],
        [
            "Var. Kontrol:\nProtokol Pelatihan & Evaluasi",
            "Parameter lingkungan, seed, dan batas embargo untuk menjamin perbandingan apple-to-apple.",
            "Seeds {42,102,202,302,402}, lr=1e-3, embargo=L, CUDA deterministic=True.",
            "Konstanta tetap lintas seluruh eksperimen",
            "src/train_experiments.py & tests/test_leakage.py",
        ],
    ]
    add_styled_table(
        doc,
        ["Nama Variabel", "Definisi Konseptual", "Indikator / Metrik", "Skala / Satuan", "Alat Ukur / Script"],
        rows,
        [2.8, 4.0, 4.2, 2.5, 3.1],
        8.2,
    )

    out = WORKSPACE / "Modul 6" / "Modul_06_Identifikasi_Variabel_dan_Definisi_Operasional_241524034.docx"
    doc.save(str(out))
    return out


def build_modul_07(ctx: dict) -> Path:
    doc = create_polban_doc(header_left="Modul 07 — Perancangan Desain Penelitian & Formulasi Hipotesis")
    add_banner_title(
        doc,
        "MODUL 07 — PRAKTIKUM METODOLOGI PENELITIAN (25TI3102)",
        "Perancangan Desain Penelitian & Formulasi Hipotesis (+ Portofolio UTS)",
        "Desain Eksperimen Komputasional Terkontrol dan Uji Statistik Hipotesis",
    )
    add_identity_box(
        doc,
        "Minggu Ke-7 (UTS Minggu 8)",
        "Mahasiswa mampu menentukan desain penelitian yang tepat (eksperimental komputasional) dan menyusun hipotesis yang dapat diuji secara statistik.",
        "9,00% (+ Kompilasi Portofolio UTS 20%)",
    )

    add_h1(doc, "1. Lembar Kerja Modul 07: Desain Eksperimen & Hipotesis")
    add_para(
        doc,
        "Desain Penelitian yang Dipilih: [x] Eksperimen Komputasional Terkontrol & Benchmark Komparatif Apple-to-Apple (Controlled Computational Experiment).",
        bold_prefix="A. ",
    )
    add_para(
        doc,
        "Alasan pemilihan: seluruh arsitektur (M1 Baseline LSTM, M2 Conv1DLSTM, M3 CandlestickCNN2D, dan M4 CandleFusionNet) dilatih dan diuji pada data identik, skema partisi identik, seed identik (r=5), serta jadwal pembelajaran identik sehingga perbedaan performa dapat diatribusikan secara kausal ke representasi input dan mekanisme fusi.",
    )

    add_h2(doc, "B. Formulasi Hipotesis Statistik (alpha = 0,05)")
    add_bullets(
        doc,
        [
            ("Hipotesis Nol (H₀): ", "Tidak terdapat perbedaan performa yang signifikan secara statistik (Directional Accuracy, Macro-F1, ROC-AUC, maupun Sharpe Ratio pasca-spread) antara model pembaca candlestick (M2, M3) atau fusi multimodal CandleFusionNet (M4) dibandingkan Baseline LSTM (M1) pada α = 0,05."),
            ("Hipotesis Alternatif 1 (H₁a — Visual/Morfologi vs LSTM): ", "Integrasi representasi candlestick (M2 berbasis fitur morfologi dan/atau M3 berbasis citra 2D-CNN) memberikan peningkatan ROC-AUC atau Macro-F1 yang signifikan dibandingkan Baseline LSTM (M1) pada α = 0,05."),
            ("Hipotesis Alternatif 2 (H₁b — Fusi Multimodal GMU): ", "Arsitektur fusi multimodal CandleFusionNet (M4) meningkatkan stabilitas performa atau metrik klasifikasi/ekonomi secara signifikan dibandingkan model unimodal M1 pada evaluasi Walk-Forward dan lintas-timeframe."),
        ],
    )

    add_h2(doc, "C. Diagram Alur Desain Eksperimen & Arsitektur CandleFusionNet")
    add_figure(
        doc,
        ctx["fig_dir"] / "fig1_pipeline_architecture.png",
        "Gambar 1: Diagram alur eksperimen komputasional terkontrol bebas kebocoran data dan skema arsitektur dual-stream CandleFusionNet (M4).",
        width_inches=6.3,
    )

    add_h1(doc, "2. Ringkasan Kompilasi Portofolio Evaluasi Tengah Semester (UTS — Minggu 8)")
    uts_rows = [
        ["Modul 01", "Eksplorasi 22 Komponen Research Canvas & Alur Riset", "Lengkap — Pemetaan awal 22 komponen & justifikasi RQ menentukan Metode."],
        ["Modul 02", "Problem Statement & Bukti Empiris XAU/USD", "Lengkap — Bukti kuantitatif GC=F 1H/1D (R² illusion 0,9996 vs DA 49,94%, wick 57,56%)."],
        ["Modul 03", "Research Questions (RQ1–RQ3) & Tujuan Terukur", "Lengkap — Matriks keselarasan FINER & indikator ketercapaian terkuantifikasi."],
        ["Modul 04", "Penelusuran Literatur & Matriks Sintesis", "Lengkap — 14 artikel primer ber-DOI OpenAlex (71,4% terbit 2022–2026) + references.bib."],
        ["Modul 05", "Analisis Research Gap & Formulasi Novelty", "Lengkap — 4 taksonomi gap & novelty protokol apple-to-apple + CandleFusionNet (GMU)."],
        ["Modul 06", "Variabel, Konstruk & Tabel Operasionalisasi", "Lengkap — Operasionalisasi variabel bebas, terikat, dan kontrol dengan nama skrip."],
        ["Modul 07", "Desain Penelitian & Hipotesis Uji", "Lengkap — Skenario baseline vs usulan, H0/H1 (alpha=0,05), dan diagram alur."],
    ]
    add_styled_table(doc, ["Modul", "Komponen Portofolio UTS", "Status & Kelengkapan Artefak"], uts_rows, [2.2, 6.2, 8.2], 8.8)

    out = WORKSPACE / "Modul 7" / "Modul_07_Desain_Penelitian_dan_Formulasi_Hipotesis_241524034.docx"
    doc.save(str(out))
    return out


def build_modul_08(ctx: dict) -> Path:
    m1h = ctx["meta"]["datasets"]["xauusd_1h"]
    m1d = ctx["meta"]["datasets"]["xauusd_1d"]
    s1h = ctx["exp"]["splits_info"]["1h"]
    s1d = ctx["exp"]["splits_info"]["1d"]

    doc = create_polban_doc(header_left="Modul 08 — Populasi, Protokol Sampling, & Partisi Dataset")
    add_banner_title(
        doc,
        "MODUL 08 — PRAKTIKUM METODOLOGI PENELITIAN (25TI3102)",
        "Populasi, Protokol Sampling, & Partisi Dataset",
        "Protokol Pengumpulan Data Publik XAU/USD (GC=F) dan Partisi Kronologis Ber-Embargo",
    )
    add_identity_box(
        doc,
        "Minggu Ke-9",
        "Mahasiswa mampu merancang protokol pengumpulan data, teknik sampling, serta strategi partisi dataset (train-val-test) yang valid.",
        "10,00%",
    )

    add_h1(doc, "1. Populasi, Sampel, dan Justifikasi Proxy Terbuka")
    add_para(
        doc,
        "Populasi penelitian ini adalah seluruh rekaman historis pergerakan harga instrumen emas terhadap Dolar Amerika Serikat (XAU/USD). Untuk menjamin keterulangan penuh tanpa ketergantungan kunci API berbayar atau broker tertutup, penelitian mengambil sampel historis kontrak berjangka emas COMEX (ticker GC=F, USD/troy oz) melalui Yahoo Finance Public Chart API yang berkorelasi sangat tinggi dengan harga spot XAU/USD. Dua resolusi waktu diambil: (1) Dataset primer 1-Jam (1H) rentang 2 tahun (12 Des 2024 – 11 Des 2026), dan (2) Dataset validasi lintas-timeframe Harian (1D) rentang 10 tahun (12 Des 2016 – 11 Des 2026).",
    )

    add_h1(doc, "2. Lembar Kerja Modul 08: Spesifikasi Dataset & Protokol Data")
    rows = [
        ["Sumber / Repositori Data", "Yahoo Finance Public Chart API (GC=F — Proxy terbuka XAU/USD); skrip fetch_data.py tersimpan di repositori."],
        ["Total Jumlah Sampel", f"1H: {m1h['raw_rows']:,} bar mentah -> {m1h['clean_rows']:,} bar bersih ({s1h['feat_rows']:,} baris pasca-warmup 26 bar).\n1D: {m1d['raw_rows']:,} bar mentah -> {m1d['clean_rows']:,} bar bersih ({s1d['feat_rows']:,} baris pasca-warmup)."],
        ["Kriteria Inklusi & Eksklusi", "Inklusi: Bar dengan nilai Open, High, Low, Close > 0 dan memenuhi pertidaksamaan struktural Low <= min(Open, Close) <= max(Open, Close) <= High.\nEksklusi: Bar kosong/null saat jeda pasar (3.033 baris pada 1H, 3 baris pada 1D), timestamp duplikat, dan 26 bar awal warmup EMA/MACD/RSI."],
        ["Rasio Pembagian Data (Kronologis + Embargo L=24)", f"1H: Train {s1h['train_n']:,} (70%, {s1h['train_start'][:10]} s.d. {s1h['train_end'][:10]}) | Embargo 24 bar | Val {s1h['val_n']:,} (15%, {s1h['val_start'][:10]} s.d. {s1h['val_end'][:10]}) | Embargo 24 bar | Test {s1h['test_n']:,} (15%, {s1h['test_start'][:10]} s.d. {s1h['test_end'][:10]}).\n1D: Train {s1d['train_n']:,} | Val {s1d['val_n']} | Test {s1d['test_n']} (dengan embargo 24 bar)."],
        ["Validasi Walk-Forward", "3-Fold Expanding Window pada 1H (Fold 1: 45/10/15%, Fold 2: 60/10/15%, Fold 3: 70/15/15%) dengan embargo L=24 bar di setiap batas fold."],
        ["Penanganan Data Imbalance", f"Distribusi kelas Bullish keseluruhan: {m1h['bullish_bar_pct']}% (1H) dan {m1d['bullish_bar_pct']}% (1D); namun pada Test set 1H mengalami pergeseran rezim ke Bearish ({100-s1h['test_bull_pct']:.2f}% Bearish vs {s1h['test_bull_pct']}% Bullish). Penyeimbangan dilakukan secara kausal memakai bobot kelas dinamis pos_weight = N_neg / N_pos pada BCEWithLogitsLoss yang dihitung HANYA dari partisi Train."],
    ]
    add_styled_table(doc, ["Atribut Dataset", "Spesifikasi Penelitian XAU/USD"], rows, [4.6, 12.0], 8.8)

    add_h1(doc, "3. Visualisasi Sampel Citra Candlestick Hasil Render")
    add_figure(
        doc,
        ctx["fig_dir"] / "fig2_candlestick_samples.png",
        "Gambar 2: Contoh citra Japanese candlestick XAU/USD ukuran 48×48 piksel RGB (jendela L=24 bar + garis EMA-9 kausal) pada kondisi Bullish Next dan Bearish Next di Test Set 1H.",
        width_inches=5.9,
    )

    out = WORKSPACE / "Modul 8" / "Modul_08_Populasi_Sampling_dan_Partisi_Dataset_241524034.docx"
    doc.save(str(out))
    return out


def build_modul_09(ctx: dict) -> Path:
    doc = create_polban_doc(header_left="Modul 09 — Penjaminan Kualitas Data, Validitas, & Mitigasi Leakage")
    add_banner_title(
        doc,
        "MODUL 09 — PRAKTIKUM METODOLOGI PENELITIAN (25TI3102)",
        "Penjaminan Kualitas Data, Validitas, & Mitigasi Data Leakage",
        "Protokol Pengendalian Mutu Deret Waktu Finansial dan Verifikasi Unit Test (Pytest)",
    )
    add_identity_box(
        doc,
        "Minggu Ke-10",
        "Mahasiswa mampu merancang strategi kendali mutu data, validitas instrumen, dan mendeteksi serta mencegah data leakage.",
        "7,00%",
    )

    add_h1(doc, "1. Identifikasi Sumber Kebocoran Data pada Prediksi Forex/Emas")
    add_bullets(
        doc,
        [
            ("Look-Ahead Indicator & Scaler Leakage: ", "Menghitung min/max atau mean/std StandardScaler pada keseluruhan seri sebelum pemisahan Train–Test membocorkan statistik volatilitas masa depan ke proses pelatihan. Solusi: fit_transform_scaler() mengunci scaler.fit(X_raw[:train_raw_end]) hanya pada indeks Train."),
            ("Window Overlap Leakage: ", "Jika sampel Validation dimulai tepat 1 bar setelah sampel terakhir Train dengan lookback L=24, maka 23 bar pertama dari jendela Validation bertumpuk persis dengan bar Train. Solusi: menerapkan Embargo Gap sepanjang L=24 bar sehingga baris input paling awal di Validation berada setelah baris input terakhir Train."),
            ("Global Price Normalization pada Citra Candlestick: ", "Merender grafik menggunakan rentang harga global minimum–maksimum seluruh dataset membocorkan kisaran harga puncak masa depan ($5.626/oz). Solusi: fungsi render_candlestick_window() menormalisasi sumbu vertikal ketat per jendela L=24 bar saja."),
            ("Threshold Overfitting pada Test Set: ", "Menyetel ambang keputusan perdagangan tau di Test set akan memalsukan Sharpe Ratio. Solusi: tau ∈ {0,00 .. 0,05} dipilih otomatis pada Validation set dan dibekukan saat dievaluasi di Test set."),
        ],
    )

    add_h1(doc, "2. Lembar Kerja Modul 09: Checklist Kendali Mutu Data")
    checks = [
        ["[x] Pencegahan Data Leakage (Scaler)", "StandardScaler di-fit HANYA pada data Train (X_raw[:train_raw_end]). Diverifikasi otomatis oleh test_scaler_fit_only_on_train dengan memutasi data Test +1e6 dan memastikan parameter scaler tetap identik bit-per-bit."],
        ["[x] Chronological & Embargo Splitting", "Pengacakan lintas waktu dilarang pada pemisahan dataset; jeda embargo L=24 bar diterapkan di Train->Val dan Val->Test pada split utama maupun Walk-Forward 3-Fold. Diverifikasi oleh test_chronological_embargo_no_overlap."],
        ["[x] Kausalitas Fitur & Citra Candlestick", "Seluruh 16 fitur (EMA, RSI, MACD, ATR, BB, morfologi) dan citra 48×48 pada indeks t hanya mengakses bar <= t. Diverifikasi oleh test_features_and_candlestick_image_causality dengan memutasi bar masa depan 5×."],
        ["[x] Penanganan Missing Values & Integritas OHLC", "Sebanyak 3.033 bar null (1H) dan 3 bar null (1D) dibuang, keutuhan High >= max(O,C) dan Low <= min(O,C) diverifikasi 0 pelanggaran, serta timestamp monotonik bebas duplikat diuji oleh test_ohlc_integrity_real_datasets."],
        ["[x] Validitas & Reproducibility Instrumen", "Seluruh uji unit berjalan otomatis melalui pytest (4/4 PASSED dalam 4,07 detik) dan dikontrol deterministik melalui 5 random seeds tetap."],
    ]
    add_styled_table(doc, ["Item Checklist Kendali Mutu", "Implementasi & Bukti Verifikasi Aktual"], checks, [5.0, 11.6], 9.0)

    add_callout(
        doc,
        "Log Eksekusi Audit Pytest (tests/test_leakage.py)",
        "4 passed in 4.07s — test_ohlc_integrity_real_datasets PASSED | test_chronological_embargo_no_overlap PASSED | test_scaler_fit_only_on_train PASSED | test_features_and_candlestick_image_causality PASSED.",
    )

    out = WORKSPACE / "Modul 9" / "Modul_09_Kualitas_Data_Validitas_dan_Mitigasi_Leakage_241524034.docx"
    doc.save(str(out))
    return out


def build_modul_10(ctx: dict) -> Path:
    doc = create_polban_doc(header_left="Modul 10 — Penyusunan Rencana Analisis Data (Analysis Plan)")
    add_banner_title(
        doc,
        "MODUL 10 — PRAKTIKUM METODOLOGI PENELITIAN (25TI3102)",
        "Penyusunan Rencana Analisis Data (Analysis Plan)",
        "Kontrak Kerja Analisis Pra-Eksekusi untuk Mencegah HARK-ing dan p-Hacking",
    )
    add_identity_box(
        doc,
        "Minggu Ke-11",
        "Mahasiswa mampu menyusun dokumen Analysis Plan yang memetakan keselarasan RQ -> Data -> Metode Analisis -> Output/Metrik.",
        "10,00%",
    )

    add_h1(doc, "1. Prinsip Kontrak Analisis Pra-Eksekusi")
    add_para(
        doc,
        "Analysis Plan ditetapkan secara tertulis sebelum evaluasi Test set akhir dijalankan untuk mencegah HARK-ing (Hypothesizing After the Results are Known) dan p-hacking. Pemilihan arsitektur terbaik atau ambang batas perdagangan (tau) hanya diperbolehkan membaca Validation loss dan Validation Sharpe Ratio, sedangkan Test set dikunci hingga seluruh skrip pelatihan rampung.",
    )

    add_h1(doc, "2. Lembar Kerja Modul 10: Matriks Analysis Plan Lengkap")
    rows = [
        [
            "RQ 1\n(Komparasi Apple-to-Apple 1H)",
            "Test set XAU/USD 1H (1.695 bar, 27 Agt – 11 Des 2026): 10 fitur dasar, 16 fitur + morfologi, citra 48×48 RGB, label biner y_dir.",
            "Pelatihan 5 seed {42,102,202,302,402} pada M1, M2, M3, M4 vs M0a/M0b; ringkasan mean ± SD & 95% CI; Paired t-test, Wilcoxon signed-rank, dan McNemar's test (alpha=0,05).",
            "Directional Accuracy (%), Macro F1-Score (%), Precision, Recall, ROC-AUC, MCC, Brier Score, serta p-value uji hipotesis.",
        ],
        [
            "RQ 2\n(Ablasi, Lookback & Walk-Forward / 1D)",
            "Dataset 1H (3-Fold Walk-Forward & variasi L ∈ {12,24,48}) serta dataset validasi lintas-timeframe 1D (349 bar test).",
            "Studi ablasi M4_Full vs M4_NoMorph vs M4_Concat (r=5); Walk-Forward 3-Fold (r=3/fold = 9 run/model); uji 1D (r=5); Paired t-test & Wilcoxon (M4 vs M1).",
            "Stabilitas ROC-AUC & DA lintas-fold, dampak penghapusan gate GMU dan morfologi, serta generalisasi harian (1D).",
        ],
        [
            "RQ 3\n(Backtest Spread & Latensi)",
            "Probabilitas prediksi Test set P(Up), log-return aktual y_ret, dan dummy tensor tunggal (1×24×F, 1×3×48×48) & batch-32.",
            "Simulasi strategi Long/Flat/Short dengan threshold tau disetel khusus di Validation, potongan biaya round-trip 2,5 bps (0,025%); benchmark 150 warmup + 800 iterasi CUDA sync.",
            "Cumulative Return (%), Annualized Sharpe Ratio, Max Drawdown (%), Win Rate, Profit Factor vs Buy-and-Hold; latensi (mean, median, p95 ms) & throughput (candles/s).",
        ],
    ]
    add_styled_table(
        doc,
        ["Pertanyaan Riset", "Data Diperlukan", "Metode / Algoritma & Uji Statistik", "Output / Metrik Evaluasi"],
        rows,
        [2.7, 4.1, 5.2, 4.6],
        8.5,
    )

    out = WORKSPACE / "Modul 10" / "Modul_10_Rencana_Analisis_Data_Analysis_Plan_241524034.docx"
    doc.save(str(out))
    return out

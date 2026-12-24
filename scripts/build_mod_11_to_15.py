"""
Builders for Modul 11 through Modul 15 (.docx), including:
  - Modul 11: Etika Penelitian, Privasi Data, & Reproducibility
  - Modul 12: Integrasi Final Research Canvas 1 Halaman (Landscape) + Peer-Review Log
  - Modul 13: Draf Mini Proposal Penelitian (BAB I–III + Daftar Pustaka)
  - Modul 14: Simulasi Presentasi & Pertahanan (Defense) Proposal (10 Slide + Q&A)
  - Modul 15: Berkas Final Mini Proposal / Mini Paper UAS (styled after Mini_Proposal_Penelitian_241524047.pdf)
"""
from __future__ import annotations

from pathlib import Path

from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt, RGBColor

from docx_helpers import (
    COURSE_INFO,
    DARK_RGB,
    LIGHT_NAVY_HEX,
    NAVY_HEX,
    NAVY_RGB,
    PRODI_INFO,
    RESEARCH_TITLE_EN,
    RESEARCH_TITLE_ID,
    STUDENT_NAME,
    STUDENT_NIM,
    SUBTLE_GRAY_HEX,
    VERIFIED_PAPERS,
    WORKSPACE,
    _set_cell_margins,
    _set_cell_shading,
    _set_table_borders,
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

GITHUB_REPO_URL = "https://github.com/auliaRachmad/xauusd-candlestick-fusion-241524034"
REVIEWER_NAME = "241524051 / Muhammad Azzar MannalHadi"


def _fmt_ms(d: dict, key: str, digits: int = 2) -> str:
    v = d["metrics_summary"][key]
    return f"{v['mean']:.{digits}f} ± {v['std']:.{digits}f}"


def _fmt_bs(d: dict, key: str, digits: int = 2) -> str:
    v = d["backtest_summary"][key]
    return f"{v['mean']:.{digits}f} ± {v['std']:.{digits}f}"


def build_modul_11(ctx: dict) -> Path:
    env = ctx["exp"]["environment"]
    doc = create_polban_doc(header_left="Modul 11 — Etika Penelitian, Anonimisasi Data, & Reproducibility")
    add_banner_title(
        doc,
        "MODUL 11 — PRAKTIKUM METODOLOGI PENELITIAN (25TI3102)",
        "Etika Penelitian, Anonimisasi Data, & Reproducibility",
        "Standar Keterulangan Eksperimen Komputasional, Integritas SHA-256, dan Kepatuhan Etika",
    )
    add_identity_box(
        doc,
        "Minggu Ke-12",
        "Mahasiswa mampu menerapkan prinsip etika penelitian, privasi data, serta menyiapkan repositori eksperimen yang reproducible.",
        "6,00%",
    )

    add_h1(doc, "1. Lembar Kerja Modul 11: Rencana Data Management & Reproducibility")
    rows = [
        ["1. Repositori Proyek (GitHub Publik)", f"{GITHUB_REPO_URL} (branch main, commit: {ctx['git_hash']}; lokal: project_xauusd/)"],
        ["2. Lingkungan Eksekusi", f"Python {env['python']} | PyTorch {env['torch']} | GPU {env['gpu_name']} | Deterministik (cudnn.deterministic=True)"],
        ["3. Random Seeds Tetap", f"5-seed utama: {env['seeds_5']} | 3-seed Walk-Forward/Lookback: {env['seeds_3']}"],
        ["4. Skrip Reproduksi Otomatis", "reproduce_all.ps1 (fetch_data.py -> pytest -> train_experiments.py -> generate_figures.py -> build_all_modules.py -> verify_docx.py)"],
        ["5. Protokol Anonimisasi & Privasi (PII)", "100% BEBAS PII: Data merupakan harga pasar publik agregat COMEX Gold Futures (GC=F) dari Yahoo Finance Chart API tanpa data transaksi individu, akun broker, atau identitas nasabah."],
        ["6. Kepatuhan Etika Akademik & Finansial", "Seluruh 14 referensi diverifikasi DOI melalui API OpenAlex; seluruh metrik eksperimen dilaporkan apa adanya (termasuk p-value > 0,05 bila tidak signifikan); dilengkapi penafian bukan saran investasi finansial."],
    ]
    add_styled_table(doc, ["Komponen Reproducibility & Etika", "Spesifikasi Terverifikasi"], rows, [5.2, 11.4], 9.0)

    add_h1(doc, "2. Pelacakan Integritas Berkas (SHA256SUMS.txt)")
    add_para(
        doc,
        "Untuk menjamin tidak ada manipulasi diam-diam pada dataset maupun hasil eksperimen, sidik jari kriptografis SHA-256 dicatat pada SHA256SUMS.txt:",
    )
    sha_rows = []
    for line in ctx["sha"].splitlines():
        parts = line.split()
        if len(parts) >= 2:
            sha_rows.append([parts[1], parts[0][:32] + "..."])
    add_styled_table(doc, ["Berkas Artefak", "Prefiks Hash SHA-256 (Terverifikasi)"], sha_rows, [6.2, 10.4], 8.3)

    out = WORKSPACE / "Modul 11" / "Modul_11_Etika_Penelitian_Privasi_dan_Reproducibility_241524034.docx"
    doc.save(str(out))
    return out


def build_modul_12(ctx: dict) -> Path:
    m1h = ctx["meta"]["datasets"]["xauusd_1h"]
    m1d = ctx["meta"]["datasets"]["xauusd_1d"]
    n1h = ctx["exp"]["exp1_1h_neural"]
    lat = ctx["exp"]["latency_benchmark"]
    st3 = ctx["exp"]["exp1_stats_vs_m1"]["M3_CandlestickCNN2D_vs_M1"]

    doc = create_polban_doc(
        header_left="Modul 12 — Research Canvas 22 Komponen (1 Halaman)",
        landscape=True,
        font_size_pt=8.2,
    )

    p_hdr = doc.add_paragraph()
    p_hdr.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_hdr.paragraph_format.space_after = Pt(3)
    rh = p_hdr.add_run(
        f"RESEARCH CANVAS METODOLOGI PENELITIAN JTK POLBAN — {STUDENT_NAME} ({STUDENT_NIM})\n"
        f"{RESEARCH_TITLE_ID}"
    )
    rh.bold = True
    rh.font.size = Pt(9.2)
    rh.font.color.rgb = NAVY_RGB

    cells_data = [
        ("1. Topik & Bidang Riset", "Prediksi arah pergerakan harga XAU/USD berbasis Deep Learning Multimodal (2D-CNN Candlestick + LSTM) pada interval 1H dan 1D."),
        ("2. Masalah Penelitian", "LSTM numerik murni kehilangan geometri visual wick/body candlestick; studi sebelumnya kerap bias akibat data leakage dan evaluasi non-apple-to-apple."),
        ("3. Bukti Masalah Empiris", f"GC=F 1H (n={m1h['clean_rows']:,}): R² persistence {m1h['persistence_price_r2']} namun DA {m1h['persistence_dir_acc_pct']}%; proporsi wick {m1h['mean_wick_share_pct']}%; lag-1 autocorr {m1h['lag1_return_autocorr']}."),
        ("4. Tujuan Penelitian", "Merancang & memvalidasi secara statistik benchmark apple-to-apple (M0–M4) dan arsitektur CandleFusionNet (M4) bebas leakage pada XAU/USD."),
        ("5. Pertanyaan Penelitian (RQ)", "RQ1: Komparasi DA/F1/AUC M0–M4 di 1H; RQ2: Ablasi GMU/morfologi, Walk-Forward 3-Fold & 1D; RQ3: Sharpe backtest 2,5 bps & latensi."),
        ("6. Tinjauan Literatur Kunci", "14 artikel primer terverifikasi DOI (71,4% terbit 2022–2026): Gold/XAUUSD DL [1]–[5], Candlestick CNN/Fusion [6]–[11], Leakage/Backtest [12]–[14]."),
        ("7. Teori / Model Komputasi", "2-Layer LSTM (M1), Multi-scale 1D-CNN-LSTM (M2), 3-Block 2D-CNN citra 48×48 (M3), dan Gated Multimodal Unit CandleFusionNet (M4)."),
        ("8. Research Gap", "Belum ada komparasi terkontrol apple-to-apple antara LSTM, 1D-CNN-LSTM bermorfologi, 2D-CNN candlestick, dan GMU fusion bebas leakage pada XAU/USD."),
        ("9. Kebaruan (Novelty)", "Protokol bebas-leakage (embargo 24-bar + unit test pytest) serta arsitektur CandleFusionNet yang memadukan citra candlestick 48×48 dan 16 fitur kausal."),
        ("10. Variabel / Fitur", "Bebas: M1–M4, ablasi, L∈{12,24,48}, 1H/1D. Terikat: DA, Macro-F1, ROC-AUC, Sharpe, MDD, Latensi. Kontrol: 5 seed, lr=1e-3, AdamW, RTX 4050."),
        ("11. Definisi Operasional", "10 fitur teknikal/OHLC + 6 morfologi candle kausal (body_ratio, wick_ratio, engulfing_score, dll.) + citra 48×48×3 ternormalisasi per-window."),
        ("12. Hipotesis / Proposisi", "H0: Tidak ada beda performa signifikan vs M1 (alpha=0,05). H1: Representasi visual/morfologi atau GMU meningkatkan metrik secara signifikan."),
        ("13. Desain Penelitian", "Controlled Computational Experiment & Comparative Benchmark: r=5 seed pada 1H & 1D, ablasi M4, L-sweep, dan Walk-Forward 3-Fold (r=3/fold)."),
        ("14. Populasi / Dataset", f"GC=F proxy XAU/USD (Yahoo Finance): 1H={m1h['clean_rows']:,} bar (2024–2026); 1D={m1d['clean_rows']:,} bar (2016–2026); Train/Val/Test=70/15/15%."),
        ("15. Instrumen & Koleksi Data", "Skrip fetch_data.py, features.py, candle_renderer.py, dataset.py, PyTorch 2.6.0+cu124; Test set 1H=1.695 bar dengan embargo gap 24 bar."),
        ("16. Kontrol Kualitas Data", "Scaler fit HANYA di Train; normalisasi citra per-window; threshold tau disetel di Validation; diaudit otomatis oleh pytest (4/4 PASSED)."),
        ("17. Analysis Plan", "Mean±SD & 95% CI (r=5); Paired t-test, Wilcoxon, McNemar (alpha=0,05); simulasi Long/Flat/Short spread 2,5 bps; benchmark 800 iter CUDA sync."),
        ("18. Etika & Reproducibility", f"Bebas PII (data harga publik), GitHub {GITHUB_REPO_URL} (commit {ctx['git_hash']}), SHA256SUMS.txt, reproduce_all.ps1."),
        ("19. Target Hasil (Expected)", "Identifikasi objektif metode terbaik per rezim pada batas bebas leakage, dengan latensi inferensi <10 ms/candle dan kontrol risiko lebih baik dari Buy&Hold."),
        ("20. Temuan (Results)", f"1H: M3 unggul AUC ({_fmt_ms(n1h['M3_CandlestickCNN2D'],'roc_auc',4)}, p={st3['roc_auc']['t_pvalue']:.4f} vs M1) & Sharpe ({_fmt_bs(n1h['M3_CandlestickCNN2D'],'sharpe_ratio')}, Ret +{n1h['M3_CandlestickCNN2D']['backtest_summary']['cum_return_pct']['mean']:.2f}%). M4 unggul 1H F1 ({_fmt_ms(n1h['M4_CandleFusionNet'],'macro_f1')}%) & 1D Ret (+24,58%). Latensi M3 {lat['M3_CandlestickCNN2D']['single_mean_ms']:.2f}ms vs M4 {lat['M4_CandleFusionNet']['single_mean_ms']:.2f}ms."),
        ("21. Diskusi & Keterbatasan", "Di bawah rezim Bearish Test 1H (53,45%) dan evaluasi bebas leakage, 2D-CNN (M3) paling tajam menyaring pola visual 1H; M4 paling stabil lintas-fold (std AUC 0,0099) namun H0 M4 vs M1 tak tertolak di 1H. Proxy GC=F & tanpa variabel makro/sentimen."),
    ]

    tbl = doc.add_table(rows=8, cols=3)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    _set_table_borders(tbl, NAVY_HEX)
    col_w = Cm(8.95)
    for idx, (title, body) in enumerate(cells_data):
        r = idx // 3
        c = idx % 3
        cell = tbl.rows[r].cells[c]
        cell.width = col_w
        _set_cell_margins(cell, 35, 35, 65, 65)
        if r in (0, 2, 4, 6):
            _set_cell_shading(cell, "FFFFFF")
        else:
            _set_cell_shading(cell, SUBTLE_GRAY_HEX)
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(1)
        p.paragraph_format.line_spacing = 1.05
        rt = p.add_run(title + "\n")
        rt.bold = True
        rt.font.size = Pt(7.8)
        rt.font.color.rgb = NAVY_RGB
        rb = p.add_run(body)
        rb.font.size = Pt(7.3)

    # Row 7 merged for Component 22
    c22 = tbl.rows[7].cells[0].merge(tbl.rows[7].cells[2])
    _set_cell_shading(c22, LIGHT_NAVY_HEX)
    _set_cell_margins(c22, 40, 40, 70, 70)
    p22 = c22.paragraphs[0]
    p22.paragraph_format.space_after = Pt(0)
    r22t = p22.add_run("22. Kesimpulan Esensial & Agenda Riset Lanjutan: ")
    r22t.bold = True
    r22t.font.size = Pt(7.8)
    r22t.font.color.rgb = NAVY_RGB
    r22b = p22.add_run(
        "Evaluasi bebas kebocoran data membuktikan bahwa representasi visual Japanese candlestick (M3 2D-CNN) memberikan peningkatan ROC-AUC signifikan di 1H (p=0,0128) dan Sharpe 3,17 pasca-spread 2,5 bps, sedangkan fitur morfologi pada 1D-CNN-LSTM (M2) dan fusi M4 lebih unggul pada data harian (1D). Agenda lanjutan: kalibrasi probabilitas adaptif-rezim (Platt/Temperature scaling) dan integrasi fitur sentimen berita emas."
    )
    r22b.font.size = Pt(7.5)

    # Page 2: Peer-Review Log
    doc.add_page_break()
    add_h1(doc, "Lembar Kerja Modul 12: Log Peer-Review Research Canvas")
    add_styled_table(
        doc,
        ["Identitas Sesi Peer-Review", "Keterangan"],
        [
            ["Pemilik Canvas (NIM / Nama)", f"{STUDENT_NIM} / {STUDENT_NAME}"],
            ["Reviewer Sejawat (Kelompok Lab)", REVIEWER_NAME],
        ],
        [6.5, 20.0],
        9.0,
    )
    review_rows = [
        ["Apakah masalah didukung bukti nyata?", "[x] Ya  [ ] Tdk", "Masalah didukung data GC=F XAU/USD, statistik wick, autocorrelation, persistence R², dan ilustrasi bias data leakage pada studi terdahulu. Bukti 1H dan 1D disajikan secara kuantitatif dan relevan."],
        ["Apakah RQ selaras dengan metode analisis?", "[x] Ya  [ ] Tdk", "RQ1 selaras dengan benchmark model dan uji statistik, RQ2 dengan ablasi, lookback, dan Walk-Forward, serta RQ3 dengan backtest biaya spread dan pengukuran latensi."],
        ["Apakah Novelty dinyatakan secara eksplisit?", "[x] Ya  [ ] Tdk", "Kebaruan dinyatakan melalui protokol apple-to-apple bebas leakage serta arsitektur CandleFusionNet ber-GMU yang menggabungkan citra candlestick dan fitur morfologi kausal."],
        ["Apakah ada risiko data leakage?", "[ ] Ya  [x] Tdk", "Risiko besar telah diminimalkan melalui split kronologis 70/15/15%, embargo 24 bar, scaler khusus Train, normalisasi citra per-window, dan threshold dari Validation. Audit leakage 4/4 juga dinyatakan lulus. Verifikasi implementasi pada repositori tetap diperlukan."],
        ["Tindak Lanjut Revisi Berdasarkan Masukan", "Selesai", f"Repositori project_xauusd/ telah dipublikasikan secara terbuka ke GitHub ({GITHUB_REPO_URL}, branch main) lengkap dengan tautan langsung ke implementasi anti-leakage (src/dataset.py, src/features.py, src/candle_renderer.py, src/evaluate.py, tests/test_leakage.py), log pytest 4/4 PASSED, evaluation_log.md, dan SHA256SUMS.txt."],
    ]
    add_styled_table(doc, ["Kriteria Evaluasi Logika", "Status", "Catatan Masukan Reviewer & Tindak Lanjut"], review_rows, [6.5, 3.0, 17.0], 8.8)

    out = WORKSPACE / "Modul 12" / "Modul_12_Integrasi_Final_Research_Canvas_241524034.docx"
    doc.save(str(out))
    return out


def _build_proposal_body(doc, ctx: dict, is_final: bool) -> None:
    """Shared structured academic content for Modul 13 (Draft) and Modul 15 (Final UAS Mini Proposal)."""
    m1h = ctx["meta"]["datasets"]["xauusd_1h"]
    m1d = ctx["meta"]["datasets"]["xauusd_1d"]
    s1h = ctx["exp"]["splits_info"]["1h"]
    s1d = ctx["exp"]["splits_info"]["1d"]
    cl = ctx["exp"]["exp1_1h_classical"]
    n1h = ctx["exp"]["exp1_1h_neural"]
    st1 = ctx["exp"]["exp1_stats_vs_m1"]
    ab = ctx["exp"]["exp2_ablation"]
    lb = ctx["exp"]["exp2_lookback"]
    wf = ctx["exp"]["exp3_walk_forward"]
    n1d = ctx["exp"]["exp4_1d_neural"]
    lat = ctx["exp"]["latency_benchmark"]
    env = ctx["exp"]["environment"]

    # Header block matching Mini_Proposal_Penelitian_241524047.pdf
    p_top = doc.add_paragraph()
    p_top.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_top.paragraph_format.space_after = Pt(2)
    r_top = p_top.add_run("MINI PROPOSAL PENELITIAN" if is_final else "DRAF MINI PROPOSAL PENELITIAN (MODUL 13)")
    r_top.bold = True
    r_top.font.size = Pt(12.5)
    r_top.font.color.rgb = NAVY_RGB

    p_tid = doc.add_paragraph()
    p_tid.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_tid.paragraph_format.space_after = Pt(2)
    rt = p_tid.add_run(RESEARCH_TITLE_ID)
    rt.bold = True
    rt.font.size = Pt(13)
    rt.font.color.rgb = DARK_RGB

    p_ten = doc.add_paragraph()
    p_ten.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_ten.paragraph_format.space_after = Pt(6)
    re = p_ten.add_run(RESEARCH_TITLE_EN)
    re.italic = True
    re.font.size = Pt(9.8)
    re.font.color.rgb = NAVY_RGB

    id_rows = [
        ["Nama / NIM", f"{STUDENT_NAME} / {STUDENT_NIM}"],
        ["Program Studi / Jurusan", PRODI_INFO],
        ["Mata Kuliah / Semester", COURSE_INFO],
        ["Lingkungan Uji & Kode", f"{GITHUB_REPO_URL} (branch main, commit {ctx['git_hash']}, Python {env['python']}, PyTorch {env['torch']}, {env['gpu_name']})"],
    ]
    add_styled_table(doc, ["Atribut Identitas", "Keterangan"], id_rows, [4.6, 12.0], 9.2)

    # Ringkasan Eksekutif
    add_para(
        doc,
        f"Peramalan pergerakan harga emas terhadap Dolar AS (XAU/USD) merupakan permasalahan deret waktu finansial yang menantang akibat rasio sinyal-terhadap-derau yang rendah dan pergeseran rezim volatilitas. Pendekatan berbasis Long Short-Term Memory (LSTM) numerik sering kehilangan informasi geometri visual Japanese candlestick (sumbu atas/bawah serta formasi antar-bar), sementara studi citra candlestick berbasis Convolutional Neural Network (CNN) jarang dibandingkan secara adil (apple-to-apple) terhadap LSTM di bawah protokol bebas kebocoran data. Penelitian ini merancang protokol eksperimen terkontrol bebas kebocoran data (partisi kronologis 70/15/15% dengan embargo gap L=24 bar, StandardScaler khusus partisi Train, normalisasi citra per-jendela, dan audit otomatis pytest 4/4 lulus) pada data proxy XAU/USD (GC=F) interval 1H ({m1h['clean_rows']:,} bar) dan 1D ({m1d['clean_rows']:,} bar). Empat arsitektur utama dengan anggaran parameter seimbang dievaluasi lintas r=5 random seeds: M1 BaselineLSTM (54.977 param), M2 Conv1DLSTM bermorfologi candle (73.089 param), M3 CandlestickCNN2D pembaca citra 48×48 RGB (61.441 param), serta arsitektur usulan M4 CandleFusionNet berbasis Gated Multimodal Unit (149.121 param). Evaluasi empiris pada held-out Test set 1H ({s1h['test_n']:,} bar, rezim Bearish {100-s1h['test_bull_pct']:.2f}%) menunjukkan bahwa M3 CandlestickCNN2D mencapai ROC-AUC tertinggi sebesar {n1h['M3_CandlestickCNN2D']['metrics_summary']['roc_auc']['mean']:.4f} ± {n1h['M3_CandlestickCNN2D']['metrics_summary']['roc_auc']['std']:.4f} (signifikan secara statistik terhadap M1 {n1h['M1_BaselineLSTM']['metrics_summary']['roc_auc']['mean']:.4f}, paired t = {st1['M3_CandlestickCNN2D_vs_M1']['roc_auc']['t_stat']:.4f}, p = {st1['M3_CandlestickCNN2D_vs_M1']['roc_auc']['t_pvalue']:.4f}) dan Sharpe Ratio backtest pasca-spread 2,5 bps terbaik sebesar {n1h['M3_CandlestickCNN2D']['backtest_summary']['sharpe_ratio']['mean']:.2f} (return +{n1h['M3_CandlestickCNN2D']['backtest_summary']['cum_return_pct']['mean']:.2f}% vs Buy-and-Hold {n1h['M1_BaselineLSTM']['buy_hold_return_pct']:.2f}%) dengan latensi hanya {lat['M3_CandlestickCNN2D']['single_mean_ms']:.2f} ms/candle. Sementara itu, M4 CandleFusionNet mempertahankan Macro-F1 tertinggi di 1H ({n1h['M4_CandleFusionNet']['metrics_summary']['macro_f1']['mean']:.2f}%), varians ROC-AUC paling stabil pada Walk-Forward 3-Fold (std = {wf['pooled_summary']['M4_CandleFusionNet']['roc_auc']['std']:.4f}), serta return tertinggi di 1D (+{n1d['M4_CandleFusionNet']['backtest_summary']['cum_return_pct']['mean']:.2f}%).",
        bold_prefix="Ringkasan Eksekutif. ",
    )

    # BAB I
    add_h1(doc, "1 BAB I: PENDAHULUAN")
    add_h2(doc, "1.1 Latar Belakang & Bukti Masalah Empiris")
    add_para(
        doc,
        "Pasangan XAU/USD merupakan salah satu instrumen paling likuid sekaligus paling volatil dalam perdagangan forex dan komoditas global. Dalam praktiknya, trader teknikal tidak hanya membaca deretan angka harga penutupan (Close), melainkan membaca formasi visual Japanese candlestick yang merepresentasikan dinamika psikologi pembeli dan penjual melalui panjang tubuh (body) serta bayangan atas/bawah (upper/lower wicks). Pada kondisi ideal (das Sollen), model deep learning untuk XAU/USD mampu memadukan memori sekuensial jangka panjang dengan pemahaman spasial struktur candlestick, serta teruji bebas kebocoran data sehingga tetap menguntungkan setelah dipotong biaya spread transaksi.",
    )
    add_para(
        doc,
        f"Namun kondisi aktual (das Sein) yang terukur langsung pada data historis COMEX Gold Futures (GC=F) sebagai proxy terbuka XAU/USD menyingkap empat bukti empiris kesenjangan masalah: "
        f"(1) Dominasi Struktur Wick yang Terabaikan: pada data 1H (n={m1h['clean_rows']:,} bar, 2024–2026), rata-rata {m1h['mean_wick_share_pct']}% rentang High–Low setiap jam berupa sumbu/wick ({m1d['mean_wick_share_pct']}% pada data harian 1D, n={m1d['clean_rows']:,}), sehingga model LSTM yang hanya menerima harga Close kehilangan separuh lebih informasi penolakan harga intra-bar; "
        f"(2) Ilusi Metrik Regresi & Derau Return: strategi naive persistence menghasilkan koefisien determinasi harga absolut R² = {m1h['persistence_price_r2']} (1H) dan {m1d['persistence_price_r2']} (1D), namun akurasi arahnya hanya {m1h['persistence_dir_acc_pct']}% (1H) dan {m1d['persistence_dir_acc_pct']}% (1D) dengan autokorelasi return lag-1 sebesar {m1h['lag1_return_autocorr']} [12]; "
        f"(3) Klasterisasi Volatilitas Ekstrem: rasio ATR-14 terhadap harga pada 1H memiliki rata-rata {m1h['atr14_ratio_mean_pct']}%, melonjak ke {m1h['atr14_ratio_p95_pct']}% (persentil ke-95) hingga puncak {m1h['atr14_ratio_max_pct']}% (6,6× rata-rata); serta "
        f"(4) Ketiadaan Benchmark Apple-to-Apple Bebas Leakage: penelitian sebelumnya kerap membandingkan arsitektur tanpa menyamakan protokol partisi kronologis, embargo jendela, maupun biaya spread [13], [14].",
    )

    add_h2(doc, "1.2 Rumusan Masalah")
    add_para(
        doc,
        "\"Bagaimana merancang protokol evaluasi komparatif yang adil (apple-to-apple) dan bebas kebocoran data, serta mengevaluasi apakah penambahan fitur morfologi candlestick (1D-CNN-LSTM), pembacaan citra candlestick 2D (2D-CNN), atau arsitektur fusi multimodal tergerbang (CandleFusionNet) mampu meningkatkan performa klasifikasi arah dan kinerja finansial bersih pasca-spread 2,5 bps dibandingkan Baseline LSTM pada XAU/USD?\"",
        italic=True,
    )

    add_h2(doc, "1.3 Pertanyaan Penelitian (Research Questions)")
    add_bullets(
        doc,
        [
            ("RQ1 (Komparasi Apple-to-Apple 1H): ", "Sejauh mana M2 (1D-CNN-LSTM bermorfologi), M3 (2D-CNN citra candlestick 48×48), dan M4 (CandleFusionNet) meningkatkan Directional Accuracy, Macro F1-Score, dan ROC-AUC pada XAU/USD 1H dibandingkan M1 (Baseline LSTM) dan baseline klasik (M0a/M0b) di bawah partisi ber-embargo?"),
            ("RQ2 (Ablasi, Lookback & Stabilitas Lintas-Rezim/Timeframe): ", "Bagaimana kontribusi fitur morfologi, mekanisme gerbang GMU, variasi lookback L ∈ {12, 24, 48}, serta ketahanan lintas-rezim pada Walk-Forward 3-Fold (1H) dan data harian (1D)?"),
            ("RQ3 (Ekonomi Backtest & Trade-off Komputasi): ", "Bagaimana kinerja ekonomi bersih (Return, Sharpe Ratio, Max Drawdown) seluruh model dalam simulasi spread 2,5 bps terhadap Buy-and-Hold, serta bagaimana trade-off-nya terhadap jumlah parameter dan latensi inferensi (ms/candle)?"),
        ],
    )

    add_h2(doc, "1.4 Tujuan, Batasan, dan Manfaat Penelitian")
    add_para(
        doc,
        f"Tujuan: Membangun proyek eksperimen reproducible (commit {ctx['git_hash']}), membandingkan M0–M4 secara apple-to-apple di bawah protokol bebas leakage (embargo L=24 bar), dan memvalidasi secara statistik (alpha=0,05) efektivitas pembacaan candlestick pada XAU/USD 1H dan 1D. "
        f"Batasan: Eksperimen menggunakan data historis terbuka GC=F sebagai proxy XAU/USD tanpa variabel makroekonomi/berita eksternal, biaya transaksi diasumsikan konstan 2,5 bps round-trip tanpa model antrean order book, dan tidak mencakup eksekusi perdagangan langsung (live trading). "
        f"Manfaat: Memberikan panduan metodologis dan bukti empiris jujur bagi peneliti maupun praktisi mengenai kapan model visual 2D-CNN candlestick, 1D-CNN-LSTM bermorfologi, atau fusi multimodal lebih layak digunakan dibanding LSTM standar.",
    )

    # BAB II
    add_h1(doc, "2 BAB II: TINJAUAN PUSTAKA DAN KERANGKA TEORI")
    add_h2(doc, "2.1 Sintesis Literatur Primer & State-of-the-Art")
    add_para(
        doc,
        "Kajian pustaka disintesis dari 14 artikel primer bereputasi terverifikasi DOI (10 di antaranya atau 71,4% terbit pada 2022–2026) ke dalam tiga klaster utama:",
    )
    add_bullets(
        doc,
        [
            ("1. Peramalan Harga Emas & XAU/USD Berbasis Deep Learning: ", "Livieris et al. [1] memelopori kombinasi 1D-CNN dan LSTM untuk peramalan harga emas harian, sementara Khani et al. [2] mengintegrasikan variabel pandemi pada jaringan berurutan. Mutakhir, Yang [3] mengusulkan TCN-QV berbasis atensi temporal, Küçük et al. [4] menala hiperparameter DL pada XAU/USD dengan algoritma metaheuristik, dan Singh et al. [5] membandingkan arsitektur neural untuk prediksi arah XAU/USD 30-menit. Namun seluruh studi tersebut beroperasi pada deret numerik tanpa mengevaluasi representasi citra candlestick 2D maupun fusi multimodal tergerbang."),
            ("2. Pembelajaran Visual Citra Candlestick & Fusi Multimodal: ", "Kim dan Kim [6] memperkenalkan Feature Fusion LSTM-CNN yang menggabungkan deret numerik dan grafik saham via konkatenasi. Chen dan Tsai [7] menyandikan candlestick menjadi citra untuk diklasifikasikan CNN, sedangkan Jiang et al. [8] membuktikan secara luas pada The Journal of Finance bahwa 2D-CNN pembaca citra grafik OHLC mengekstrak sinyal tren prediktif. Di ranah pola candlestick terbaru, Duong et al. [9], Norasaed dan Siriborvornratanakul [10], serta Palash et al. [11] memakai CNN dan atensi untuk kekuatan pasar dan pola harmonik. Meski demikian, perbandingan terkontrol apple-to-apple antara citra 2D-CNN, morfologi 1D, dan fusi GMU pada XAU/USD belum tersedia."),
            ("3. Integritas Evaluasi, Mitigasi Data Leakage, & Backtesting Realistis: ", "Hewamalage et al. [12] merinci jebakan evaluasi seperti ilusi R² pada regresi level harga dan kebocoran statistik pra-split. Olorunnimbe dan Viktor [13] serta Giantsidi dan Tarantola [14] menyoroti lemahnya studi DL finansial yang mengabaikan walk-forward validation dan biaya spread."),
        ],
    )

    add_h2(doc, "2.2 Analisis Research Gap & Kebaruan (Novelty)")
    add_para(
        doc,
        "Sintesis di atas menyingkap celah metodologis, empiris, dan kontekstual sekaligus: belum adanya evaluasi apple-to-apple bebas kebocoran data pada XAU/USD yang mempertemukan LSTM standar, 1D-CNN-LSTM bermorfologi candle, 2D-CNN pembaca citra candlestick, dan arsitektur fusi multimodal adaptif. Kebaruan penelitian ini meliputi: (1) perancangan arsitektur CandleFusionNet (M4) dengan Gated Multimodal Unit (GMU) yang memadukan citra 48×48 RGB candlestick + EMA-9 dan 16 fitur kausal (10 teknikal + 6 morfologi candlestick); serta (2) protokol evaluasi bebas leakage terverifikasi unit test (embargo 24-bar, scaling khusus Train, normalisasi per-window, dan simulasi spread 2,5 bps).",
    )

    # BAB III
    add_h1(doc, "3 BAB III: METODOLOGI PENELITIAN")
    add_h2(doc, "3.1 Desain Penelitian & Alur Eksperimen Terkontrol")
    add_para(
        doc,
        "Penelitian menggunakan desain Eksperimen Komputasional Terkontrol dengan protokol pelatihan seragam untuk M1–M4: optimizer AdamW (lr=1e-3, weight_decay=1e-4), CosineAnnealingLR, BCEWithLogitsLoss(pos_weight dari Train), batch size 64, maksimum 35 epoch (early stopping patience=7 pada Validation loss), gradient clipping 1,0, serta 5 random seeds tetap {42, 102, 202, 302, 402}. Empat skenario eksperimen dijalankan: Exp 1 (Benchmark 1H utama, L=24, r=5), Exp 2 (Ablasi M4_Full vs M4_NoMorph vs M4_Concat dan lookback L ∈ {12, 24, 48}), Exp 3 (Walk-Forward 3-Fold pada 1H, r=3/fold), dan Exp 4 (Generalisasi lintas-timeframe 1D, r=5).",
    )
    add_figure(
        doc,
        ctx["fig_dir"] / "fig1_pipeline_architecture.png",
        "Gambar 1: Alur eksperimen komputasional terkontrol bebas kebocoran data dan arsitektur dual-stream CandleFusionNet (M4).",
        width_inches=6.2,
    )

    add_h2(doc, "3.2 Dataset, Rekayasa Fitur Kausal, & Mitigasi Kebocoran")
    add_para(
        doc,
        f"Data historis GC=F (proxy XAU/USD) dibersihkan dari nilai kosong dan diverifikasi integritas OHLC-nya menjadi {m1h['clean_rows']:,} bar 1H ({s1h['feat_rows']:,} bar efektif pasca-warmup 26 bar) dan {m1d['clean_rows']:,} bar 1D ({s1d['feat_rows']:,} bar efektif). Pemisahan dilakukan secara kronologis 70/15/15% dengan Embargo Gap L=24 bar antar-partisi (Train 1H: {s1h['train_n']:,}, Val: {s1h['val_n']:,}, Test: {s1h['test_n']:,}). Setiap indeks t hanya mengakses 10 fitur dasar (log_ret, oc_ret, hl_range, ema9_dist, ema21_dist, ema_cross, rsi14, macd_hist, atr14_ratio, bb_pctb) dan 6 fitur morfologi candlestick kausal (body_ratio, upper_wick_ratio, lower_wick_ratio, abs_body_rel_atr, engulfing_score, gap_open), serta citra 48×48×3 RGB yang dinormalisasi ketat per-jendela. Audit unit pytest (tests/test_leakage.py) membuktikan 4/4 pengujian lolos tanpa overlap atau scaler leakage.",
    )
    if is_final:
        add_figure(
            doc,
            ctx["fig_dir"] / "fig2_candlestick_samples.png",
            "Gambar 2: Sampel aktual citra candlestick 48×48 RGB (L=24 bar + EMA-9 kausal) pada Test Set 1H XAU/USD.",
            width_inches=5.6,
        )

    add_h2(doc, "3.3 Rencana Analisis Data & Hasil Validasi Empiris" if is_final else "3.3 Rencana Analisis Data & Hasil Validasi Awal")
    add_para(
        doc,
        "Setiap RQ dievaluasi memakai statistik deskriptif (mean ± SD dan 95% CI), uji perbedaan berpasangan Paired t-test, Wilcoxon signed-rank, dan McNemar's test (alpha=0,05), simulasi backtesting spread 2,5 bps dengan ambang tau dipilih khusus di Validation, serta pemrofilan latensi CUDA. Hasil terukur Exp 1 disajikan pada Tabel 1, sedangkan ringkasan Exp 2–4 dan profil latensi dirangkum pada Tabel 2.",
    )

    # Tabel 1: Apple-to-Apple 1H
    t1_rows = [
        ["M0a Persistence", "0", f"{cl['M0a_Persistence']['metrics']['directional_accuracy']:.2f}", f"{cl['M0a_Persistence']['metrics']['macro_f1']:.2f}", f"{cl['M0a_Persistence']['metrics']['roc_auc']:.4f}", f"{cl['M0a_Persistence']['backtest']['sharpe_ratio']:.2f}", f"{cl['M0a_Persistence']['backtest']['cum_return_pct']:.2f}%", f"{cl['M0a_Persistence']['backtest']['max_drawdown_pct']:.2f}%"],
        ["M0b LogisticReg", str(cl["M0b_LogisticReg"]["params"]), f"{cl['M0b_LogisticReg']['metrics']['directional_accuracy']:.2f}", f"{cl['M0b_LogisticReg']['metrics']['macro_f1']:.2f}", f"{cl['M0b_LogisticReg']['metrics']['roc_auc']:.4f}", f"{cl['M0b_LogisticReg']['backtest']['sharpe_ratio']:.2f}", f"{cl['M0b_LogisticReg']['backtest']['cum_return_pct']:.2f}%", f"{cl['M0b_LogisticReg']['backtest']['max_drawdown_pct']:.2f}%"],
        ["M1 BaselineLSTM", f"{n1h['M1_BaselineLSTM']['params']:,}", _fmt_ms(n1h["M1_BaselineLSTM"], "directional_accuracy"), _fmt_ms(n1h["M1_BaselineLSTM"], "macro_f1"), _fmt_ms(n1h["M1_BaselineLSTM"], "roc_auc", 4), _fmt_bs(n1h["M1_BaselineLSTM"], "sharpe_ratio"), f"+{_fmt_bs(n1h['M1_BaselineLSTM'], 'cum_return_pct')}%", f"{_fmt_bs(n1h['M1_BaselineLSTM'], 'max_drawdown_pct')}%"],
        ["M2 Conv1DLSTM", f"{n1h['M2_Conv1DLSTM']['params']:,}", _fmt_ms(n1h["M2_Conv1DLSTM"], "directional_accuracy"), _fmt_ms(n1h["M2_Conv1DLSTM"], "macro_f1"), _fmt_ms(n1h["M2_Conv1DLSTM"], "roc_auc", 4), _fmt_bs(n1h["M2_Conv1DLSTM"], "sharpe_ratio"), f"+{_fmt_bs(n1h['M2_Conv1DLSTM'], 'cum_return_pct')}%", f"{_fmt_bs(n1h['M2_Conv1DLSTM'], 'max_drawdown_pct')}%"],
        ["M3 CandlestickCNN2D", f"{n1h['M3_CandlestickCNN2D']['params']:,}", _fmt_ms(n1h["M3_CandlestickCNN2D"], "directional_accuracy"), _fmt_ms(n1h["M3_CandlestickCNN2D"], "macro_f1"), _fmt_ms(n1h["M3_CandlestickCNN2D"], "roc_auc", 4), _fmt_bs(n1h["M3_CandlestickCNN2D"], "sharpe_ratio"), f"+{_fmt_bs(n1h['M3_CandlestickCNN2D'], 'cum_return_pct')}%", f"{_fmt_bs(n1h['M3_CandlestickCNN2D'], 'max_drawdown_pct')}%"],
        ["M4 CandleFusionNet", f"{n1h['M4_CandleFusionNet']['params']:,}", _fmt_ms(n1h["M4_CandleFusionNet"], "directional_accuracy"), _fmt_ms(n1h["M4_CandleFusionNet"], "macro_f1"), _fmt_ms(n1h["M4_CandleFusionNet"], "roc_auc", 4), _fmt_bs(n1h["M4_CandleFusionNet"], "sharpe_ratio"), f"+{_fmt_bs(n1h['M4_CandleFusionNet'], 'cum_return_pct')}%", f"{_fmt_bs(n1h['M4_CandleFusionNet'], 'max_drawdown_pct')}%"],
        ["Buy & Hold (Ref.)", "—", "—", "—", "—", f"{n1h['M1_BaselineLSTM']['buy_hold_sharpe']:.2f}", f"{n1h['M1_BaselineLSTM']['buy_hold_return_pct']:.2f}%", f"{n1h['M1_BaselineLSTM']['buy_hold_max_dd_pct']:.2f}%"],
    ]
    add_para(doc, "Tabel 1: Evaluasi Komparatif Apple-to-Apple pada Held-Out Test Set 1H XAU/USD (n=1.695 bar, r=5 seed, biaya transaksi 2,5 bps).", bold_prefix="", italic=False, space_after=2.0)
    add_styled_table(
        doc,
        ["Model", "Param", "DA (%)", "Macro-F1 (%)", "ROC-AUC", "Sharpe", "Return (%)", "Max DD (%)"],
        t1_rows,
        [3.1, 1.4, 2.1, 2.1, 2.2, 1.8, 2.1, 1.8],
        7.8,
    )

    if is_final:
        add_figure(
            doc,
            ctx["fig_dir"] / "fig3_model_comparison.png",
            "Gambar 3: Perbandingan Directional Accuracy, Macro-F1, dan ROC-AUC antar model pada Test Set 1H XAU/USD (Mean ± 95% CI, r=5).",
            width_inches=6.0,
        )
        add_figure(
            doc,
            ctx["fig_dir"] / "fig4_equity_curve.png",
            "Gambar 4: Kurva ekuitas dan drawdown pada Held-Out Test Set 1H XAU/USD (seed median-AUC, biaya transaksi 2,5 bps).",
            width_inches=6.0,
        )

    # Tabel 2: Ringkasan Exp 2, 3, 4 & Latensi
    t2_rows = [
        ["Uji Statistik 1H: M3 vs M1 (ROC-AUC)", f"M1={n1h['M1_BaselineLSTM']['metrics_summary']['roc_auc']['mean']:.4f}", f"M3={n1h['M3_CandlestickCNN2D']['metrics_summary']['roc_auc']['mean']:.4f}", f"+0,0248 (p={st1['M3_CandlestickCNN2D_vs_M1']['roc_auc']['t_pvalue']:.4f})", "H0 ditolak (alpha=0,05); ensemble AUC M3=0,5274."],
        ["Uji Statistik 1H: M4 vs M1 (Macro-F1 / AUC)", f"F1={n1h['M1_BaselineLSTM']['metrics_summary']['macro_f1']['mean']:.2f}%", f"F1={n1h['M4_CandleFusionNet']['metrics_summary']['macro_f1']['mean']:.2f}%", f"+2,90% F1 (p={st1['M4_CandleFusionNet_vs_M1']['macro_f1']['t_pvalue']:.4f})", "H0 tak tertolak di 1H; M4 paling seimbang (F1 tertinggi)."],
        ["Ablasi M4 (Full vs NoMorph vs Concat, 1H)", f"Concat AUC={ab['M4_Concat']['metrics_summary']['roc_auc']['mean']:.4f}", f"Full AUC={ab['M4_Full']['metrics_summary']['roc_auc']['mean']:.4f}", f"Sharpe {ab['M4_Full']['backtest_summary']['sharpe_ratio']['mean']:.2f} vs {ab['M4_Concat']['backtest_summary']['sharpe_ratio']['mean']:.2f}", "Gate GMU meningkatkan Sharpe (+0,36) & Macro-F1 (+1,57%)."],
        ["Sensitivitas Lookback L ∈ {12, 24, 48} (M4)", f"L=12 AUC={lb['12']['M4_CandleFusionNet']['metrics_summary']['roc_auc']['mean']:.4f}", f"L=48 AUC={lb['48']['M4_CandleFusionNet']['metrics_summary']['roc_auc']['mean']:.4f}", f"L=24 Sharpe={lb['24']['M4_CandleFusionNet']['backtest_summary']['sharpe_ratio']['mean']:.2f}", "L=24 optimal secara ekonomi; L=48 AUC tertinggi (0,5105)."],
        ["Walk-Forward 3-Fold 1H (M4 vs M1, n=9)", f"M1 std AUC={wf['pooled_summary']['M1_BaselineLSTM']['roc_auc']['std']:.4f}", f"M4 std AUC={wf['pooled_summary']['M4_CandleFusionNet']['roc_auc']['std']:.4f}", f"M4 Sharpe={wf['pooled_summary']['M4_CandleFusionNet']['sharpe_ratio']['mean']:.2f}", "M4 memiliki varians AUC lintas-rezim terkecil (0,0099)."],
        ["Lintas-Timeframe 1D (M2 & M4 vs M1, r=5)", f"M1 AUC={n1d['M1_BaselineLSTM']['metrics_summary']['roc_auc']['mean']:.4f} (Ret -3,19%)", f"M2 AUC={n1d['M2_Conv1DLSTM']['metrics_summary']['roc_auc']['mean']:.4f} | M4 Ret +{n1d['M4_CandleFusionNet']['backtest_summary']['cum_return_pct']['mean']:.2f}%", "M2 F1 48,40%; M4 Sharpe 0,60", "Morfologi & fusi mengungguli M1 di timeframe harian (1D)."],
        ["Latensi Inferensi Tunggal (RTX 4050 CUDA)", f"M1={lat['M1_BaselineLSTM']['single_mean_ms']:.2f} ms", f"M3={lat['M3_CandlestickCNN2D']['single_mean_ms']:.2f} ms | M4={lat['M4_CandleFusionNet']['single_mean_ms']:.2f} ms", "M3=25.481 cps | M4=8.823 cps", "Semua model jauh di bawah batas real-time 1H (<10 ms)."],
    ]
    add_para(doc, "Tabel 2: Ringkasan Uji Statistik, Studi Ablasi, Walk-Forward 3-Fold, Generalisasi 1D, dan Latensi Inferensi.", space_after=2.0)
    add_styled_table(
        doc,
        ["Eksperimen / Metrik", "Baseline / Pembanding", "Kandidat / Usulan", "Delta / Signifikansi", "Interpretasi Kausal"],
        t2_rows,
        [3.6, 3.0, 3.5, 2.8, 3.7],
        7.8,
    )

    if is_final:
        add_figure(
            doc,
            ctx["fig_dir"] / "fig5_latency_tradeoff.png",
            "Gambar 5: Trade-off ROC-AUC vs latensi inferensi tunggal serta distribusi boxplot latensi per candle (M1–M4).",
            width_inches=6.0,
        )
        add_figure(
            doc,
            ctx["fig_dir"] / "fig6_ablation_walkforward.png",
            "Gambar 6: (a) Hasil studi ablasi M4 CandleFusionNet; (b) Stabilitas ROC-AUC pada Walk-Forward 3-Fold kronologis (1H).",
            width_inches=6.0,
        )

        # BAB IV khusus Final Mini Proposal / Mini Paper
        add_h1(doc, "4 BAB IV: PEMBAHASAN, KESIMPULAN, & KETERBATASAN")
        add_para(
            doc,
            f"Temuan empiris di bawah protokol bebas kebocoran data membuktikan bahwa performa model prediksi XAU/USD bersifat bergantung rezim dan sangat jauh dari klaim semu >85% yang sering muncul akibat data leakage [12]. Pada Test set 1H yang mengalami pembalikan tren ke rezim Bearish ({100-s1h['test_bull_pct']:.2f}% Bearish, Buy-and-Hold -19,74%), pembacaan citra candlestick oleh M3 (2D-CNN) menghasilkan daya pisah probabilitas terbaik (ROC-AUC = {n1h['M3_CandlestickCNN2D']['metrics_summary']['roc_auc']['mean']:.4f}, p = {st1['M3_CandlestickCNN2D_vs_M1']['roc_auc']['t_pvalue']:.4f} vs M1) serta Sharpe Ratio tertinggi ({n1h['M3_CandlestickCNN2D']['backtest_summary']['sharpe_ratio']['mean']:.2f}) dengan efisiensi latensi {lat['M3_CandlestickCNN2D']['single_mean_ms']:.2f} ms/candle. Sebaliknya, pada timeframe harian (1D) yang memiliki pola multi-bar lebih bersih, penambahan fitur morfologi candlestick pada M2 (1D-CNN-LSTM) dan fusi multimodal M4 (CandleFusionNet) mengungguli M1 Baseline LSTM (M2 AUC 0,5180 vs 0,4836; M4 Return +24,58% vs -3,19%). Untuk menjawab kebingungan awal pemilihan metode: pada trading intraday 1H dengan latensi rendah, 2D-CNN pembaca candlestick (M3) paling optimal, sedangkan untuk ketahanan lintas-fold dan timeframe harian (1D), M2 atau M4 lebih unggul.",
        )
        add_para(
            doc,
            f"(1) Probabilitas keluaran BCE dengan pos_weight pada rezim yang bergeser (Train bullish -> Test bearish 1H) menyebabkan potongan keras p=0,50 cenderung konservatif (Macro-F1 35–39%), sehingga agenda lanjutan perlu menguji kalibrasi temperatur adaptif-rezim; (2) Pengujian memakai proxy GC=F dan biaya spread tetap 2,5 bps tanpa fitur berita/makroekonomi; (3) Repositori publik GitHub ({GITHUB_REPO_URL}) beserta 24 sidik jari SHA-256 (SHA256SUMS.txt) menjamin keterulangan dan verifikasi implementasi secara penuh.",
            bold_prefix="Keterbatasan & Etika Reproducibility: ",
        )
    else:
        add_h1(doc, "4 ETIKA PENELITIAN & REPRODUCIBILITY")
        add_para(
            doc,
            f"Seluruh kode, data GC=F, dan hasil dikelola dalam repositori Git terverifikasi (commit {ctx['git_hash']}) dengan berkas requirements.txt, skrip reproduksi otomatis reproduce_all.ps1, audit SHA256SUMS.txt, dan 100% bebas PII.",
        )

    # Daftar Pustaka
    add_h1(doc, "DAFTAR PUSTAKA")
    for p in VERIFIED_PAPERS:
        add_para(doc, p["ieee"], bold_prefix=f"[{p['id']}] ", justify=True, space_after=2.2)

    if is_final:
        doc.add_page_break()
        add_h1(doc, "LAMPIRAN A: REPOSITORI KODE, DATASET, DAN HASIL OUTPUT")
        add_para(
            doc,
            "Seluruh kode sumber, dataset historis bersih, hasil eksperimen mentah (JSON/CSV), enam grafik resolusi 300 DPI, skrip audit kebocoran data, serta log evaluasi dikemas terpusat dalam repositori Git lokal dan arsip bundel pengumpulan UAS berikut:",
        )
        repo_meta = [
            ["URL Repositori GitHub (Publik & Aktif)", f"{GITHUB_REPO_URL} (branch main, commit terverifikasi: {ctx['git_hash']})"],
            ["Repositori Git Lokal", f"project_xauusd/ (branch main, commit: {ctx['git_hash']})"],
            ["Arsip Bundel Pengumpulan (ZIP)", "Modul 15/Repository_Kode_dan_Output_project_xauusd_241524034.zip (dibangun bersih via git archive tanpa .venv/cache)"],
            ["Skrip Reproduksi & Dependensi", "reproduce_all.ps1 & requirements.txt (Python 3.11.9, PyTorch 2.6.0+cu124)"],
            ["Lisensi & Kepatuhan Data", "MIT License (LICENSE); data GC=F Yahoo Finance Chart API untuk riset akademik non-komersial"],
        ]
        add_styled_table(doc, ["Komponen Repositori", "Lokasi / Spesifikasi Terverifikasi"], repo_meta, [5.2, 11.4], 8.5)

        add_para(doc, "Tabel A.2: Tautan Langsung Verifikasi Implementasi & Anti-Leakage (Tindak Lanjut Peer-Review 241524051 – Muhammad Azzar MannalHadi).", space_after=2.0)
        verify_links = [
            ["src/dataset.py", f"{GITHUB_REPO_URL}/blob/main/src/dataset.py", "Split kronologis 70/15/15%, embargo L=24, scaler khusus Train"],
            ["src/features.py", f"{GITHUB_REPO_URL}/blob/main/src/features.py", "10 fitur teknikal + 6 morfologi kausal (t <= t)"],
            ["src/candle_renderer.py", f"{GITHUB_REPO_URL}/blob/main/src/candle_renderer.py", "Normalisasi citra candlestick 48×48 RGB per-window"],
            ["src/evaluate.py", f"{GITHUB_REPO_URL}/blob/main/src/evaluate.py", "Threshold tau Validation-only, backtest 2,5 bps, uji statistik"],
            ["tests/test_leakage.py", f"{GITHUB_REPO_URL}/blob/main/tests/test_leakage.py", "4 unit test otomatis anti-leakage (pytest)"],
            ["logs/pytest_leakage.log", f"{GITHUB_REPO_URL}/blob/main/logs/pytest_leakage.log", "Bukti eksekusi audit pytest 4 passed in 15.67s"],
            ["logs/evaluation_log.md", f"{GITHUB_REPO_URL}/blob/main/logs/evaluation_log.md", "Log evaluasi lengkap Exp 1–4, per-seed, & latensi GPU"],
            ["results/experiment_results.json", f"{GITHUB_REPO_URL}/blob/main/results/experiment_results.json", "Output mentah lengkap JSON Exp 1–4 & kurva ekuitas"],
            ["results/summary_tables.csv", f"{GITHUB_REPO_URL}/blob/main/results/summary_tables.csv", "Tabel ringkasan CSV Exp 1 (1H) & Exp 4 (1D)"],
            ["SHA256SUMS.txt", f"{GITHUB_REPO_URL}/blob/main/SHA256SUMS.txt", "24 sidik jari integritas kriptografis SHA-256"],
        ]
        add_styled_table(doc, ["Berkas", "Tautan Verifikasi GitHub", "Cakupan Audit / Fungsi"], verify_links, [3.6, 8.2, 4.8], 7.3)

        repo_tree = [
            ["data/fetch_data.py, xauusd_1h.csv, xauusd_1d.csv, data_metadata.json", "Pengambilan & dataset bersih GC=F 1H (11.488 bar) dan 1D (2.516 bar) + statistik awal"],
            ["src/features.py, candle_renderer.py, dataset.py", "10 fitur teknikal + 6 morfologi kausal, renderer 48×48 RGB per-window, split 70/15/15% embargo L=24"],
            ["src/models.py, evaluate.py, train_experiments.py", "Arsitektur M1–M4 (55K–149K param), uji t/Wilcoxon/McNemar, backtest 2,5 bps, runner GPU"],
            ["tests/test_leakage.py", "4 unit test anti-leakage (OHLC integrity, embargo, Train-only scaler, kausalitas citra)"],
            ["results/experiment_results.json, summary_tables.csv, figures/fig1..6.png", "Output lengkap Exp 1–4 per-seed, ringkasan CSV, dan 6 grafik 300 DPI"],
            ["logs/evaluation_log.md, logs/pytest_leakage.log", "Log evaluasi terstruktur Exp 1–4, per-seed, latensi GPU, dan log pytest 4/4 PASSED"],
            ["scripts/*.py, README.md, references.bib, SHA256SUMS.txt", "Generator 15 modul .docx, verifikator, 14 BibTeX ber-DOI, & 24 hash integritas SHA-256"],
        ]
        add_styled_table(doc, ["Berkas / Direktori", "Fungsi & Artefak Output"], repo_tree, [6.4, 10.2], 8.2)

        add_h1(doc, "LAMPIRAN B: LOG EVALUASI EKSPERIMEN, AUDIT KETERULANGAN, & REVISI PEER-REVIEW")
        add_para(
            doc,
            "Ringkasan log eksekusi resmi (tersimpan lengkap pada logs/evaluation_log.md dan logs/pytest_leakage.log) memastikan seluruh hasil pada Tabel 1–2 berasal langsung dari eksekusi GPU deterministik tanpa kebocoran data:",
        )
        log_rows = [
            ["Audit Unit Leakage (pytest -v tests/test_leakage.py)", "4 passed in 15.67s — test_ohlc_integrity_real_datasets, test_chronological_embargo_no_overlap, test_scaler_fit_only_on_train, test_features_and_candlestick_image_causality."],
            ["Lingkungan & Durasi Eksekusi GPU", f"Python {env['python']}, PyTorch {env['torch']}, {env['gpu_name']}, seeds {env['seeds_5']}, biaya {env['cost_bps']} bps, runtime total {env['total_runtime_s']} s."],
            ["Ringkasan Exp 1 (1H Test n=1.695, B&H -19,74%)", f"M3 2D-CNN: DA {n1h['M3_CandlestickCNN2D']['metrics_summary']['directional_accuracy']['mean']:.2f}%, AUC {n1h['M3_CandlestickCNN2D']['metrics_summary']['roc_auc']['mean']:.4f} (p={st1['M3_CandlestickCNN2D_vs_M1']['roc_auc']['t_pvalue']:.4f} vs M1), Sharpe {n1h['M3_CandlestickCNN2D']['backtest_summary']['sharpe_ratio']['mean']:.2f}, Ret +{n1h['M3_CandlestickCNN2D']['backtest_summary']['cum_return_pct']['mean']:.2f}%."],
            ["Ringkasan Exp 2–3 (Ablasi & Walk-Forward 1H)", f"Lookback L=48 M4 AUC={lb['48']['M4_CandleFusionNet']['metrics_summary']['roc_auc']['mean']:.4f}; Walk-Forward 3-Fold M4 pooled AUC std={wf['pooled_summary']['M4_CandleFusionNet']['roc_auc']['std']:.4f} (paling stabil)."],
            ["Ringkasan Exp 4 (1D Test n=349, B&H +10,97%)", f"M2 AUC={n1d['M2_Conv1DLSTM']['metrics_summary']['roc_auc']['mean']:.4f} (F1 48,40%, Ret +{n1d['M2_Conv1DLSTM']['backtest_summary']['cum_return_pct']['mean']:.2f}%); M4 Ret +{n1d['M4_CandleFusionNet']['backtest_summary']['cum_return_pct']['mean']:.2f}%."],
            ["Audit Checksum SHA-256 (SHA256SUMS.txt)", f"24 berkas terverifikasi SHA-256; prefiks dataset 1H={ctx['sha'].splitlines()[0][:16]}..., experiment_results.json tercatat lengkap."],
        ]
        add_styled_table(doc, ["Item Log Evaluasi & Audit", "Hasil Terukur & Terverifikasi"], log_rows, [5.4, 11.2], 8.3)

        add_para(doc, f"Log Revisi Berdasarkan Peer-Review (Reviewer: {REVIEWER_NAME}, Modul 12):", space_after=2.0)
        pr_rev_rows = [
            ["1. Bukti masalah nyata?", "Ya", "Dipertahankan kuantitatif di BAB I & Tabel 1–2 (1H & 1D)."],
            ["2. RQ selaras metode?", "Ya", "Dipertahankan 1-ke-1 dengan Exp 1–4 & statistik alpha=0,05."],
            ["3. Novelty eksplisit?", "Ya", "Ditegaskan pada BAB II.2 & Ringkasan Eksekutif."],
            ["4. Risiko data leakage?", "Tidak (Perlu verifikasi repo)", f"REVISI SELESAI: Repositori publik diaktifkan di {GITHUB_REPO_URL} beserta tautan langsung ke file anti-leakage pada Tabel A.2 (src/dataset.py, src/features.py, src/candle_renderer.py, src/evaluate.py, tests/test_leakage.py), log pytest 4/4 PASSED, dan SHA256SUMS.txt."],
        ]
        add_styled_table(doc, ["Kriteria Peer-Review", "Status", "Tindak Lanjut Revisi di Modul 14 & 15"], pr_rev_rows, [3.8, 3.0, 9.8], 8.1)

        add_h1(doc, "LAMPIRAN C: RINGKASAN RESEARCH CANVAS (22 KOMPONEN)")
        add_para(
            doc,
            "Sesuai pedoman pengumpulan berkas final UAS (Halaman 19 Buku Panduan), berikut ringkasan 22 komponen Research Canvas (lembar 1 halaman format lanskap beserta Log Peer-Review tersedia pada Modul 12/Modul_12_Integrasi_Final_Research_Canvas_241524034.docx):",
        )
        canvas_summary = [
            ["1–3. Topik, Masalah & Bukti", f"Prediksi arah XAU/USD (1H & 1D); GC=F 1H (n={m1h['clean_rows']:,}) wick {m1h['mean_wick_share_pct']}%, ilusi R² {m1h['persistence_price_r2']} vs DA {m1h['persistence_dir_acc_pct']}%, lag-1 autocorr {m1h['lag1_return_autocorr']}."],
            ["4–5. Tujuan & RQ1–RQ3", "Evaluasi apple-to-apple M0–M4 & CandleFusionNet bebas leakage (RQ1: 1H benchmark; RQ2: ablasi, lookback L, WF 3-Fold, 1D; RQ3: backtest 2,5 bps & latensi)."],
            ["6–9. Literatur, Teori, Gap & Novelty", "14 artikel primer ber-DOI (71,4% terbit 2022–2026); gap komparasi adil 2D-CNN vs LSTM vs fusi GMU; novelty arsitektur CandleFusionNet + audit pytest 4/4."],
            ["10–13. Variabel, Hipotesis & Desain", "10 teknikal + 6 morfologi + citra 48×48; r=5 seed, alpha=0,05, AdamW lr=1e-3; Controlled Computational Experiment."],
            ["14–18. Dataset, Kontrol & Etika", f"GC=F 1H={m1h['clean_rows']:,}, 1D={m1d['clean_rows']:,} (70/15/15% embargo L=24), scaler khusus Train, bebas PII, GitHub {GITHUB_REPO_URL} (commit {ctx['git_hash']}) & SHA256SUMS.txt."],
            ["19–22. Hasil, Diskusi & Agenda", f"1H dimenangkan M3 2D-CNN (AUC 0,5262, p=0,0128, Sharpe 3,17, 1,36 ms); 1D dimenangkan M2/M4 (+23,66%/+24,58%). Agenda: kalibrasi probabilitas & perluasan makro/sentimen."],
        ]
        add_styled_table(doc, ["Kelompok Komponen Canvas (1–22)", "Ringkasan Terintegrasi"], canvas_summary, [5.0, 11.6], 8.3)


def build_modul_13(ctx: dict) -> Path:
    doc = create_polban_doc(
        header_left="Mini Proposal Penelitian (Draf Modul 13) — 25TI3102 Metodologi Penelitian",
        font_size_pt=10.5,
    )
    _build_proposal_body(doc, ctx, is_final=False)
    out = WORKSPACE / "Modul 13" / "Modul_13_Draf_Mini_Proposal_Penelitian_241524034.docx"
    doc.save(str(out))
    return out


def build_modul_14(ctx: dict) -> Path:
    m1h = ctx["meta"]["datasets"]["xauusd_1h"]
    m1d = ctx["meta"]["datasets"]["xauusd_1d"]
    n1h = ctx["exp"]["exp1_1h_neural"]
    n1d = ctx["exp"]["exp4_1d_neural"]
    lat = ctx["exp"]["latency_benchmark"]
    st3 = ctx["exp"]["exp1_stats_vs_m1"]["M3_CandlestickCNN2D_vs_M1"]

    doc = create_polban_doc(header_left="Modul 14 — Simulasi Presentasi & Pertahanan (Defense) Proposal")
    add_banner_title(
        doc,
        "MODUL 14 — PRAKTIKUM METODOLOGI PENELITIAN (25TI3102)",
        "Simulasi Presentasi & Pertahanan (Defense) Proposal",
        "Dek Presentasi 10 Slide (Alokasi 10 Menit + 10 Menit Q&A) & Bank Tanya-Jawab Penguji",
    )
    add_identity_box(
        doc,
        "Minggu Ke-15",
        "Mahasiswa mampu mempresentasikan dan mempertahankan argumentasi metodologi penelitian di depan panel penguji.",
        "6,00%",
    )

    add_h1(doc, "1. Rancangan 10 Slide Presentasi Ilmiah (10 Menit)")
    slides = [
        ("Slide 1 — Judul & Identitas (0:00–0:45)", f"Judul: {RESEARCH_TITLE_ID}\nPeneliti: {STUDENT_NAME} ({STUDENT_NIM}) | D4 Teknik Informatika JTK POLBAN.\nSpeaker Note: Perkenalkan topik perbandingan apple-to-apple LSTM, 1D-CNN-LSTM, 2D-CNN Candlestick, dan CandleFusionNet pada XAU/USD bebas kebocoran data."),
        ("Slide 2 — Latar Belakang & Bukti Masalah Empiris (0:45–1:45)", f"Fakta GC=F 1H (n={m1h['clean_rows']:,}): (1) Rata-rata {m1h['mean_wick_share_pct']}% rentang candle adalah sumbu/wick yang diabaikan input Close; (2) Ilusi R² persistence {m1h['persistence_price_r2']} vs DA {m1h['persistence_dir_acc_pct']}%; (3) Autokorelasi lag-1 {m1h['lag1_return_autocorr']} & lonjakan ATR hingga 6,6×.\nSpeaker Note: Tekankan bahwa studi sebelumnya sering terdistorsi data leakage dan R² palsu."),
        ("Slide 3 — Rumusan Masalah, RQ1–RQ3 & Tujuan (1:45–2:45)", "RQ1: Komparasi apple-to-apple M0–M4 di 1H.\nRQ2: Ablasi GMU/morfologi, Walk-Forward 3-Fold & lintas-timeframe 1D.\nRQ3: Backtest spread 2,5 bps vs Buy&Hold & trade-off latensi.\nSpeaker Note: Jelaskan hukum 'RQ menentukan Metode'."),
        ("Slide 4 — State-of-the-Art & Research Gap (2:45–3:45)", "14 Artikel Primer Terverifikasi DOI (71,4% terbit 2022–2026): Gold DL [1]–[5], Candlestick CNN/Fusion [6]–[11], Leakage/Backtest [12]–[14].\nGap: Belum ada benchmark terkontrol bebas leakage pada XAU/USD antara 2D-CNN candlestick, LSTM bermorfologi, dan fusi GMU."),
        ("Slide 5 — Metodologi, Partisi Embargo & Arsitektur M4 (3:45–5:15)", f"Partisi kronologis 70/15/15% + Embargo gap L=24 bar; Scaler khusus Train; 10 fitur dasar + 6 morfologi + citra 48×48 RGB per-window; Audit Pytest 4/4 PASSED. Implementasi dapat diverifikasi langsung di {GITHUB_REPO_URL} (src/dataset.py, src/candle_renderer.py, tests/test_leakage.py).\nArsitektur M1 (55K), M2 (73K), M3 (61K), M4 CandleFusionNet (149K, GMU)."),
        ("Slide 6 — Analysis Plan & Protokol Uji (5:15–6:00)", "r=5 seed {42,102,202,302,402}; Paired t-test, Wilcoxon, McNemar (alpha=0,05); Backtest Long/Flat/Short spread 2,5 bps (tau disetel di Val); Benchmark CUDA RTX 4050."),
        ("Slide 7 — Hasil Utama 1H Apple-to-Apple (6:00–7:15)", f"M3 2D-CNN tertinggi ROC-AUC ({n1h['M3_CandlestickCNN2D']['metrics_summary']['roc_auc']['mean']:.4f}, p={st3['roc_auc']['t_pvalue']:.4f} vs M1) & Sharpe ({n1h['M3_CandlestickCNN2D']['backtest_summary']['sharpe_ratio']['mean']:.2f}, Ret +{n1h['M3_CandlestickCNN2D']['backtest_summary']['cum_return_pct']['mean']:.2f}% vs Buy&Hold -19,74%).\nM4 unggul Macro-F1 ({n1h['M4_CandleFusionNet']['metrics_summary']['macro_f1']['mean']:.2f}%)."),
        ("Slide 8 — Hasil Ablasi, Walk-Forward & Lintas-Timeframe 1D (7:15–8:30)", f"Walk-Forward 3-Fold: M4 varians AUC terkecil (std=0,0099). Pada 1D ({m1d['clean_rows']:,} bar): M2 (AUC 0,5180, F1 48,40%) dan M4 (Return +{n1d['M4_CandleFusionNet']['backtest_summary']['cum_return_pct']['mean']:.2f}%) mengungguli M1 (-3,19%)."),
        ("Slide 9 — Trade-off Komputasi & Efisiensi Latensi (8:30–9:15)", f"M1: {lat['M1_BaselineLSTM']['single_mean_ms']:.2f} ms | M3: {lat['M3_CandlestickCNN2D']['single_mean_ms']:.2f} ms (25.481 cps) | M2: {lat['M2_Conv1DLSTM']['single_mean_ms']:.2f} ms | M4: {lat['M4_CandleFusionNet']['single_mean_ms']:.2f} ms (8.823 cps). Semua layak real-time 1H."),
        ("Slide 10 — Kontribusi, Kesimpulan & Reproducibility (9:15–10:00)", f"Kesimpulan jujur: M3 terbaik untuk intraday 1H; M2/M4 lebih unggul di 1D. Repositori publik GitHub: {GITHUB_REPO_URL} (branch main, commit {ctx['git_hash']}) + SHA256SUMS.txt + reproduce_all.ps1."),
    ]
    add_styled_table(doc, ["Nomor & Judul Slide", "Isi Visual & Speaker Notes (10 Menit)"], slides, [4.6, 12.0], 8.6)

    add_h1(doc, "2. Visualisasi Utama untuk Dek Presentasi")
    add_figure(doc, ctx["fig_dir"] / "fig3_model_comparison.png", "Slide 7 Visual: Perbandingan DA, Macro-F1, dan ROC-AUC (1H).", width_inches=5.6)
    add_figure(doc, ctx["fig_dir"] / "fig4_equity_curve.png", "Slide 7 Visual: Kurva ekuitas pasca-spread 2,5 bps (1H Test Set).", width_inches=5.6)
    add_figure(doc, ctx["fig_dir"] / "fig6_ablation_walkforward.png", "Slide 8 Visual: Ablasi M4 dan stabilitas Walk-Forward 3-Fold.", width_inches=5.6)

    add_h1(doc, "3. Bank Tanya-Jawab Pertahanan Proposal (10 Pertanyaan Penguji)")
    qa_rows = [
        ["1. Mengapa memakai GC=F dan bukan data broker MT5?", "GC=F adalah kontrak berjangka emas COMEX yang terbuka, publik, dan dapat diunduh ulang siapa saja lewat API Yahoo tanpa kunci berbayar atau broker tertutup, sehingga menjamin reproducibility 100%."],
        ["2. Mengapa akurasi hanya ~53% padahal paper lain mengklaim 80–90%?", "Klaim 80–90% umumnya muncul dari regresi level harga (ilusi R² >0,999 seperti pada M0a kami) atau data leakage (scaler/split tercampur). Pada rezim Test 1H bebas leakage dengan autokorelasi -0,0319, 53–54% + AUC 0,526 sudah cukup menghasilkan Sharpe +3,17 pasca-spread."],
        ["3. Mengapa Macro-F1 di 1H sekitar 35–39%?", "Karena Test set 1H mengalami pergeseran rezim Bearish (53,45% Bearish) sementara data Train didominasi reli emas 2024–2026; pada batas keras p=0,50 model lebih banyak memprediksi turun. Namun peringkat probabilitas (ROC-AUC) dan ambang tau terkalibrasi di Val tetap efektif."],
        ["4. Mengapa M4 tidak mengalahkan M3 di 1H?", "Kami melaporkannya secara jujur: kapasitas parameter M4 yang lebih besar (149K) sedikit lebih rentan terhadap derau intraday dibanding M3 yang ringkas (61K), namun M4 unggul menjaga keseimbangan Macro-F1 di 1H, varians Walk-Forward terkecil (0,0099), dan return tertinggi di 1D (+24,58%)."],
        ["5. Bagaimana memastikan citra candlestick tidak bocor harga masa depan?", "Setiap citra 48×48 dinormalisasi sumbu vertikalnya ketat terhadap [min(Low), max(High)] dalam jendela L=24 bar tersebut saja, plus uji unit test_features_and_candlestick_image_causality memverifikasi mutasi bar masa depan tidak mengubah 1 piksel pun."],
        ["6. Apakah tuning threshold tau menyentuh Test set?", "Tidak. Nilai tau ∈ {0,00..0,05} dipilih otomatis memaksimalkan Validation Sharpe Ratio dengan syarat >=20 transaksi, lalu dibekukan saat dievaluasi di Test set."],
        ["7. Apakah biaya spread 2,5 bps cukup realistis untuk XAU/USD?", "Ya. 2,5 bps (0,025%) setara ~0,75–1,00 USD/oz pada harga emas 3.000–4.000 USD/oz, mencerminkan spread + komisi broker ECN ritel maupun institusional."],
        ["8. Mengapa memilih 48×48 piksel dan bukan 224×224 seperti ResNet?", "Pada jendela 24 candlestick, 48×48 memberi lebar 2 piksel/candle yang tajam dan cepat (~78 MB RAM total, latensi 1,36 ms) sekaligus menjaga jumlah parameter M3 (61K) sebanding (apple-to-apple) dengan M1 LSTM (55K)."],
        ["9. Bagaimana keterbatasan penelitian ini untuk Skripsi/TA nanti?", "Belum memasukkan variabel fundamental/sentimen berita makro (FOMC, DXY) serta kalibrasi probabilitas adaptif antar-rezim; keduanya menjadi agenda pengembangan langsung pada TA."],
        ["10. Bagaimana penguji memverifikasi keaslian angka & implementasi anti-leakage?", f"Buka {GITHUB_REPO_URL} atau jalankan: git clone {GITHUB_REPO_URL}.git ; lalu periksa src/dataset.py, src/candle_renderer.py, jalankan pytest -v tests/test_leakage.py (4/4 PASSED), .\\reproduce_all.ps1, serta cocokkan SHA256SUMS.txt (commit {ctx['git_hash']})."],
    ]
    add_styled_table(doc, ["Pertanyaan Kritis Panel Penguji", "Jawaban Ilmiah Berbasis Bukti"], qa_rows, [5.4, 11.2], 8.5)

    add_h1(doc, "4. Log Revisi Berdasarkan Masukan Peer-Review (Modul 12 -> Final Modul 15)")
    add_para(
        doc,
        f"Hasil peer-review pada dokumen kompilasi Modul 12 oleh {REVIEWER_NAME} telah ditindaklanjuti sepenuhnya untuk persiapan presentasi Modul 14 dan naskah final Modul 15:",
    )
    rev_m14 = [
        ["1. Masalah didukung bukti nyata?", "Ya", "Bukti GC=F 1H/1D (wick, autocorr, R² persistence) dan bias studi terdahulu dipertahankan pada Slide 2."],
        ["2. RQ selaras dengan metode?", "Ya", "Pemetaan RQ1–RQ3 ke benchmark, ablasi, WF 3-Fold, 1D, backtest 2,5 bps, dan latensi diperjelas pada Slide 3 & 6."],
        ["3. Novelty dinyatakan eksplisit?", "Ya", "Fokus protokol apple-to-apple bebas leakage & GMU CandleFusionNet ditegaskan pada Slide 4–5."],
        ["4. Risiko data leakage?", "Tidak — \"Verifikasi implementasi pada repositori tetap diperlukan\"", f"REVISI: Repositori project_xauusd/ dipublikasikan ke {GITHUB_REPO_URL} (branch main, commit {ctx['git_hash']}); Slide 5, Slide 10, Q&A #10, serta Tabel A.2 Modul 15 memuat tautan langsung ke src/dataset.py, src/features.py, src/candle_renderer.py, src/evaluate.py, tests/test_leakage.py, dan logs/pytest_leakage.log."],
    ]
    add_styled_table(doc, ["Kriteria Evaluasi", "Status Review", "Tindak Lanjut Revisi (Modul 14 & 15)"], rev_m14, [3.8, 3.6, 9.2], 8.3)

    out = WORKSPACE / "Modul 14" / "Modul_14_Simulasi_Presentasi_dan_Defense_Proposal_241524034.docx"
    doc.save(str(out))
    return out


def build_modul_15(ctx: dict) -> Path:
    doc = create_polban_doc(
        header_left="Mini Proposal Penelitian — 25TI3102 Metodologi Penelitian",
        font_size_pt=10.2,
    )
    _build_proposal_body(doc, ctx, is_final=True)
    out = WORKSPACE / "Modul 15" / "Mini_Proposal_Penelitian_241524034.docx"
    doc.save(str(out))
    return out

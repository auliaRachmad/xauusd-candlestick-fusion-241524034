"""
Companion Peer-Review Compilation Builder for Modul 12 (.docx).
Produces Modul 12/Modul_12_Kompilasi_Peer_Review_241524034.docx matching the
sequential Modul 1..12 portrait format + 2-column light-blue Research Canvas +
blank Peer-Review form for classmate review.

Does NOT overwrite Modul_12_Integrasi_Final_Research_Canvas_241524034.docx.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Inches, Pt, RGBColor

SCRIPTS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS_DIR))

from docx_helpers import (  # noqa: E402
    RESEARCH_TITLE_ID,
    STUDENT_NAME,
    STUDENT_NIM,
    VERIFIED_PAPERS,
    WORKSPACE,
    load_context,
)

BLACK_RGB = RGBColor(0x00, 0x00, 0x00)
DARK_RGB = RGBColor(0x1E, 0x29, 0x3B)
MUTED_RGB = RGBColor(0x47, 0x55, 0x69)
LINK_RGB = RGBColor(0x11, 0x55, 0xCC)

CANVAS_BLUE_HEX = "B4C6E7"
HEADER_GRAY_HEX = "E2E8F0"
BORDER_BLACK_HEX = "334155"


def _set_cell_shading(cell, fill_hex: str) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    for old in tcPr.findall(qn("w:shd")):
        tcPr.remove(old)
    tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>'))


def _set_cell_margins(cell, top=80, bottom=80, left=110, right=110) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    for old in tcPr.findall(qn("w:tcMar")):
        tcPr.remove(old)
    tcMar = OxmlElement("w:tcMar")
    for side, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def _set_table_borders(table, border_hex: str = BORDER_BLACK_HEX) -> None:
    tblPr = table._tbl.tblPr
    for old in tblPr.findall(qn("w:tblBorders")):
        tblPr.remove(old)
    tblPr.append(
        parse_xml(
            f'<w:tblBorders {nsdecls("w")}>'
            f'<w:top w:val="single" w:sz="6" w:space="0" w:color="{border_hex}"/>'
            f'<w:bottom w:val="single" w:sz="6" w:space="0" w:color="{border_hex}"/>'
            f'<w:left w:val="single" w:sz="6" w:space="0" w:color="{border_hex}"/>'
            f'<w:right w:val="single" w:sz="6" w:space="0" w:color="{border_hex}"/>'
            f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="{border_hex}"/>'
            f'<w:insideV w:val="single" w:sz="4" w:space="0" w:color="{border_hex}"/>'
            f"</w:tblBorders>"
        )
    )


def _set_borderless(table) -> None:
    tblPr = table._tbl.tblPr
    for old in tblPr.findall(qn("w:tblBorders")):
        tblPr.remove(old)
    tblPr.append(
        parse_xml(
            f'<w:tblBorders {nsdecls("w")}>'
            f'<w:top w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
            f'<w:bottom w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
            f'<w:left w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
            f'<w:right w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
            f'<w:insideH w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
            f'<w:insideV w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
            f"</w:tblBorders>"
        )
    )


def _set_row_cant_split(row) -> None:
    trPr = row._tr.get_or_add_trPr()
    if trPr.find(qn("w:cantSplit")) is None:
        trPr.append(OxmlElement("w:cantSplit"))


def _set_row_min_height(row, height_cm: float) -> None:
    trPr = row._tr.get_or_add_trPr()
    trH = OxmlElement("w:trHeight")
    trH.set(qn("w:val"), str(int(height_cm * 567)))
    trH.set(qn("w:hRule"), "atLeast")
    trPr.append(trH)


def _set_repeat_header(row) -> None:
    trPr = row._tr.get_or_add_trPr()
    if trPr.find(qn("w:tblHeader")) is None:
        trPr.append(OxmlElement("w:tblHeader"))


def _add_page_number_field(run) -> None:
    for xml in (
        r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls("w"),
        r'<w:instrText %s xml:space="preserve"> PAGE </w:instrText>' % nsdecls("w"),
        r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls("w"),
        r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls("w"),
    ):
        run._r.append(parse_xml(xml))


def _create_doc() -> Document:
    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(2.0)
    sec.bottom_margin = Cm(2.0)
    sec.left_margin = Cm(2.2)
    sec.right_margin = Cm(2.2)

    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = DARK_RGB
    normal.paragraph_format.space_after = Pt(4)
    normal.paragraph_format.line_spacing = 1.15

    hp = sec.header.paragraphs[0]
    hp.paragraph_format.space_after = Pt(2)
    rh = hp.add_run(f"25TI3102 Metodologi Penelitian — Kompilasi Peer-Review (Modul 01–12)\t\t{STUDENT_NAME} ({STUDENT_NIM})")
    rh.font.name = "Calibri"
    rh.font.size = Pt(8.5)
    rh.font.color.rgb = MUTED_RGB

    fp = sec.footer.paragraphs[0]
    fp.paragraph_format.space_before = Pt(2)
    rf1 = fp.add_run("Program Studi D4 Teknik Informatika — JTK POLBAN\t\tHalaman ")
    rf1.font.name = "Calibri"
    rf1.font.size = Pt(8.5)
    rf1.font.color.rgb = MUTED_RGB
    rpg = fp.add_run()
    rpg.font.name = "Calibri"
    rpg.font.size = Pt(8.5)
    rpg.font.color.rgb = MUTED_RGB
    _add_page_number_field(rpg)
    return doc


def _add_divider(doc: Document) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(6)
    p._p.get_or_add_pPr().append(
        parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="8" w:space="1" w:color="1E293B"/></w:pBdr>')
    )


def _add_section_title(doc: Document, title: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(title)
    r.bold = True
    r.font.size = Pt(11.5)
    r.font.color.rgb = BLACK_RGB


def _add_p(doc: Document, text: str = "", bold_prefix: str = "", italic: bool = False, justify: bool = True, sa: float = 4.0, left_cm: float = 0.0) -> None:
    p = doc.add_paragraph()
    if justify:
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_after = Pt(sa)
    if left_cm > 0:
        p.paragraph_format.left_indent = Cm(left_cm)
    if bold_prefix:
        rp = p.add_run(bold_prefix)
        rp.bold = True
    if text:
        r = p.add_run(text)
        r.italic = italic


def _add_subhead(doc: Document, text: str, left_cm: float = 0.0) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    if left_cm > 0:
        p.paragraph_format.left_indent = Cm(left_cm)
    r = p.add_run(text)
    r.bold = True


def _add_bullets(doc: Document, items: list[tuple[str, str] | str], left_cm: float = 0.6) -> None:
    for it in items:
        p = doc.add_paragraph(style="List Bullet")
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.space_after = Pt(2.5)
        p.paragraph_format.left_indent = Cm(left_cm)
        if isinstance(it, tuple):
            rp = p.add_run(it[0])
            rp.bold = True
            p.add_run(it[1])
        else:
            p.add_run(it)


def _add_table(doc: Document, headers: list[str], rows: list[list[str]], col_widths_cm: list[float], font_size: float = 9.2, bold_first_col: bool = True) -> None:
    tbl = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    _set_table_borders(tbl)
    _set_repeat_header(tbl.rows[0])
    _set_row_cant_split(tbl.rows[0])
    for j, h in enumerate(headers):
        c = tbl.rows[0].cells[j]
        c.width = Cm(col_widths_cm[j])
        _set_cell_shading(c, HEADER_GRAY_HEX)
        _set_cell_margins(c, 65, 65, 90, 90)
        c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = c.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(h)
        r.bold = True
        r.font.size = Pt(font_size)
    for row_data in rows:
        row = tbl.add_row() if False else tbl.rows[rows.index(row_data) + 1]
    for i, row_data in enumerate(rows):
        row = tbl.rows[i + 1]
        _set_row_cant_split(row)
        for j, val in enumerate(row_data):
            c = row.cells[j]
            c.width = Cm(col_widths_cm[j])
            _set_cell_margins(c, 60, 60, 90, 90)
            p = c.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            r = p.add_run(str(val))
            r.font.size = Pt(font_size)
            if j == 0 and bold_first_col:
                r.bold = True
    doc.add_paragraph().paragraph_format.space_after = Pt(3)


def _parse_ieee_paper(p: dict) -> dict:
    ieee = p["ieee"]
    m_doi = re.search(r"doi:\s*([^\s,]+)", ieee)
    doi = m_doi.group(1).rstrip(".") if m_doi else ""
    m_title = re.search(r'"([^"]+)"', ieee)
    title = m_title.group(1).rstrip(",") if m_title else p["cite_short"]
    authors = ieee.split('"')[0].strip().rstrip(",")
    after_q = ieee.split('"', 2)[-1].lstrip(", ").strip()
    venue = after_q.split(", doi:")[0].strip()
    return {
        "id": p["id"],
        "title": title,
        "doi_url": f"https://doi.org/{doi}" if doi else "",
        "authors": authors,
        "year": p["year"],
        "venue": venue,
        "tujuan": p["tujuan"],
        "metode": p["metode"],
        "dataset": p["dataset"],
        "gap": p["gap"],
    }


def build_peer_review_doc(ctx: dict) -> Path:
    m1h = ctx["meta"]["datasets"]["xauusd_1h"]
    m1d = ctx["meta"]["datasets"]["xauusd_1d"]
    s1h = ctx["exp"]["splits_info"]["1h"]
    s1d = ctx["exp"]["splits_info"]["1d"]
    cl = ctx["exp"]["exp1_1h_classical"]
    n1h = ctx["exp"]["exp1_1h_neural"]
    n1d = ctx["exp"]["exp4_1d_neural"]
    st1 = ctx["exp"]["exp1_stats_vs_m1"]
    st4 = ctx["exp"]["exp4_stats_m4_vs_m1"]
    ab = ctx["exp"]["exp2_ablation"]
    lb = ctx["exp"]["exp2_lookback"]
    wf = ctx["exp"]["exp3_walk_forward"]
    lat = ctx["exp"]["latency_benchmark"]
    env = ctx["exp"]["environment"]

    doc = _create_doc()

    # Header identity table matching sample PDF page 1
    id_tbl = doc.add_table(rows=3, cols=2)
    id_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    _set_borderless(id_tbl)
    id_rows = [
        ("Nama Mahasiswa / NIM:", f"{STUDENT_NAME}\t\t/ {STUDENT_NIM}"),
        ("Mata Kuliah:", "Metodologi Penelitian (25TI3102) — Semester 5 TA 2026/2027"),
        ("Topik/Domain Minat Riset:", "Financial Machine Learning, Computer Vision (Candlestick) & Algorithmic Trading (XAU/USD)"),
    ]
    for idx, (k, v) in enumerate(id_rows):
        row = id_tbl.rows[idx]
        _set_row_cant_split(row)
        c0, c1 = row.cells[0], row.cells[1]
        c0.width, c1.width = Cm(5.4), Cm(11.2)
        _set_cell_margins(c0, 30, 30, 20, 40)
        _set_cell_margins(c1, 30, 30, 40, 20)
        p0 = c0.paragraphs[0]
        p0.paragraph_format.space_after = Pt(0)
        r0 = p0.add_run(k)
        r0.bold = True
        p1 = c1.paragraphs[0]
        p1.paragraph_format.space_after = Pt(0)
        p1.add_run(v)

    _add_divider(doc)

    # MODUL 1
    _add_section_title(doc, "MODUL 1: Bedah Komponen Awal")
    _add_subhead(doc, "1. Sebutkan domain spesifik minat Anda (misal: Computer Vision, NLP, Software Quality, IoT):", left_cm=0.3)
    _add_p(doc, "Financial Machine Learning, Computer Vision untuk Grafik Keuangan (Japanese Candlestick Imaging), dan Algorithmic Trading pada pasangan XAU/USD (Emas vs Dolar AS).", left_cm=0.8)
    _add_subhead(doc, "2. Tuliskan satu pertanyaan awal yang menurut Anda penting untuk dijawab dalam domain tersebut:", left_cm=0.3)
    _add_p(doc, "Sejauh mana representasi visual grafik Japanese candlestick (melalui 2D-CNN) dan fitur morfologi candlestick eksplisit (melalui 1D-CNN-LSTM dan fusi multimodal CandleFusionNet) mampu meningkatkan Directional Accuracy, Macro-F1, ROC-AUC, dan kinerja trading bersih pasca-spread 2,5 bps dibandingkan model sekuensial Baseline LSTM pada prediksi arah XAU/USD?", left_cm=0.8)
    _add_subhead(doc, "3. Mengapa pertanyaan tersebut memerlukan penelitian ilmiah dan tidak cukup diselesaikan dengan tutorial biasa?", left_cm=0.3)
    _add_p(doc, "Tutorial di internet umumnya mengandung data leakage (normalisasi StandardScaler sebelum pembagian train-test, pengacakan baris deret waktu, atau metrik R² regresi level harga semu >0,99 padahal akurasi arah mendekati 50%). Menentukan metode mana yang unggul secara adil (apple-to-apple) di bawah non-stasioneritas XAU/USD, embargo 24-bar, dan biaya spread 2,5 bps memerlukan protokol eksperimen terkontrol, uji signifikansi statistik multi-seed, dan validasi lintas rezim.", left_cm=0.8)

    _add_divider(doc)

    # MODUL 2
    _add_section_title(doc, "MODUL 2: Perumusan Masalah dan Bukti")
    _add_subhead(doc, "A. Deskripsi Kondisi Ideal (Das Sollen)", left_cm=0.2)
    _add_p(doc, "Pada kondisi ideal, model deep learning untuk peramalan XAU/USD mampu memanfaatkan deret waktu indikator teknikal sekaligus struktur pola visual Japanese candlestick (panjang tubuh/body, sumbu atas/bawah, serta hubungan antar-bar) secara kausal untuk memprediksi arah pergerakan harga (Bullish vs Bearish) secara stabil, bebas kebocoran data masa depan, serta tetap menghasilkan imbal hasil bersih positif (Sharpe Ratio > 0) setelah biaya spread 2,5 bps.", left_cm=0.7)

    _add_subhead(doc, "B. Fakta Kondisi Aktual & Kerugian yang Timbul (Das Sein)", left_cm=0.2)
    _add_p(
        doc,
        f"Pengukuran empiris langsung pada dataset terbuka proxy XAU/USD (COMEX Gold Futures GC=F) untuk 1H (n={m1h['clean_rows']:,} bar) dan 1D (n={m1d['clean_rows']:,} bar) menunjukkan empat masalah nyata: "
        f"(1) Dominasi sumbu/wick candlestick rata-rata sebesar {m1h['mean_wick_share_pct']}% dari rentang High-Low per jam ({m1d['mean_wick_share_pct']}% pada 1D) terbuang bila model LSTM hanya membaca harga Close; "
        f"(2) Autokorelasi return lag-1 sangat lemah ({m1h['lag1_return_autocorr']} pada 1H; {m1d['lag1_return_autocorr']} pada 1D) sehingga naive persistence hanya meraih directional accuracy {m1h['persistence_dir_acc_pct']}% (1H) dan {m1d['persistence_dir_acc_pct']}% (1D), meskipun regresi harga absolut menghasilkan ilusi R² = {m1h['persistence_price_r2']} [12]; "
        f"(3) Volatilitas ekstrem ATR-14 terhadap harga pada 1H melonjak dari rata-rata {m1h['atr14_ratio_mean_pct']}% hingga puncak {m1h['atr14_ratio_max_pct']}% (6,6x rata-rata); serta "
        f"(4) Studi terdahulu kerap membandingkan arsitektur secara tidak seimbang tanpa embargo jendela maupun biaya spread [13].",
        left_cm=0.7,
    )

    _add_subhead(doc, "C. Bukti Empiris Pendukung (Data/Statistik/Sitasi Laporan)", left_cm=0.2)
    _add_table(
        doc,
        ["Bentuk Bukti", "Sumber & Tahun", "Temuan / Data Kuantitatif"],
        [
            ["Pengukuran Dataset 1H (GC=F)", "Yahoo Finance Public Chart API (2024–2026)", f"n={m1h['clean_rows']:,} bar; Persistence R²={m1h['persistence_price_r2']}, DA={m1h['persistence_dir_acc_pct']}%; Proporsi wick={m1h['mean_wick_share_pct']}%; Lag-1 autocorr={m1h['lag1_return_autocorr']}."],
            ["Pengukuran Dataset 1D (GC=F)", "Yahoo Finance Public Chart API (2016–2026)", f"n={m1d['clean_rows']:,} bar; Persistence R²={m1d['persistence_price_r2']}, DA={m1d['persistence_dir_acc_pct']}%; ATR-14 rata-rata {m1d['atr14_ratio_mean_pct']}% (maks {m1d['atr14_ratio_max_pct']}%)."],
            ["Studi Evaluasi & Backtesting", "Hewamalage et al. (2022) [12]; Olorunnimbe & Viktor (2022) [13]", "Membuktikan evaluasi deret waktu tanpa embargo, scaling khusus train, dan biaya spread menimbulkan akurasi semu yang gagal di produksi."],
            ["Studi Citra Candlestick vs DL Emas", "Chen & Tsai (2020) [7]; Jiang et al. (2023) [8]; Singh et al. (2026) [5]", "CNN citra OHLC menangkap pola tren, namun belum dibandingkan apple-to-apple melawan LSTM bermorfologi pada XAU/USD bebas leakage."],
        ],
        [3.6, 4.4, 8.6],
        8.8,
    )

    # MODUL 3
    _add_section_title(doc, "Modul 03: Penyusunan Research Questions (RQ) & Tujuan Lingkup")
    _add_table(
        doc,
        ["Komponen", "Rumusan Teks", "Indikator Ketercapaian"],
        [
            ["Tujuan Utama", "Merancang, mengimplementasikan dalam repositori Python/PyTorch reproducible, dan mengevaluasi secara apple-to-apple serta bebas kebocoran data performa prediksi arah XAU/USD antara Baseline LSTM (M1), 1D-CNN-LSTM bermorfologi (M2), 2D-CNN citra candlestick (M3), dan fusi multimodal CandleFusionNet (M4).", "Tersedianya repositori kode teraudit (pytest 4/4 lulus), hasil benchmark r=5 seed pada 1H & 1D, uji signifikansi statistik alpha=0,05, serta simulasi profitabilitas pasca-spread 2,5 bps."],
            ["RQ 1\n(Komparasi / Pengaruh)", "Sejauh mana M2 (1D-CNN-LSTM bermorfologi), M3 (2D-CNN citra candlestick 48x48), dan M4 (CandleFusionNet) meningkatkan Directional Accuracy, Macro F1-Score, dan ROC-AUC prediksi arah next-bar pada XAU/USD 1H dibanding M1 (Baseline LSTM) dan baseline klasik (M0a/M0b)?", "Mean +/- SD dan 95% CI (r=5) untuk DA (%), Macro-F1 (%), ROC-AUC, serta p-value Paired t-test, Wilcoxon, dan McNemar terhadap M1 pada alpha=0,05."],
            ["RQ 2\n(Ketahanan / Efisiensi)", "Bagaimana dampak ablasi komponen arsitektural (penghapusan morfologi dan penggantian gate GMU dengan konkatenasi), sensitivitas lookback L in {12, 24, 48}, serta stabilitas generalisasi pada Walk-Forward 3-Fold (1H) dan data harian (1D)?", "Perbandingan M4_Full vs M4_NoMorph vs M4_Concat, metrik L=12/24/48, varians ROC-AUC lintas Fold 1–3, dan evaluasi lintas-timeframe 1D (2.516 bar)."],
            ["RQ 3\n(Validasi / Trade-off)", "Bagaimana performa ekonomi bersih (Cumulative Return, Sharpe Ratio, Max Drawdown) seluruh model pada simulasi spread 2,5 bps vs Buy-and-Hold, serta bagaimana trade-off-nya terhadap jumlah parameter dan latensi inferensi GPU?", "Net Return (%), Sharpe Ratio, MDD (%) dengan threshold tau disetel di Validation, serta mean/p95 latensi tunggal (ms/candle) dan throughput batch-32 (candles/s)."],
        ],
        [3.1, 8.2, 5.3],
        8.8,
    )

    _add_divider(doc)

    # MODUL 4 (all 14 primary articles in numbered bullet breakdown style matching pages 3-9)
    _add_section_title(doc, "Modul 04: Penelusuran Database Ilmiah & Matriks Literatur")
    _add_p(doc, f"{len(VERIFIED_PAPERS)} artikel jurnal/konferensi primer bereputasi terverifikasi DOI (OpenAlex API; 10 dari 14 atau 71,4% terbit 2022–2026), dan untuk setiap literatur diekstrak:")
    _add_bullets(doc, [
        "Siapa penulis dan tahun publishnya? (judul & tautan DOI)",
        "Apa tujuan penelitiannya?",
        "Apa metode / algoritmanya?",
        "Apa dataset / evaluasinya?",
        "Apa kelemahan / gap-nya?",
    ])

    for p in VERIFIED_PAPERS:
        info = _parse_ieee_paper(p)
        p_head = doc.add_paragraph()
        p_head.paragraph_format.space_before = Pt(4)
        p_head.paragraph_format.space_after = Pt(1.5)
        p_head.paragraph_format.keep_with_next = True
        p_head.paragraph_format.left_indent = Cm(0.3)
        rh = p_head.add_run(f"{info['id']}. {info['title']} (")
        rh.bold = True
        rl = p_head.add_run(info["doi_url"])
        rl.font.color.rgb = LINK_RGB
        rl.underline = True
        p_head.add_run(")").bold = True

        sub_items = [
            ("1. Penulis / Tahun: ", f"{info['authors']} / {info['year']} ({info['venue']})"),
            ("2. Tujuan Penelitian: ", info["tujuan"]),
            ("3. Metode / Algoritma: ", info["metode"]),
            ("4. Dataset / Evaluasi: ", info["dataset"]),
            ("5. Kelemahan / Gap: ", info["gap"]),
        ]
        for k, v in sub_items:
            ps = doc.add_paragraph()
            ps.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            ps.paragraph_format.left_indent = Cm(1.0)
            ps.paragraph_format.space_after = Pt(1.5)
            rk = ps.add_run(k)
            rk.bold = True
            rk.font.size = Pt(9.8)
            rv = ps.add_run(v)
            rv.font.size = Pt(9.8)

    _add_divider(doc)

    # MODUL 5
    _add_section_title(doc, "MODUL 5: Analisis Research Gap dan Formulasi Kebaruan (Novelty)")
    _add_subhead(doc, "1. Berdasarkan matriks literatur Anda (Modul 4), apa kelemahan utama dari metode mutakhir saat ini?", left_cm=0.2)
    _add_p(doc, "a. Representasi Unimodal Terpisah: Model deret angka LSTM/TCN [1], [3], [5] tidak membaca geometri visual sumbu & bodi candlestick, sedangkan 2D-CNN visual [7]–[9] mengabaikan memori sekuensial indikator teknikal.", left_cm=0.7, sa=2.5)
    _add_p(doc, "b. Ketiadaan Benchmark Apple-to-Apple: Studi terdahulu memakai dataset, jumlah parameter, skema split, dan metrik yang berbeda-beda sehingga tidak dapat dibandingkan secara adil pada XAU/USD.", left_cm=0.7, sa=2.5)
    _add_p(doc, "c. Risiko Data Leakage & Ilusi Metrik Regresi: Banyak paper menggunakan scaling sebelum split, tanpa embargo gap antar-jendela L-bar, atau mengevaluasi R² harga absolut tanpa menghitung biaya spread [12], [13].", left_cm=0.7, sa=2.5)
    _add_p(doc, "d. Pergeseran Rezim Pasar XAU/USD: Pengujian pada pasar saham harian tidak mencerminkan dinamika XAU/USD intraday 1H yang sangat volatil dengan rezim tren dan pembalikan cepat.", left_cm=0.7, sa=4.0)

    _add_subhead(doc, "2. Jenis Research Gap yang Anda angkat:", left_cm=0.2)
    _add_p(doc, "[X] Methodological\n[X] Empirical\n[X] Contextual\n[X] Data & Evaluation Integrity", left_cm=0.7, justify=False, sa=3.0)
    _add_p(doc, "Alasan: Belum ada studi dalam matriks Modul 4 yang membandingkan secara langsung dan terkontrol (dataset GC=F 1H & 1D identik, embargo L=24, anggaran parameter seimbang ~55K–149K, 5 seed, dan biaya spread 2,5 bps) antara LSTM standar, 1D-CNN-LSTM bermorfologi, 2D-CNN candlestick, dan arsitektur fusi GMU CandleFusionNet.", left_cm=0.7)

    _add_subhead(doc, "3. Tuliskan pernyataan kebaruan (Novelty) usulan Anda:", left_cm=0.2)
    _add_p(doc, "Pertama, penelitian ini merancang Protokol Evaluasi Komparatif Apple-to-Apple Bebas Kebocoran Data (partisi kronologis 70/15/15% ber-embargo L=24 bar, StandardScaler fit khusus Train, normalisasi citra 48x48 per-jendela, audit unit otomatis pytest 4/4 lulus, uji statistik r=5 seed, Walk-Forward 3-Fold, uji 1D, dan backtest spread 2,5 bps).", left_cm=0.7, sa=2.5)
    _add_p(doc, "Kedua, penelitian mengusulkan arsitektur multimodal CandleFusionNet (M4) berbasis Gated Multimodal Unit (GMU) yang menggabungkan encoder 2D-CNN pembaca citra candlestick 48x48 RGB + EMA-9 kausal dengan encoder multi-scale 1D-CNN-LSTM pada 16 fitur kausal (10 teknikal + 6 morfologi candlestick).", left_cm=0.7)

    _add_divider(doc)

    # MODUL 6 (5-col table with vertically merged variable category column matching sample pages 11-12)
    _add_section_title(doc, "MODUL 6: Identifikasi Variable, Construct dan Definisi Operasional")
    mod6_rows = [
        ("Independent Variable (Input)", "Arsitektur Model", "M1 (54.977 param), M2 (73.089), M3 (61.441), M4 (149.121)", "Kategorikal (4 neural + 2 klasik)", "src/models.py"),
        ("Independent Variable (Input)", "Skema Ablasi & Lookback L", "M4_Full, M4_NoMorph, M4_Concat; L in {12, 24, 48}", "Kategorikal & Ordinal bar", "src/dataset.py & train_experiments.py"),
        ("Independent Variable (Input)", "Himpunan Fitur & Modalitas", "10 teknikal + 6 morfologi candle + citra 48x48x3 RGB", "Kontinu z-score (Train) / uint8", "src/features.py & candle_renderer.py"),
        ("Independent Variable (Input)", "Timeframe Pasar", "1H (intraday per-jam) vs 1D (harian)", "Kategorikal (1H / 1D)", "data/xauusd_1h.csv & xauusd_1d.csv"),
        ("Dependent Variable (Output)", "Metrik Klasifikasi Arah", "Directional Accuracy (%), Macro-F1 (%), Precision, Recall, ROC-AUC, MCC, Brier", "Persentase [0–100%] & Skala [0,1]", "src/evaluate.py (compute_classification_metrics)"),
        ("Dependent Variable (Output)", "Metrik Finansial (Spread 2,5 bps)", "Cumulative Return (%), Annualized Sharpe Ratio, Max Drawdown (%)", "Persentase (%) & Rasio Tahunan", "src/evaluate.py (simulate_backtest)"),
        ("Dependent Variable (Output)", "Efisiensi Komputasi GPU", "Latensi inferensi tunggal (mean, p95 ms/candle) & throughput batch-32", "Milidetik (ms) & candles/s", "src/evaluate.py (benchmark_inference_latency)"),
        ("Control Variable (Constant)", "Lingkungan & Pelatihan Tetap", f"Python {env['python']}, PyTorch {env['torch']}, {env['gpu_name']}, AdamW lr=1e-3, wd=1e-4", "Konstanta Lingkungan", "src/train_experiments.py"),
        ("Control Variable (Constant)", "Determinisme & Embargo", f"5 random seeds {env['seeds_5']}, Embargo Gap = 24 bar, cudnn.deterministic=True", "Integer / Protokol Tetap", "tests/test_leakage.py"),
    ]
    tbl6 = doc.add_table(rows=len(mod6_rows) + 1, cols=5)
    tbl6.alignment = WD_TABLE_ALIGNMENT.CENTER
    _set_table_borders(tbl6)
    _set_repeat_header(tbl6.rows[0])
    _set_row_cant_split(tbl6.rows[0])
    w6 = [2.8, 3.0, 4.3, 3.1, 3.4]
    for j, h in enumerate(["Nama Variable", "Definisi Konseptual", "Indikator / Metric", "Skala / Satuan", "Alat Ukur / Script"]):
        c = tbl6.rows[0].cells[j]
        c.width = Cm(w6[j])
        _set_cell_shading(c, HEADER_GRAY_HEX)
        _set_cell_margins(c, 60, 60, 75, 75)
        p = c.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(h)
        r.bold = True
        r.font.size = Pt(8.5)
    for i, row_data in enumerate(mod6_rows):
        row = tbl6.rows[i + 1]
        _set_row_cant_split(row)
        for j, val in enumerate(row_data):
            c = row.cells[j]
            c.width = Cm(w6[j])
            _set_cell_margins(c, 55, 55, 75, 75)
            p = c.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(val)
            r.font.size = Pt(8.3)
            if j == 0:
                r.bold = True
    # Vertical merges for the 3 variable groups
    for start_r, end_r, grp_lbl in [(1, 4, "Independent Variable (Input)"), (5, 7, "Dependent Variable (Output)"), (8, 9, "Control Variable (Constant)")]:
        merged = tbl6.cell(start_r, 0).merge(tbl6.cell(end_r, 0))
        merged.text = ""
        pm = merged.paragraphs[0]
        pm.paragraph_format.space_after = Pt(0)
        rm = pm.add_run(grp_lbl)
        rm.bold = True
        rm.font.size = Pt(8.5)

    doc.add_paragraph().paragraph_format.space_after = Pt(4)
    _add_divider(doc)

    # MODUL 7
    _add_section_title(doc, "MODUL 7: Perancangan Desain Penelitian & Formulasi Hipotesis")
    _add_subhead(doc, "A. Desain Penelitian yang Dipilih:", left_cm=0.2)
    _add_p(doc, "[ ] Eksperimen Murni\n[ ] Quasi-Eksperimen\n[X] Benchmark Komparatif (Eksperimen Komputasional Terkontrol)", left_cm=0.7, justify=False)

    _add_subhead(doc, "B. Formulasi Hipotesis Statistik (alpha = 0,05)", left_cm=0.2)
    _add_bullets(doc, [
        ("H0: ", "Tidak terdapat perbedaan performa yang signifikan secara statistik (Directional Accuracy, Macro-F1, ROC-AUC, atau Sharpe Ratio pasca-spread) antara M2, M3, atau M4 dibandingkan Baseline LSTM (M1) pada alpha = 0,05."),
        ("H1a (Visual/Morfologi vs LSTM): ", "Representasi visual citra candlestick (M3: 2D-CNN) atau fitur morfologi (M2) memberikan peningkatan ROC-AUC atau Macro-F1 yang signifikan dibanding M1 pada alpha = 0,05."),
        ("H1b (Fusi Multimodal GMU): ", "Arsitektur fusi CandleFusionNet (M4) meningkatkan stabilitas lintas-fold atau performa antar-timeframe secara signifikan dibanding M1."),
    ], left_cm=1.0)

    _add_subhead(doc, "C. Diagram Alur Desain Eksperimen (Tahapan Alur Proses Penelitian)", left_cm=0.2)
    p_img1 = doc.add_paragraph()
    p_img1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img1.paragraph_format.space_after = Pt(2)
    p_img1.paragraph_format.keep_with_next = True
    p_img1.add_run().add_picture(str(ctx["fig_dir"] / "fig1_pipeline_architecture.png"), width=Inches(6.0))
    p_cap1 = doc.add_paragraph()
    p_cap1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap1.paragraph_format.space_after = Pt(4)
    rc1 = p_cap1.add_run("Gambar 1: Diagram alur eksperimen bebas leakage dan arsitektur dual-stream CandleFusionNet (M4).")
    rc1.italic = True
    rc1.font.size = Pt(8.8)

    _add_divider(doc)

    # MODUL 8
    _add_section_title(doc, "MODUL 8: Populasi, Protokol Sampling, dan Partisi Dataset")
    _add_bullets(doc, [
        "Training Set (70%): Untuk melatih parameter model (scaler & pos_weight di-fit HANYA di sini).",
        "Validation Set (15%): Untuk early stopping, pemilihan epoch terbaik, dan tuning threshold tau.",
        "Test Set (15%): Untuk evaluasi final held-out (terkunci sampai pelatihan selesai).",
        "Walk-Forward 3-Fold Expanding Window: Validasi lintas-rezim pada 1H dengan embargo gap L=24 bar.",
    ])
    _add_table(
        doc,
        ["Atribut Dataset", "Spesifikasi Penelitian Anda"],
        [
            ["Sumber / Repositori Data", "Yahoo Finance Public Chart API (GC=F — proxy terbuka XAU/USD); tersedia di data/fetch_data.py, data/xauusd_1h.csv, data/xauusd_1d.csv."],
            ["Total Jumlah Sampel", f"1H: {m1h['raw_rows']:,} mentah -> {m1h['clean_rows']:,} bar bersih ({s1h['feat_rows']:,} bar efektif pasca-warmup 26 bar).\n1D: {m1d['raw_rows']:,} mentah -> {m1d['clean_rows']:,} bar bersih ({s1d['feat_rows']:,} bar efektif)."],
            ["Kriteria Inklusi & Eksklusi", "Inklusi: Bar OHLC > 0 memenuhi Low <= min(O,C) <= max(O,C) <= High.\nEksklusi: Bar null/kosong jeda pasar (3.033 pada 1H, 3 pada 1D), timestamp duplikat, dan 26 bar awal warmup indikator."],
            ["Rasio Pembagian Data", f"Kronologis 70% Train : 15% Validation : 15% Test + Embargo Gap L=24 bar di tiap batas.\n1H: Train {s1h['train_n']:,} | Val {s1h['val_n']:,} | Test {s1h['test_n']:,}.\n1D: Train {s1d['train_n']:,} | Val {s1d['val_n']} | Test {s1d['test_n']}."],
            ["Penanganan Data Imbalance", f"Overall Bullish {m1h['bullish_bar_pct']}% (1H) & {m1d['bullish_bar_pct']}% (1D); Test 1H bergeser ke Bearish ({100-s1h['test_bull_pct']:.2f}% Bearish). Mitigasi memakai pos_weight = N_neg/N_pos dari partisi Train + evaluasi Macro-F1 & ROC-AUC."],
        ],
        [4.5, 12.1],
        8.8,
    )
    p_img2 = doc.add_paragraph()
    p_img2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img2.paragraph_format.space_after = Pt(2)
    p_img2.paragraph_format.keep_with_next = True
    p_img2.add_run().add_picture(str(ctx["fig_dir"] / "fig2_candlestick_samples.png"), width=Inches(5.6))
    p_cap2 = doc.add_paragraph()
    p_cap2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap2.paragraph_format.space_after = Pt(4)
    rc2 = p_cap2.add_run("Gambar 2: Contoh citra candlestick 48x48 RGB (L=24 bar + EMA-9 kausal) pada Test Set 1H.")
    rc2.italic = True
    rc2.font.size = Pt(8.8)

    _add_divider(doc)

    # MODUL 9
    _add_section_title(doc, "MODUL 9: Penjaminan Kualitas Data, Validitas, dan Mitigasi Leakage")
    _add_p(doc, "Data Leakage terjadi ketika informasi dari Validation/Test set merembes ke pelatihan atau pra-pemrosesan (misalnya StandardScaler di-fit sebelum pemisahan data atau jendela L-bar bertumpuk antar-split), menghasilkan akurasi semu yang gagal di dunia nyata.")
    _add_bullets(doc, [
        ("[X] Pencegahan Data Leakage: ", "StandardScaler di-fit HANYA pada X_raw[:train_raw_end] dan diterapkan ke Val/Test. Normalisasi citra candlestick 48x48 dilakukan ketat per-jendela [min(Low), max(High)] tanpa rentang global. Threshold trading tau dipilih khusus di Validation. Diaudit otomatis oleh test_scaler_fit_only_on_train dan test_features_and_candlestick_image_causality (PASSED)."),
        ("[X] Chronological & Embargo Splitting: ", "Tidak ada pengacakan waktu; diterapkan Embargo Gap L=24 bar antar partisi Train->Val->Test pada split utama dan Walk-Forward 3-Fold. Diaudit oleh test_chronological_embargo_no_overlap (PASSED)."),
        ("[X] Penanganan Missing Values & Integritas OHLC: ", "3.033 baris null 1H dan 3 baris null 1D dikeluarkan sebelum kalkulasi fitur; seluruh bar memenuhi High >= max(O,C) dan Low <= min(O,C). Diaudit oleh test_ohlc_integrity_real_datasets (PASSED)."),
        ("[X] Uji Reliabilitas Instrumen: ", "Stabilitas diukur dengan r=5 random seeds tetap {42, 102, 202, 302, 402} dan Walk-Forward 3-Fold (n=3/fold), plus audit otomatis pytest -v tests/test_leakage.py -> 4 passed in 15.67s."),
    ])

    _add_divider(doc)

    # MODUL 10
    _add_section_title(doc, "MODUL 10: Penyusunan Rencana Analisis Data (Analysis Plan)")
    _add_p(doc, "Analysis Plan ditetapkan sebelum pengujian Test Set akhir untuk mencegah HARK-ing dan p-hacking.")
    _add_table(
        doc,
        ["Pertanyaan Riset", "Data Diperlukan", "Metode / Algoritma", "Output / Metrik Evaluasi"],
        [
            ["RQ 1\n(Komparasi 1H)", "Test Set 1H (1.695 bar): 10 fitur teknikal, 16 fitur+morfologi, citra 48x48 RGB, label biner y_dir.", "M0a, M0b, M1, M2, M3, M4 dilatih r=5 seed; ringkasan mean+/-SD & 95% CI; Paired t-test, Wilcoxon, McNemar vs M1 (alpha=0,05).", "Directional Accuracy (%), Macro-F1 (%), ROC-AUC, MCC, Brier Score, p-value."],
            ["RQ 2\n(Ablasi, L & 1D)", "Dataset 1H (variasi L in {12,24,48}, 3-Fold Walk-Forward) & Test Set 1D (349 bar).", "Ablasi M4_Full vs M4_NoMorph vs M4_Concat (r=5); WF 3-Fold (r=3/fold); evaluasi lintas-timeframe 1D (r=5).", "Sensitivitas ablasi & lookback L, varians ROC-AUC lintas-fold, performa 1D."],
            ["RQ 3\n(Backtest & Latensi)", "Probabilitas P(Up) Test Set, log-return aktual, & tensor tunggal/batch-32 CUDA.", "Simulasi Long/Flat/Short spread 2,5 bps (tau di Val) vs Buy-and-Hold; benchmark 150 warmup + 800 iterasi GPU.", "Cumulative Return (%), Sharpe Ratio, Max Drawdown (%), latensi (mean/p95 ms) & throughput (cps)."],
        ],
        [2.7, 4.1, 5.2, 4.6],
        8.5,
    )

    _add_divider(doc)

    # MODUL 11
    _add_section_title(doc, "MODUL 11: Etika Penelitian, Anonimisasi Data, dan Reproducibility")
    _add_p(doc, "1. Repositori kode & dokumentasi lengkap: Git lokal project_xauusd/ (commit terverifikasi: " + ctx["git_hash"] + "), target GitHub: https://github.com/auliaRachmad/xauusd-candlestick-fusion-241524034, dilengkapi requirements.txt dan reproduce_all.ps1.", left_cm=0.3, sa=2.5)
    _add_p(doc, f"2. Lingkungan Eksekusi: Python {env['python']}, PyTorch {env['torch']}, GPU {env['gpu_name']}, determinisme seed {env['seeds_5']} (cudnn.deterministic=True).", left_cm=0.3, sa=2.5)
    _add_p(doc, "3. Protokol Anonimisasi & Privasi Data: 100% BEBAS PII — dataset merupakan harga kontrak berjangka emas publik agregat (GC=F) dari Yahoo Finance Chart API tanpa data nasabah, transaksi pribadi, ataupun kredensial broker.", left_cm=0.3, sa=2.5)
    _add_p(doc, "4. Kepatuhan Etika, Lisensi, & Integritas: Menggunakan MIT License (LICENSE), seluruh 14 referensi ber-DOI valid (OpenAlex API), pelaporan jujur termasuk p-value > 0,05, audit 24 berkas pada SHA256SUMS.txt, serta penafian bukan saran investasi finansial.", left_cm=0.3)

    _add_divider(doc)

    # MODUL 12: Vertical 2-column Research Canvas matching sample PDF pages 19-23
    _add_section_title(doc, "Modul 12: Integrasi Dokumen Final Research Canvas 1 Halaman")

    canvas_rows = [
        ("Topik dan Bidang riset", f"{RESEARCH_TITLE_ID}. Bidang: Financial Machine Learning, Computer Vision (Candlestick Imaging), dan Algorithmic Trading pada XAU/USD (1H & 1D)."),
        ("Masalah Penelitian", "LSTM numerik standar kehilangan informasi geometri sumbu/bodi candlestick, sedangkan studi visual CNN sebelumnya jarang dibandingkan secara apple-to-apple bebas data leakage dan berbiaya spread 2,5 bps."),
        ("Bukti Masalah Empiris", f"Pengukuran langsung GC=F 1H (n={m1h['clean_rows']:,}): proporsi wick mencapai {m1h['mean_wick_share_pct']}% rentang candle, lag-1 return autocorr {m1h['lag1_return_autocorr']}, ilusi R² persistence {m1h['persistence_price_r2']} vs DA {m1h['persistence_dir_acc_pct']}%, serta lonjakan ATR hingga {m1h['atr14_ratio_max_pct']}% [12], [13]."),
        ("Tujuan Penelitian", "Merancang dan memvalidasi secara empiris serta statistik benchmark apple-to-apple (M0a, M0b, M1–M4) dan arsitektur fusi multimodal CandleFusionNet (M4) di bawah protokol bebas kebocoran data pada XAU/USD 1H & 1D."),
        ("Pertanyaan Penelitian", "RQ1: Sejauh mana M2, M3, dan M4 meningkatkan DA, Macro-F1, dan ROC-AUC dibanding M1 & M0a/b pada 1H?\nRQ2: Bagaimana hasil ablasi M4, sensitivitas lookback L in {12,24,48}, ketahanan Walk-Forward 3-Fold (1H), dan generalisasi 1D?\nRQ3: Bagaimana Net Return, Sharpe Ratio, Max Drawdown pasca-spread 2,5 bps vs Buy&Hold, serta trade-off latensi inferensi GPU?"),
        ("Tinjauan Literatur kunci", "Disintesis dari 14 artikel primer ber-DOI (71,4% terbit 2022–2026): Gold/XAUUSD DL (Livieris et al. [1], Khani et al. [2], Yang [3], Kucuk et al. [4], Singh et al. [5]); Candlestick CNN/Fusion (Kim & Kim [6], Chen & Tsai [7], Jiang et al. [8], Duong et al. [9], Norasaed & Siriborvornratanakul [10], Palash et al. [11]); Leakage & Backtest (Hewamalage et al. [12], Olorunnimbe & Viktor [13], Giantsidi & Tarantola [14])."),
        ("Teori / Model Komputasi", "M0a Persistence; M0b Logistic Regression (71 param); M1 BaselineLSTM 2-Layer (54.977 param, 10 fitur); M2 Multi-scale Conv1DLSTM (73.089 param, 16 fitur); M3 CandlestickCNN2D 3-Block (61.441 param, citra 48x48); M4 CandleFusionNet dengan Gated Multimodal Unit (149.121 param)."),
        ("Research Gap", "Belum adanya benchmark terkontrol apple-to-apple bebas leakage pada XAU/USD yang membandingkan LSTM standar, 1D-CNN-LSTM bermorfologi, 2D-CNN citra candlestick, dan GMU fusion lengkap dengan studi ablasi, Walk-Forward, dan backtest berbiaya spread 2,5 bps."),
        ("Kebaruan (Novelty)", "(1) Protokol eksperimen bebas kebocoran data teraudit unit test pytest 4/4 (embargo 24-bar, scaling khusus Train, normalisasi citra per-jendela); (2) Arsitektur CandleFusionNet (M4) ber-GMU yang menyatukan citra 48x48 RGB + EMA-9 dengan 16 fitur teknikal & morfologi candlestick kausal."),
        ("Variable / Fitur", "Bebas: arsitektur M1–M4, ablasi M4, lookback L in {12,24,48}, 1H/1D.\nTerikat: DA, Macro-F1, ROC-AUC, Sharpe, Net Return, MDD, Latensi (ms/candle).\nKontrol: 5 seeds {42,102,202,302,402}, AdamW lr=1e-3, embargo 24-bar, GPU RTX 4050."),
        ("Definisi Operasional", "Target biner y_dir = I(ln(C_{t+1}/C_t) > 0); 10 fitur teknikal (log_ret, ema_dist, rsi14, macd_hist, atr14_ratio, bb_pctb, dll.) + 6 morfologi (body_ratio, upper/lower_wick_ratio, abs_body_rel_atr, engulfing_score, gap_open) + citra 48x48x3 RGB."),
        ("Hipotesis / Proposisi", "H0: Tidak ada perbedaan performa signifikan antara M2/M3/M4 vs M1 pada alpha = 0,05.\nH1a: Representasi visual (M3) / morfologi (M2) meningkatkan ROC-AUC atau Macro-F1 secara signifikan vs M1.\nH1b: Fusi GMU (M4) meningkatkan stabilitas lintas-fold atau performa lintas-timeframe vs M1."),
        ("Desain Penelitian", "Controlled Computational Experiment & Apple-to-Apple Benchmark: Exp 1 (1H, r=5 seed), Exp 2 (Ablasi & L-sweep 1H), Exp 3 (Walk-Forward 3-Fold 1H, r=3/fold), Exp 4 (Cross-timeframe 1D, r=5 seed)."),
        ("Populasi / Dataset", f"Proxy XAU/USD (GC=F) Yahoo Finance: 1H={m1h['clean_rows']:,} bar (12 Des 2024 – 11 Des 2026, efektif {s1h['feat_rows']:,}); 1D={m1d['clean_rows']:,} bar (12 Des 2016 – 11 Des 2026, efektif {s1d['feat_rows']:,})."),
        ("Instrumen dan Koleksi data", "fetch_data.py, features.py, candle_renderer.py, dataset.py, models.py, evaluate.py, train_experiments.py (PyTorch 2.6.0+cu124); partisi 70/15/15% + embargo L=24 bar."),
        ("Kontrol Kualitas Data", "StandardScaler fit khusus Train; normalisasi citra per-window; threshold tau disetel khusus di Validation; 0 NaN/duplikat OHLC; diaudit otomatis oleh pytest -v tests/test_leakage.py (4/4 PASSED dalam 15,67s)."),
        ("Analysis Plan", "Pelaporan Mean+/-SD & 95% CI (r=5); uji signifikansi Paired t-test, Wilcoxon signed-rank, dan McNemar (alpha=0,05); simulasi trading Long/Flat/Short berbiaya 2,5 bps; benchmark latensi CUDA sync 800 iterasi."),
        ("Etika dan Repository", f"100% bebas PII; MIT License; Repositori Git project_xauusd/ (commit {ctx['git_hash']}), 24 checksum pada SHA256SUMS.txt, logs/evaluation_log.md, logs/pytest_leakage.log, & reproduce_all.ps1."),
        ("Target Hasil (Expected)", "Mengidentifikasi secara objektif dan bebas bias metode mana yang paling unggul di 1H vs 1D dengan latensi <10 ms/candle serta imbal hasil bersih pasca-spread yang lebih baik daripada Buy-and-Hold."),
        (
            "Temuan (Results)",
            f"Audit & Partisi Data: 1H {s1h['train_n']:,} Train : {s1h['val_n']:,} Val : {s1h['test_n']:,} Test (Bearish {100-s1h['test_bull_pct']:.2f}%, B&H -19,74%); 1D {s1d['train_n']:,} : {s1d['val_n']} : {s1d['test_n']} (B&H +10,97%), dengan embargo 24-bar & pytest 4/4 PASSED.\n\n"
            f"RQ1 (Benchmark 1H, r=5): M3_CandlestickCNN2D (2D-CNN) meraih ROC-AUC tertinggi ({n1h['M3_CandlestickCNN2D']['metrics_summary']['roc_auc']['mean']:.4f} +/- {n1h['M3_CandlestickCNN2D']['metrics_summary']['roc_auc']['std']:.4f}, signifikan vs M1 {n1h['M1_BaselineLSTM']['metrics_summary']['roc_auc']['mean']:.4f}, paired t={st1['M3_CandlestickCNN2D_vs_M1']['roc_auc']['t_stat']:.4f}, p={st1['M3_CandlestickCNN2D_vs_M1']['roc_auc']['t_pvalue']:.4f}) dan DA tertinggi ({n1h['M3_CandlestickCNN2D']['metrics_summary']['directional_accuracy']['mean']:.2f}%). M4_CandleFusionNet meraih Macro-F1 tertinggi ({n1h['M4_CandleFusionNet']['metrics_summary']['macro_f1']['mean']:.2f}%), sedang M0a/M0b tertinggal (AUC 0,4902 / 0,5041).\n\n"
            f"RQ2 (Ablasi, Lookback & Walk-Forward / 1D): Gate GMU M4 mengungguli M4_Concat pada Sharpe (1,49 vs 1,13) dan Macro-F1 (39,22% vs 37,65%); L=48 memberi AUC tertinggi M4 (0,5105), sedang L=24 optimal secara Sharpe (3,12). Walk-Forward 3-Fold: M4 memiliki varians AUC lintas-fold paling stabil (std={wf['pooled_summary']['M4_CandleFusionNet']['roc_auc']['std']:.4f} vs M1 {wf['pooled_summary']['M1_BaselineLSTM']['roc_auc']['std']:.4f}). Pada 1D: M2 (AUC {n1d['M2_Conv1DLSTM']['metrics_summary']['roc_auc']['mean']:.4f}, F1 48,40%, Ret +{n1d['M2_Conv1DLSTM']['backtest_summary']['cum_return_pct']['mean']:.2f}%) dan M4 (Ret +{n1d['M4_CandleFusionNet']['backtest_summary']['cum_return_pct']['mean']:.2f}%, p ROC-AUC M4 vs M1={st4['roc_auc']['t_pvalue']:.4f}) mengungguli M1 (AUC 0,4836, Ret -3,19%).\n\n"
            f"RQ3 (Ekonomi Backtest 2,5 bps & Latensi): Di 1H Test (saat B&H -19,74%), M3 mencetak Return +{n1h['M3_CandlestickCNN2D']['backtest_summary']['cum_return_pct']['mean']:.2f}% (Sharpe {n1h['M3_CandlestickCNN2D']['backtest_summary']['sharpe_ratio']['mean']:.2f}, MDD -10,33%) diikuti M1 (+22,30%, Sharpe 2,99), M4 (+11,02%, Sharpe 1,49), dan M2 (+10,67%, Sharpe 1,21). Seluruh model layak real-time di RTX 4050: M1 {lat['M1_BaselineLSTM']['single_mean_ms']:.2f} ms, M3 {lat['M3_CandlestickCNN2D']['single_mean_ms']:.2f} ms (25.481 cps), M2 {lat['M2_Conv1DLSTM']['single_mean_ms']:.2f} ms, M4 {lat['M4_CandleFusionNet']['single_mean_ms']:.2f} ms (8.823 cps).",
        ),
        (
            "Diskusi dan Keterbatasan",
            f"Interpretasi Temuan: Di bawah protokol bebas leakage, tidak ada metrik palsu >85%; keunggulan 2–4% di atas acak sudah bernilai ekonomi positif pasca-spread 2,5 bps. Di 1H yang bergejolak (wick 57,56%), citra candlestick M3 2D-CNN (61K param) paling tahan overfit dibanding M4 (149K param). Sebaliknya di 1D yang pola multi-bar-nya lebih bersih, fitur morfologi dan fusi (M2 & M4) jauh lebih efektif daripada M1 LSTM.\n\n"
            f"Keterbatasan Penelitian: (1) Pergeseran rezim Train bullish ke Test bearish 1H ({100-s1h['test_bull_pct']:.2f}% bearish) membuat ambang p=0,50 konservatif (Macro-F1 35–39%); (2) Dataset memakai proxy GC=F dengan biaya spread tetap 2,5 bps tanpa leverage/swap; (3) Studi inti ini belum memasukkan faktor fundamental makro & sentimen berita (dikembangkan pada studi lanjutan).",
        ),
        ("Kesimpulan Esensial", "Pemilihan metode terbaik bergantung pada timeframe: untuk trading intraday 1H berlatensi rendah (1,36 ms/candle), M3 2D-CNN pembaca citra candlestick paling unggul secara ROC-AUC (0,5262, p=0,0128) dan Sharpe (3,17, +23,86%); sementara untuk stabilitas lintas-fold (std AUC 0,0099) dan timeframe harian 1D, M2 (1D-CNN-LSTM bermorfologi, AUC 0,5180, +23,66%) serta M4 (CandleFusionNet, +24,58%) mengungguli Baseline LSTM."),
        (
            "Agenda Riset Lanjutan",
            "1. Kalibrasi Probabilitas Adaptif-Rezim: Menerapkan Platt Scaling atau Temperature Scaling pada Validation set untuk mengatasi konservatisme threshold p=0,50 saat berganti rezim Bullish ke Bearish.\n"
            "2. Integrasi Faktor Fundamental Makro & Sentimen Berita: Menambahkan driver emas global (DXY, US10Y, TIPS/TLT, VIX, S&P 500, Silver, Oil) serta indeks sentimen berita institusional ber-lag kausal.\n"
            "3. Pengujian Data Broker Spot MT5 & Manajemen Risiko: Evaluasi forward test dengan data XAU/USD broker MT5 lengkap dengan Stop-Loss/Take-Profit berbasis ATR dan spread dinamis.",
        ),
    ]

    tbl12 = doc.add_table(rows=len(canvas_rows) + 1, cols=2)
    tbl12.alignment = WD_TABLE_ALIGNMENT.CENTER
    _set_table_borders(tbl12)
    _set_repeat_header(tbl12.rows[0])
    _set_row_cant_split(tbl12.rows[0])
    w12 = [3.8, 12.8]
    for j, h in enumerate(["Komponen Canvas", "Isian"]):
        c = tbl12.rows[0].cells[j]
        c.width = Cm(w12[j])
        _set_cell_shading(c, HEADER_GRAY_HEX)
        _set_cell_margins(c, 65, 65, 90, 90)
        p = c.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(h)
        r.bold = True
        r.font.size = Pt(9.3)

    for i, (comp, body) in enumerate(canvas_rows):
        row = tbl12.rows[i + 1]
        _set_row_cant_split(row)
        c0, c1 = row.cells[0], row.cells[1]
        c0.width, c1.width = Cm(w12[0]), Cm(w12[1])
        _set_cell_shading(c0, CANVAS_BLUE_HEX)
        _set_cell_margins(c0, 65, 65, 90, 90)
        _set_cell_margins(c1, 65, 65, 95, 95)

        p0 = c0.paragraphs[0]
        p0.paragraph_format.space_after = Pt(0)
        r0 = p0.add_run(comp)
        r0.bold = True
        r0.font.size = Pt(9.0)

        paras = body.split("\n\n")
        for pidx, blk in enumerate(paras):
            p1 = c1.paragraphs[0] if pidx == 0 else c1.add_paragraph()
            p1.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p1.paragraph_format.space_after = Pt(3 if pidx < len(paras) - 1 else 0)
            p1.paragraph_format.line_spacing = 1.12
            # Bold leading sub-labels like "RQ1 (...):" cleanly
            sublines = blk.split("\n")
            for sidx, sline in enumerate(sublines):
                if sidx > 0:
                    p1.add_run("\n")
                m_lbl = re.match(r"^([A-Za-z0-9\s\(\),/&+-]+:)\s*(.*)$", sline)
                if m_lbl and comp in ("Temuan (Results)", "Diskusi dan Keterbatasan", "Agenda Riset Lanjutan"):
                    rl = p1.add_run(m_lbl.group(1) + " ")
                    rl.bold = True
                    rl.font.size = Pt(8.9)
                    rv = p1.add_run(m_lbl.group(2))
                    rv.font.size = Pt(8.9)
                else:
                    rv = p1.add_run(sline)
                    rv.font.size = Pt(8.9)

    # Blank Peer-Review Block matching sample pages 23-24 (kept together cleanly)
    doc.add_paragraph().paragraph_format.space_after = Pt(6)
    pr_p1 = doc.add_paragraph()
    pr_p1.paragraph_format.space_after = Pt(4)
    pr_p1.paragraph_format.keep_with_next = True
    pr_p1.add_run("Reviewer: ").bold = True
    pr_p1.add_run("[NIM] [Nama]")

    pr_p2 = doc.add_paragraph()
    pr_p2.paragraph_format.space_after = Pt(2)
    pr_p2.paragraph_format.keep_with_next = True
    pr_p2.add_run("Pemilik Canvas:").bold = True

    pr_p3 = doc.add_paragraph(style="List Bullet")
    pr_p3.paragraph_format.left_indent = Cm(0.8)
    pr_p3.paragraph_format.space_after = Pt(6)
    pr_p3.paragraph_format.keep_with_next = True
    pr_p3.add_run(f"[{STUDENT_NIM}] {STUDENT_NAME}")

    review_criteria = [
        "Apakah masalah didukung bukti nyata?",
        "Apakah RQ selaras dengan metode analisis?",
        "Apakah Novelty dinyatakan secara eksplisit?",
        "Apakah ada risiko data leakage?",
    ]
    tbl_rev = doc.add_table(rows=len(review_criteria) + 1, cols=3)
    tbl_rev.alignment = WD_TABLE_ALIGNMENT.CENTER
    _set_table_borders(tbl_rev)
    _set_repeat_header(tbl_rev.rows[0])
    _set_row_cant_split(tbl_rev.rows[0])
    wr = [5.8, 3.2, 7.6]
    for j, h in enumerate(["Kriteria Evaluasi Logika", "Status (Ya / Tidak)", "Catatan Masukan Reviewer"]):
        c = tbl_rev.rows[0].cells[j]
        c.width = Cm(wr[j])
        _set_cell_shading(c, HEADER_GRAY_HEX)
        _set_cell_margins(c, 65, 65, 90, 90)
        p = c.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(h)
        r.bold = True
        r.font.size = Pt(9.2)

    for i, crit in enumerate(review_criteria):
        row = tbl_rev.rows[i + 1]
        _set_row_cant_split(row)
        _set_row_min_height(row, 1.25)
        for j, val in enumerate([crit, "", ""]):
            c = row.cells[j]
            c.width = Cm(wr[j])
            _set_cell_margins(c, 65, 65, 90, 90)
            p = c.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            if val:
                r = p.add_run(val)
                r.font.size = Pt(9.2)

    out = WORKSPACE / "Modul 12" / "Modul_12_Kompilasi_Peer_Review_241524034.docx"
    out.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(out))
    return out


if __name__ == "__main__":
    ctx = load_context()
    out_path = build_peer_review_doc(ctx)
    print("Built Peer-Review Modul 12:", out_path)

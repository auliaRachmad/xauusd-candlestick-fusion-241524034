"""
Shared python-docx formatting helpers, POLBAN theme styling, data loaders,
and verified 14-paper IEEE bibliography constants.
"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
WORKSPACE = ROOT.parent

NAVY_HEX = "1B365D"
LIGHT_NAVY_HEX = "EDF2F8"
SUBTLE_GRAY_HEX = "F8FAFC"
BORDER_HEX = "94A3B8"

NAVY_RGB = RGBColor(0x1B, 0x36, 0x5D)
DARK_RGB = RGBColor(0x1E, 0x29, 0x3B)
MUTED_RGB = RGBColor(0x47, 0x55, 0x69)

STUDENT_NAME = "Aulia Rachmad Adiwinarta"
STUDENT_NIM = "241524034"
COURSE_INFO = "25TI3102 Metodologi Penelitian / Semester 5 (Ganjil) TA 2026/2027"
PRODI_INFO = "Sarjana Terapan (D4) Teknik Informatika / Teknik Komputer dan Informatika — POLBAN"

RESEARCH_TITLE_ID = (
    "Evaluasi Komparatif Apple-to-Apple dan Arsitektur Fusi Multimodal 2D-CNN Candlestick–LSTM "
    "untuk Prediksi Arah Pergerakan Harga XAU/USD Bebas Kebocoran Data"
)
RESEARCH_TITLE_EN = (
    "Apple-to-Apple Comparative Evaluation and Multimodal 2D-CNN Candlestick–LSTM Fusion Architecture "
    "for Leakage-Free XAU/USD Directional Price Forecasting"
)

VERIFIED_PAPERS = [
    {
        "id": 1,
        "cite_short": "Livieris et al. (2020)",
        "ieee": 'I. E. Livieris, E. Pintelas, and P. Pintelas, "A CNN–LSTM model for gold price time-series forecasting," Neural Computing and Applications, vol. 32, pp. 17351–17360, 2020, doi: 10.1007/s00521-020-04867-x.',
        "year": 2020,
        "cluster": "Gold / XAU/USD Forecasting",
        "tujuan": "Memprediksi harga emas harian menggunakan gabungan ekstraksi fitur lokal 1D-CNN dan memori sekuensial LSTM.",
        "metode": "1D-CNN + LSTM pada seri harga Close harian.",
        "dataset": "Harga emas harian historis (regresi RMSE/MAE).",
        "gap": "Hanya memakai deret numerik univariat/harga Close tanpa representasi visual candlestick, tanpa uji klasifikasi arah berbasis spread, dan fokus pada regresi harga absolut.",
    },
    {
        "id": 2,
        "cite_short": "Khani et al. (2021)",
        "ieee": 'M. M. Khani, S. Vahidnia, and A. Abbasi, "A Deep Learning-Based Method for Forecasting Gold Price with Respect to Pandemics," SN Computer Science, vol. 2, no. 4, art. 335, 2021, doi: 10.1007/s42979-021-00724-3.',
        "year": 2021,
        "cluster": "Gold / XAU/USD Forecasting",
        "tujuan": "Menganalisis pengaruh fitur makroekonomi dan sentimen pandemi terhadap prediksi harga emas.",
        "metode": "LSTM dan jaringan neural berurutan dengan variabel makro.",
        "dataset": "Data harian harga emas + indeks makro/pandemi.",
        "gap": "Berbasis frekuensi harian dengan variabel eksternal; belum menguji struktur mikro candlestick intraday (1H) pada XAU/USD.",
    },
    {
        "id": 3,
        "cite_short": "Yang (2025)",
        "ieee": 'Y. Yang, "TCN-QV: an attention-based deep learning method for long sequence time-series forecasting of gold prices," PLOS ONE, vol. 20, no. 5, e0319776, 2025, doi: 10.1371/journal.pone.0319776.',
        "year": 2025,
        "cluster": "Gold / XAU/USD Forecasting",
        "tujuan": "Meningkatkan peramalan harga emas deret panjang menggunakan Temporal Convolutional Network dan mekanisme atensi.",
        "metode": "TCN-QV berbasis atensi temporal.",
        "dataset": "Harga emas jangka panjang (evaluasi MSE/MAE).",
        "gap": "Hanya memodelkan deret numerik 1D tanpa pengkodean morfologi candlestick 2D maupun evaluasi profitabilitas bersih pasca-spread.",
    },
    {
        "id": 4,
        "cite_short": "Küçük et al. (2025)",
        "ieee": 'M. Küçük, F. Çebi, and A. Tekin, "XAU/USD Price Prediction Using Deep Learning: Hyperparameter Optimization with Bayesian, Grey-Wolf and Genetic Algorithms," Lecture Notes in Networks and Systems, pp. 96–103, 2025, doi: 10.1007/978-3-031-97992-7_12.',
        "year": 2025,
        "cluster": "Gold / XAU/USD Forecasting",
        "tujuan": "Mengoptimalkan hiperparameter model deep learning untuk peramalan pasangan XAU/USD.",
        "metode": "LSTM/MLP dengan Bayesian, Grey-Wolf, dan Genetic Optimization.",
        "dataset": "Data historis XAU/USD.",
        "gap": "Optimasi berfokus pada penyetelan hiperparameter model numerik tunggal, belum membandingkan arsitektur visual candlestick 2D-CNN vs fusi multimodal.",
    },
    {
        "id": 5,
        "cite_short": "Singh et al. (2026)",
        "ieee": 'A. K. Singh, R. C. Barik, N. Behera, and S. K. Panda, "Deep Learning-Based Direction Prediction: A Comparative Study of Neural Architectures on XAU/USD 30-Minute Data with Win-Big-Lose-Small Strategy," in Proc. IEEE IATMSI, 2026, pp. 1–6, doi: 10.1109/iatmsi68868.2026.11465944.',
        "year": 2026,
        "cluster": "Gold / XAU/USD Forecasting",
        "tujuan": "Membandingkan arsitektur neural pada prediksi arah XAU/USD 30-menit dengan strategi manajemen risiko.",
        "metode": "Komparasi arsitektur sekuensial (LSTM/GRU/MLP) pada fitur numerik.",
        "dataset": "Data intraday XAU/USD 30-menit.",
        "gap": "Belum menguji input citra candlestick 2D-CNN maupun fusi multimodal tergerbang (GMU) dan belum menyertakan protokol embargo ketat serta uji lintas-timeframe.",
    },
    {
        "id": 6,
        "cite_short": "Kim & Kim (2019)",
        "ieee": 'T. Kim and H. Y. Kim, "Forecasting stock prices with a feature fusion LSTM-CNN model using different representations of the same data," PLOS ONE, vol. 14, no. 2, e0212320, 2019, doi: 10.1371/journal.pone.0212320.',
        "year": 2019,
        "cluster": "Candlestick Image & Multimodal CNN-LSTM",
        "tujuan": "Menggabungkan representasi deret waktu numerik (LSTM) dan citra grafik harga (CNN) melalui feature fusion.",
        "metode": "Feature Fusion LSTM-CNN dengan penggabungan konkatenasi fitur.",
        "dataset": "Indeks saham S&P 500 harian.",
        "gap": "Diuji pada saham dengan regresi level harga dan fusi konkatenasi sederhana; belum dievaluasi pada XAU/USD dengan Gated Multimodal Unit dan embargo gap.",
    },
    {
        "id": 7,
        "cite_short": "Chen & Tsai (2020)",
        "ieee": 'J. Chen and Y.-C. Tsai, "Encoding candlesticks as images for pattern classification using convolutional neural networks," Financial Innovation, vol. 6, no. 1, art. 26, 2020, doi: 10.1186/s40854-020-00187-0.',
        "year": 2020,
        "cluster": "Candlestick Image & Multimodal CNN-LSTM",
        "tujuan": "Mengubah data OHLC candlestick menjadi matriks citra (GAF + CNN) untuk klasifikasi pola candlestick.",
        "metode": "Gramian Angular Field (GAF) + 2D-CNN.",
        "dataset": "Data EUR/USD dan pola candlestick klasik.",
        "gap": "Terbatas pada klasifikasi pengenalan pola sintetis/terkurasi, bukan peramalan arah bar berikutnya secara end-to-end dengan pembandingan apple-to-apple terhadap LSTM.",
    },
    {
        "id": 8,
        "cite_short": "Jiang et al. (2023)",
        "ieee": 'J. Jiang, B. Kelly, and D. Xiu, "(Re-)Imag(in)ing Price Trends," The Journal of Finance, vol. 78, no. 6, pp. 3193–3249, 2023, doi: 10.1111/jofi.13268.',
        "year": 2023,
        "cluster": "Candlestick Image & Multimodal CNN-LSTM",
        "tujuan": "Membuktikan efektivitas CNN berbasis citra grafik OHLC dalam mengekstraksi sinyal tren prediktif lintas aset.",
        "metode": "2D-CNN pada citra bar OHLC + moving average tanpa fitur numerik.",
        "dataset": "Ekuitas AS dan pasar internasional (harian/mingguan).",
        "gap": "Berfokus pada ekuitas berfrekuensi harian/mingguan dan hanya mengandalkan kanal visual tanpa cabang sekuensial LSTM.",
    },
    {
        "id": 9,
        "cite_short": "Duong et al. (2024)",
        "ieee": 'N. T. Duong, K. T. Hoang, K. Q. Duong, D. Q. Dinh, and H. D. Le, "Investigating Market Strength Prediction with CNNs on Candlestick Chart Images," in Proc. Asia Conf. Machine Learning and Computing (ACMLC), 2024, pp. 120–127, doi: 10.1145/3690771.3690776.',
        "year": 2024,
        "cluster": "Candlestick Image & Multimodal CNN-LSTM",
        "tujuan": "Mengevaluasi kemampuan arsitektur CNN dalam memprediksi kekuatan tren dari citra grafik candlestick.",
        "metode": "2D-CNN pada citra grafik candlestick.",
        "dataset": "Grafik candlestick historis pasar saham.",
        "gap": "Belum menyertakan fusi cabang LSTM atau evaluasi komparatif terhadap baseline 1D-CNN-LSTM dan LSTM dengan anggaran parameter setara.",
    },
    {
        "id": 10,
        "cite_short": "Norasaed & Siriborvornratanakul (2024)",
        "ieee": 'W. Norasaed and T. Siriborvornratanakul, "Market movement prediction using chart patterns and attention mechanism," Discover Analytics, vol. 2, 2024, doi: 10.1007/s44257-023-00007-6.',
        "year": 2024,
        "cluster": "Candlestick Image & Multimodal CNN-LSTM",
        "tujuan": "Menggabungkan pola grafik candlestick dan mekanisme atensi untuk memprediksi arah pergerakan pasar.",
        "metode": "CNN + Attention pada representasi visual grafik.",
        "dataset": "Data pasar finansial historis.",
        "gap": "Belum memvalidasi ketahanan Walk-Forward multi-fold maupun efek fitur morfologi candlestick eksplisit pada pasangan XAU/USD.",
    },
    {
        "id": 11,
        "cite_short": "Palash et al. (2024)",
        "ieee": 'M. I. Palash, S. R. Misty, and M. S. Alam, "Automated Recognition of Harmonic Patterns in Candlestick Chart: A Comparative Study of Machine Learning and Deep Learning Approaches," in Proc. IEEE ICCIT, 2024, pp. 551–556, doi: 10.1109/iccit64611.2024.11022580.',
        "year": 2024,
        "cluster": "Candlestick Image & Multimodal CNN-LSTM",
        "tujuan": "Membandingkan metode ML dan DL untuk deteksi otomatis pola harmonik pada grafik candlestick.",
        "metode": "CNN vs metode klasifikasi klasik pada citra pola grafik.",
        "dataset": "Citra grafik candlestick teranotasi.",
        "gap": "Fokus pada klasifikasi bentuk pola statis, bukan peramalan probabilistik pergerakan arah bar berikutnya maupun simulasi trading pasca-spread.",
    },
    {
        "id": 12,
        "cite_short": "Hewamalage et al. (2022)",
        "ieee": 'H. Hewamalage, K. Ackermann, and C. Bergmeir, "Forecast evaluation for data scientists: common pitfalls and best practices," Data Mining and Knowledge Discovery, vol. 36, pp. 788–832, 2022, doi: 10.1007/s10618-022-00894-5.',
        "year": 2022,
        "cluster": "Leakage-Free Evaluation & Backtesting Rigor",
        "tujuan": "Mengidentifikasi jebakan evaluasi peramalan (data leakage, ilusi skala/R2, pemilihan metrik tidak tepat).",
        "metode": "Analisis metodologis dan studi empiris protokol partisi deret waktu.",
        "dataset": "Berbagai benchmark deret waktu publik.",
        "gap": "Memberikan kerangka metodologis umum, namun belum diaplikasikan secara khusus pada evaluasi multimodal candlestick-LSTM untuk XAU/USD.",
    },
    {
        "id": 13,
        "cite_short": "Olorunnimbe & Viktor (2022)",
        "ieee": 'K. Olorunnimbe and H. L. Viktor, "Deep learning in the stock market—a systematic survey of practice, backtesting, and applications," Artificial Intelligence Review, vol. 56, pp. 2057–2109, 2022, doi: 10.1007/s10462-022-10226-0.',
        "year": 2022,
        "cluster": "Leakage-Free Evaluation & Backtesting Rigor",
        "tujuan": "Meninjau secara sistematis praktik deep learning finansial termasuk kelemahan backtesting dan validasi.",
        "metode": "Systematic Literature Review (SLR) praktik backtesting DL.",
        "dataset": "Survei lintas studi pasar modal dan forex.",
        "gap": "Menyoroti bahwa mayoritas studi gagal memasukkan biaya transaksi/spread dan walk-forward validation secara konsisten.",
    },
    {
        "id": 14,
        "cite_short": "Giantsidi & Tarantola (2025)",
        "ieee": 'S. Giantsidi and C. Tarantola, "Deep learning for financial forecasting: A review of recent trends," International Review of Economics & Finance, vol. 101, 104719, 2025, doi: 10.1016/j.iref.2025.104719.',
        "year": 2025,
        "cluster": "Leakage-Free Evaluation & Backtesting Rigor",
        "tujuan": "Merangkum tren mutakhir model sekuensial, CNN, hybrid multimodal, dan tantangan non-stasioneritas pasar.",
        "metode": "Tinjauan komprehensif literatur deep learning finansial 2020–2025.",
        "dataset": "Korpus artikel riset pasar saham, komoditas, dan valas.",
        "gap": "Menegaskan perlunya pembandingan terkontrol (apple-to-apple) antar arsitektur unimodal dan multimodal di bawah rezim pasar berubah.",
    },
]


def load_context() -> dict:
    meta = json.loads((ROOT / "data" / "data_metadata.json").read_text(encoding="utf-8"))
    exp = json.loads((ROOT / "results" / "experiment_results.json").read_text(encoding="utf-8"))
    sha_text = (ROOT / "SHA256SUMS.txt").read_text(encoding="utf-8").strip()
    try:
        git_hash = subprocess.check_output(
            ["git", "rev-parse", "--short", "HEAD"], cwd=str(ROOT), text=True
        ).strip()
    except Exception:
        git_hash = "d6bbad0"
    return {
        "meta": meta,
        "exp": exp,
        "sha": sha_text,
        "git_hash": git_hash,
        "fig_dir": ROOT / "results" / "figures",
    }


def _set_cell_shading(cell, fill_hex: str) -> None:
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def _set_cell_margins(cell, top=80, bottom=80, left=110, right=110) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for side, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def _set_table_borders(table, border_hex: str = BORDER_HEX) -> None:
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="6" w:space="0" w:color="{border_hex}"/>'
        f'<w:bottom w:val="single" w:sz="6" w:space="0" w:color="{border_hex}"/>'
        f'<w:left w:val="single" w:sz="4" w:space="0" w:color="{border_hex}"/>'
        f'<w:right w:val="single" w:sz="4" w:space="0" w:color="{border_hex}"/>'
        f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        f'<w:insideV w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        f"</w:tblBorders>"
    )
    tblPr.append(borders)


def _add_page_number_field(run) -> None:
    fldChar1 = parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls("w"))
    instrText = parse_xml(r'<w:instrText %s xml:space="preserve"> PAGE </w:instrText>' % nsdecls("w"))
    fldChar2 = parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls("w"))
    fldChar3 = parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls("w"))
    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)
    run._r.append(fldChar3)


def create_polban_doc(
    header_left: str = "25TI3102 Metodologi Penelitian",
    header_right: str = f"{STUDENT_NAME} ({STUDENT_NIM})",
    landscape: bool = False,
    font_size_pt: float = 10.5,
) -> Document:
    doc = Document()
    sec = doc.sections[0]
    if landscape:
        sec.orientation = WD_ORIENT.LANDSCAPE
        sec.page_width = Cm(29.7)
        sec.page_height = Cm(21.0)
        sec.top_margin = Cm(1.2)
        sec.bottom_margin = Cm(1.2)
        sec.left_margin = Cm(1.4)
        sec.right_margin = Cm(1.4)
    else:
        sec.page_width = Cm(21.0)
        sec.page_height = Cm(29.7)
        sec.top_margin = Cm(2.0)
        sec.bottom_margin = Cm(2.0)
        sec.left_margin = Cm(2.2)
        sec.right_margin = Cm(2.2)

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(font_size_pt)
    normal.font.color.rgb = DARK_RGB
    normal.paragraph_format.space_after = Pt(4)
    normal.paragraph_format.line_spacing = 1.15

    # Header with bottom rule
    hdr = sec.header
    hp = hdr.paragraphs[0]
    hp.paragraph_format.space_after = Pt(2)
    r_l = hp.add_run(f"{header_left}\t\t{header_right}")
    r_l.font.name = "Times New Roman"
    r_l.font.size = Pt(8.5)
    r_l.font.color.rgb = MUTED_RGB
    pBdr = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="4" w:space="2" w:color="94A3B8"/></w:pBdr>')
    hp._p.get_or_add_pPr().append(pBdr)

    # Footer with page number
    ftr = sec.footer
    fp = ftr.paragraphs[0]
    fp.paragraph_format.space_before = Pt(2)
    pBdr_f = parse_xml(f'<w:pBdr {nsdecls("w")}><w:top w:val="single" w:sz="4" w:space="2" w:color="94A3B8"/></w:pBdr>')
    fp._p.get_or_add_pPr().append(pBdr_f)
    rf1 = fp.add_run("Program Studi D4 Teknik Informatika — JTK POLBAN\t\tHalaman ")
    rf1.font.name = "Times New Roman"
    rf1.font.size = Pt(8.5)
    rf1.font.color.rgb = MUTED_RGB
    rf_pg = fp.add_run()
    rf_pg.font.name = "Times New Roman"
    rf_pg.font.size = Pt(8.5)
    rf_pg.font.color.rgb = MUTED_RGB
    _add_page_number_field(rf_pg)

    return doc


def add_banner_title(doc: Document, badge: str, title: str, subtitle: str = "") -> None:
    p_badge = doc.add_paragraph()
    p_badge.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_badge.paragraph_format.space_after = Pt(2)
    rb = p_badge.add_run(badge)
    rb.bold = True
    rb.font.size = Pt(11.5)
    rb.font.color.rgb = NAVY_RGB

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_after = Pt(3)
    rt = p_title.add_run(title)
    rt.bold = True
    rt.font.size = Pt(13.5)
    rt.font.color.rgb = DARK_RGB

    if subtitle:
        p_sub = doc.add_paragraph()
        p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_sub.paragraph_format.space_after = Pt(6)
        rs = p_sub.add_run(subtitle)
        rs.italic = True
        rs.font.size = Pt(9.5)
        rs.font.color.rgb = MUTED_RGB


def add_identity_box(doc: Document, modul_label: str, sub_cpmk: str, bobot: str) -> None:
    rows = [
        ("Nama / NIM", f"{STUDENT_NAME} / {STUDENT_NIM}"),
        ("Program Studi / Jurusan", PRODI_INFO),
        ("Mata Kuliah / Semester", COURSE_INFO),
        ("Topik Riset", RESEARCH_TITLE_ID),
        ("Identitas Modul", f"{modul_label} | Bobot: {bobot}"),
        ("Capaian (Sub-CPMK)", sub_cpmk),
    ]
    tbl = doc.add_table(rows=len(rows), cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    _set_table_borders(tbl, NAVY_HEX)
    widths = [Cm(4.5), Cm(12.1)]
    for i, (k, v) in enumerate(rows):
        row = tbl.rows[i]
        c0, c1 = row.cells[0], row.cells[1]
        c0.width, c1.width = widths[0], widths[1]
        _set_cell_shading(c0, LIGHT_NAVY_HEX)
        _set_cell_margins(c0, 60, 60, 100, 100)
        _set_cell_margins(c1, 60, 60, 100, 100)
        p0 = c0.paragraphs[0]
        p0.paragraph_format.space_after = Pt(0)
        r0 = p0.add_run(k)
        r0.bold = True
        r0.font.size = Pt(9.5)
        r0.font.color.rgb = NAVY_RGB

        p1 = c1.paragraphs[0]
        p1.paragraph_format.space_after = Pt(0)
        r1 = p1.add_run(v)
        r1.font.size = Pt(9.5)
    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_after = Pt(4)


def add_h1(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.bold = True
    r.font.size = Pt(12)
    r.font.color.rgb = NAVY_RGB
    pBdr = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="4" w:space="1" w:color="CBD5E1"/></w:pBdr>')
    p._p.get_or_add_pPr().append(pBdr)


def add_h2(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.bold = True
    r.font.size = Pt(10.8)
    r.font.color.rgb = NAVY_RGB


def add_para(doc: Document, text: str, bold_prefix: str = "", italic: bool = False, justify: bool = True, space_after: float = 4.0) -> None:
    p = doc.add_paragraph()
    if justify:
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_after = Pt(space_after)
    if bold_prefix:
        rp = p.add_run(bold_prefix)
        rp.bold = True
    r = p.add_run(text)
    r.italic = italic


def add_bullets(doc: Document, items: list[tuple[str, str]] | list[str]) -> None:
    for it in items:
        p = doc.add_paragraph(style="List Bullet")
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.space_after = Pt(2.5)
        if isinstance(it, tuple):
            rp = p.add_run(it[0])
            rp.bold = True
            p.add_run(it[1])
        else:
            p.add_run(it)


def add_styled_table(
    doc: Document,
    headers: list[str],
    rows: list[list[str]],
    col_widths_cm: list[float] | None = None,
    font_size: float = 9.0,
) -> None:
    tbl = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    _set_table_borders(tbl)

    # Header row
    hdr_cells = tbl.rows[0].cells
    trPr = tbl.rows[0]._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:tblHeader"))
    for j, h in enumerate(headers):
        c = hdr_cells[j]
        if col_widths_cm:
            c.width = Cm(col_widths_cm[j])
        _set_cell_shading(c, NAVY_HEX)
        _set_cell_margins(c, 70, 70, 90, 90)
        c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = c.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(h)
        r.bold = True
        r.font.size = Pt(font_size)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    for i, row_data in enumerate(rows):
        row = tbl.rows[i + 1]
        bg = SUBTLE_GRAY_HEX if i % 2 == 1 else "FFFFFF"
        for j, val in enumerate(row_data):
            c = row.cells[j]
            if col_widths_cm:
                c.width = Cm(col_widths_cm[j])
            _set_cell_shading(c, bg)
            _set_cell_margins(c, 55, 55, 85, 85)
            p = c.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(str(val))
            r.font.size = Pt(font_size)
            if j == 0 and len(headers) <= 4:
                r.bold = True

    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_after = Pt(3)


def add_figure(doc: Document, img_path: Path, caption: str, width_inches: float = 6.2) -> None:
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(4)
    p_img.paragraph_format.space_after = Pt(2)
    p_img.paragraph_format.keep_with_next = True
    p_img.add_run().add_picture(str(img_path), width=Inches(width_inches))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_after = Pt(6)
    rc = p_cap.add_run(caption)
    rc.italic = True
    rc.font.size = Pt(9.0)
    rc.font.color.rgb = MUTED_RGB


def add_callout(doc: Document, title: str, body: str) -> None:
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    _set_table_borders(tbl, NAVY_HEX)
    c = tbl.rows[0].cells[0]
    c.width = Cm(16.6)
    _set_cell_shading(c, LIGHT_NAVY_HEX)
    _set_cell_margins(c, 80, 80, 120, 120)
    p = c.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_after = Pt(0)
    rt = p.add_run(f"{title}: ")
    rt.bold = True
    rt.font.size = Pt(9.5)
    rt.font.color.rgb = NAVY_RGB
    rb = p.add_run(body)
    rb.font.size = Pt(9.5)
    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_after = Pt(4)

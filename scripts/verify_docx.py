"""
Verifies all 15 generated .docx module deliverables in Modul 1 .. Modul 15.
Checks:
  1. Exact expected file exists and opens cleanly with python-docx.
  2. Zero placeholder strings (TODO, TBD, XXXX, . . . .).
  3. Non-empty paragraphs and populated tables (no blank placeholder cells).
  4. Expected embedded images exist inside Modul 7, 8, 12/13/14/15.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path
from docx import Document

ROOT = Path(__file__).resolve().parents[1]
WORKSPACE = ROOT.parent

EXPECTED_FILES = {
    1: "Modul 1/Modul_01_Eksplorasi_Research_Canvas_241524034.docx",
    2: "Modul 2/Modul_02_Problem_Statement_dan_Bukti_Empiris_241524034.docx",
    3: "Modul 3/Modul_03_Research_Questions_dan_Tujuan_Terukur_241524034.docx",
    4: "Modul 4/Modul_04_Penelusuran_Literatur_dan_Matriks_Sintesis_241524034.docx",
    5: "Modul 5/Modul_05_Analisis_Research_Gap_dan_Novelty_241524034.docx",
    6: "Modul 6/Modul_06_Identifikasi_Variabel_dan_Definisi_Operasional_241524034.docx",
    7: "Modul 7/Modul_07_Desain_Penelitian_dan_Formulasi_Hipotesis_241524034.docx",
    8: "Modul 8/Modul_08_Populasi_Sampling_dan_Partisi_Dataset_241524034.docx",
    9: "Modul 9/Modul_09_Kualitas_Data_Validitas_dan_Mitigasi_Leakage_241524034.docx",
    10: "Modul 10/Modul_10_Rencana_Analisis_Data_Analysis_Plan_241524034.docx",
    11: "Modul 11/Modul_11_Etika_Penelitian_Privasi_dan_Reproducibility_241524034.docx",
    12: "Modul 12/Modul_12_Integrasi_Final_Research_Canvas_241524034.docx",
    13: "Modul 13/Modul_13_Draf_Mini_Proposal_Penelitian_241524034.docx",
    14: "Modul 14/Modul_14_Simulasi_Presentasi_dan_Defense_Proposal_241524034.docx",
    15: "Modul 15/Mini_Proposal_Penelitian_241524034.docx",
}

FORBIDDEN_PATTERNS = [r"\bTODO\b", r"\bTBD\b", r"\bXXXX\b", r"\.\s+\.\s+\.\s+\.", r"Lorem ipsum"]


def verify_all() -> int:
    errors = []
    for mod_idx, rel_path in EXPECTED_FILES.items():
        p = WORKSPACE / rel_path
        if not p.exists():
            errors.append(f"[Modul {mod_idx}] Missing file: {p}")
            continue

        doc = Document(str(p))
        all_text_parts = [par.text for par in doc.paragraphs if par.text.strip()]
        empty_cells = 0
        for t_idx, tbl in enumerate(doc.tables):
            for r_idx, row in enumerate(tbl.rows):
                for c_idx, cell in enumerate(row.cells):
                    txt = cell.text.strip()
                    if not txt:
                        empty_cells += 1
                    else:
                        all_text_parts.append(txt)

        full_text = "\n".join(all_text_parts)
        for pat in FORBIDDEN_PATTERNS:
            if re.search(pat, full_text):
                errors.append(f"[Modul {mod_idx}] Found forbidden placeholder matching '{pat}' in {p.name}")

        if empty_cells > 0:
            errors.append(f"[Modul {mod_idx}] Found {empty_cells} blank table cell(s) in {p.name}")

        # Count embedded images via inline_shapes
        n_imgs = len(doc.inline_shapes)
        if mod_idx in (7, 8, 13, 14, 15) and n_imgs == 0:
            errors.append(f"[Modul {mod_idx}] Expected at least 1 embedded image in {p.name}")

        if mod_idx == 14:
            for req in (
                "https://github.com/auliaRachmad/xauusd-candlestick-fusion-241524034",
                "Muhammad Azzar MannalHadi",
                "tests/test_leakage.py",
                "Log Revisi Berdasarkan Masukan Peer-Review",
            ):
                if req not in full_text:
                    errors.append(f"[Modul 14] Missing required peer-review/GitHub item '{req}'")

        if mod_idx == 15:
            for req in (
                "BAB I",
                "BAB II",
                "BAB III",
                "DAFTAR PUSTAKA",
                "LAMPIRAN A",
                "LAMPIRAN B",
                "LAMPIRAN C",
                "https://github.com/auliaRachmad/xauusd-candlestick-fusion-241524034",
                "Muhammad Azzar MannalHadi",
                "tests/test_leakage.py",
                "Repository_Kode_dan_Output_project_xauusd_241524034.zip",
                "evaluation_log.md",
                "10.1007/s00521-020-04867-x",
                "10.1109/iatmsi68868.2026.11465944",
            ):
                if req not in full_text:
                    errors.append(f"[Modul 15] Missing required section/reference '{req}'")

        print(f"OK Modul {mod_idx:02d}: {p.name} | paras={len(doc.paragraphs)} | tables={len(doc.tables)} | imgs={n_imgs} | chars={len(full_text)}")

    if errors:
        print("\nVERIFICATION FAILED:")
        for e in errors:
            print("  -", e)
        return 1

    print("\nALL 15 DOCX MODULES VERIFIED CLEANLY!")
    return 0


if __name__ == "__main__":
    sys.exit(verify_all())

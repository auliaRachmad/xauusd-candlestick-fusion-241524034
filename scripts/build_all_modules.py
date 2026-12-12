"""
Orchestrates generation of all 15 .docx module deliverables (Modul 01 .. Modul 15).
"""
from __future__ import annotations

import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS_DIR))

from docx_helpers import load_context
from build_mod_1_to_10 import (
    build_modul_01,
    build_modul_02,
    build_modul_03,
    build_modul_04,
    build_modul_05,
    build_modul_06,
    build_modul_07,
    build_modul_08,
    build_modul_09,
    build_modul_10,
)
from build_mod_11_to_15 import (
    build_modul_11,
    build_modul_12,
    build_modul_13,
    build_modul_14,
    build_modul_15,
)


def main() -> None:
    ctx = load_context()
    builders = [
        build_modul_01,
        build_modul_02,
        build_modul_03,
        build_modul_04,
        build_modul_05,
        build_modul_06,
        build_modul_07,
        build_modul_08,
        build_modul_09,
        build_modul_10,
        build_modul_11,
        build_modul_12,
        build_modul_13,
        build_modul_14,
        build_modul_15,
    ]
    for fn in builders:
        out_path = fn(ctx)
        print("Built:", out_path)


if __name__ == "__main__":
    main()

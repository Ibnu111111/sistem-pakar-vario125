#!/usr/bin/env python3
"""Membangun static/js/kb_data.js (basis pengetahuan terbenam untuk mode offline web)
dari rules.json, sehingga satu-satunya sumber kebenaran adalah rules.json.

Jalankan setiap kali rules.json diubah:
    python build_kb_data.py
"""

import json
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SUMBER = os.path.join(BASE_DIR, "rules.json")
TUJUAN = os.path.join(BASE_DIR, "static", "js", "kb_data.js")


def main() -> None:
    with open(SUMBER, "r", encoding="utf-8") as f:
        kb = json.load(f)
    isi = "window.EMBEDDED_KB = " + json.dumps(kb, ensure_ascii=True, indent=2) + ";\n"
    with open(TUJUAN, "w", encoding="utf-8", newline="\n") as f:
        f.write(isi)
    print(f"kb_data.js dibangun dari rules.json ({len(kb['aturan'])} aturan).")


if __name__ == "__main__":
    main()

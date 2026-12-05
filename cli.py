#!/usr/bin/env python3
"""Aplikasi CLI Interaktif Sistem Pakar Diagnosis Honda Vario 125 eSP (PGM-FI)
Metode: Forward Chaining + Certainty Factor (CF)
"""

import os
import sys
from expert_system import ExpertSystem, InputError

KB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "rules.json")


def print_banner():
    print("=" * 75)
    print("  SISTEM PAKAR DIAGNOSIS KERUSAKAN MOTOR INJEKSI")
    print("  HONDA VARIO 125 eSP PGM-FI (K60)")
    print("  Metode: Forward Chaining + Certainty Factor")
    print("=" * 75)
    print("  Catatan: hasil bersifat edukatif/dugaan awal berbasis aturan, bukan")
    print("  pengganti pemeriksaan teknisi atau manual servis resmi.")
    print("=" * 75)


def pilih_skenario(es: ExpertSystem):
    scenarios = list(es.get_scenarios().items())
    print("\n--- PILIH SKENARIO PENGUJIAN ---")
    for idx, (nama, sc) in enumerate(scenarios, 1):
        print(f"[{idx}] {nama}")
        print(f"    Deskripsi : {sc['deskripsi']}")
        print(f"    Gejala    : {', '.join(sc['gejala'].keys())}")
    print("[0] Batal (Kembali ke menu utama)")
    
    pilihan = input("\nPilih nomor skenario: ").strip()
    if pilihan == "0" or not pilihan.isdigit():
        return None
    idx = int(pilihan) - 1
    if 0 <= idx < len(scenarios):
        nama, sc = scenarios[idx]
        print(f"\nMenjalankan {nama}...")
        return sc["gejala"]
    return None


def konsultasi_interaktif(es: ExpertSystem):
    print("\n--- KONSULTASI INTERAKTIF ---")
    print("Jawab setiap pertanyaan gejala dengan pilihan tingkat keyakinan:")
    print("  [4] Pasti                 (CF: 1.0)")
    print("  [3] Hampir Pasti          (CF: 0.8)")
    print("  [2] Cukup Yakin           (CF: 0.6)")
    print("  [1] Mungkin               (CF: 0.4)")
    print("  [0] Tidak Ada / Tidak Yakin (CF: 0.0)")
    print("-" * 75)

    cf_map = {"4": 1.0, "3": 0.8, "2": 0.6, "1": 0.4, "0": 0.0, "": 0.0}
    input_cf = {}

    gejala_list = es.kb.get("gejala", [])
    for idx, g in enumerate(gejala_list, 1):
        kode = g["kode"]
        nama = g["nama"]
        ans = input(f"[{idx}/{len(gejala_list)}] Apakah mengalami: {nama}? (0-4, default 0): ").strip()
        val = cf_map.get(ans, 0.0)
        if val > 0.0:
            input_cf[kode] = val

    return input_cf


def tampilkan_hasil(res: dict):
    print("\n" + "=" * 75)
    print("  HASIL DIAGNOSIS SISTEM PAKAR")
    print("=" * 75)

    if not res["sukses"] or not res["diagnosa_utama"]:
        print("\n[!] TIDAK DITEMUKAN KESIMPULAN KERUSAKAN YANG COCOK.")
        print("    Gejala yang dimasukkan belum memenuhi aturan mana pun dalam basis pengetahuan.")
        print("=" * 75)
        return

    utama = res["diagnosa_utama"]
    print(f"\nDIAGNOSA UTAMA:")
    print(f"   Kode Kerusakan    : {utama['kode']}")
    print(f"   Nama Kerusakan    : {utama['nama']}")
    print(f"   Tingkat Kepastian : {utama['persentase']}% (CF: {utama['cf']:.4f})")
    print(f"   Status Keyakinan  : {utama['label_keyakinan']}")
    print(f"\nREKOMENDASI SOLUSI:")
    print(f"   {utama['saran']}")
    print(f"\nSUKU CADANG TERKAIT (KATALOG HONDA K60):")
    print(f"   {utama['komponen_katalog'] or '-'}")

    alternatif = res["kesimpulan"][1:]
    if alternatif:
        print(f"\nKEMUNGKINAN KERUSAKAN LAINNYA ({len(alternatif)} Terdeteksi):")
        for alt in alternatif:
            print(f"   - [{alt['kode']}] {alt['nama']} -> {alt['persentase']}% (CF: {alt['cf']:.4f})")
            print(f"     Saran: {alt['saran']}")

    print("\nTRANSPARANSI INFERENSI (EXPLANATION FACILITY):")
    print(f"   - Fakta Perantara : {len(res['fakta_antara'])} terbentuk")
    for f in res["fakta_antara"]:
        print(f"     - [{f['kode']}] {f['nama']} (CF: {f['cf']:.4f})")
    print(f"   - Aturan Terpicu  : {len(res['jejak_aturan'])} aturan aktif")
    for r in res["jejak_aturan"]:
        print(f"     - Aturan {r['id']}: JIKA {' AND '.join(r['jika'])} MAKA {r['maka']} (CF: {r['cf_hasil']:.4f})")

    print("\n" + "=" * 75)


def jalankan_diagnosis(es: ExpertSystem, input_cf: dict):
    """Menjalankan inferensi dan menampilkan hasil; masukan tidak valid dilaporkan, bukan crash."""
    try:
        res = es.diagnose(input_cf)
    except InputError as e:
        print(f"Masukan tidak valid: {e}")
        return
    tampilkan_hasil(res)


def main():
    print_banner()
    try:
        es = ExpertSystem(KB_PATH)
    except (FileNotFoundError, ValueError) as e:
        print(f"Gagal memuat basis pengetahuan: {e}")
        sys.exit(1)
    val = es.validate()
    print(f"Status Basis Pengetahuan: {'OK' if val['valid'] else 'GALAT'}")
    print(f"Total: {val['stats']['total_gejala']} Gejala | {val['stats']['total_aturan']} Aturan | {val['stats']['total_kesimpulan']} Kesimpulan\n")

    while True:
        print("\n--- MENU UTAMA ---")
        print("[1] Konsultasi Diagnosis Baru")
        print("[2] Uji Cepat Skenario Kerusakan")
        print("[3] Lihat Basis Pengetahuan (Gejala, Aturan, Solusi)")
        print("[4] Cek Validasi Integritas Rules")
        print("[0] Keluar")

        pilihan = input("\nPilih menu [0-4]: ").strip()

        if pilihan == "1":
            input_cf = konsultasi_interaktif(es)
            if input_cf:
                jalankan_diagnosis(es, input_cf)
            else:
                print("Tidak ada gejala yang dipilih.")
        elif pilihan == "2":
            input_cf = pilih_skenario(es)
            if input_cf:
                jalankan_diagnosis(es, input_cf)
        elif pilihan == "3":
            print(f"\n--- BASIS PENGETAHUAN ---")
            print(f"1. Gejala ({len(es.kb.get('gejala', []))}):")
            for g in es.kb.get("gejala", []):
                print(f"   [{g['kode']}] {g['nama']}")
            print(f"\n2. Kesimpulan Kerusakan ({len(es.kb.get('kesimpulan', []))}):")
            for k in es.kb.get("kesimpulan", []):
                print(f"   [{k['kode']}] {k['nama']}")
            print(f"\n3. Aturan / Rules ({len(es.kb.get('aturan', []))}):")
            for r in es.kb.get("aturan", []):
                print(f"   [{r['id']}] JIKA {' AND '.join(r['jika'])} MAKA {r['maka']} (CF pakar: {r['cf_pakar']})")
        elif pilihan == "4":
            v = es.validate()
            print(f"\nStatus Validasi: {'VALID' if v['valid'] else 'TIDAK VALID'}")
            print(f"Errors   : {v['errors'] if v['errors'] else 'Tidak ada'}")
            print(f"Warnings : {v['warnings'] if v['warnings'] else 'Tidak ada'}")
        elif pilihan == "0":
            print("\nTerima kasih telah menggunakan Sistem Pakar Vario 125 eSP.")
            sys.exit(0)
        else:
            print("Pilihan tidak valid.")


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print("\nProgram dihentikan.")

"""Modul Sistem Pakar Diagnosis Kerusakan Motor Injeksi Honda Vario 125 eSP (PGM-FI)
Metode: Forward Chaining + Certainty Factor (CF)
"""

import json
import math
import os
from typing import Dict, List, Tuple, Any, Optional


class InputError(ValueError):
    """Masukan gejala tidak valid: bukan kamus, kode gejala tidak dikenal,
    nilai CF bukan angka, atau nilai CF di luar rentang 0.0 - 1.0."""


class ExpertSystem:
    def __init__(self, kb_path: str = "rules.json"):
        self.kb_path = kb_path
        self.kb = self._load_kb(kb_path)
        self.gejala_map = {g["kode"]: g for g in self.kb.get("gejala", [])}
        self.fakta_antara_map = {f["kode"]: f for f in self.kb.get("fakta_antara", [])}
        self.kesimpulan_map = {k["kode"]: k for k in self.kb.get("kesimpulan", [])}
        self.aturan_list = self.kb.get("aturan", [])

    def _load_kb(self, path: str) -> dict:
        if not os.path.exists(path):
            raise FileNotFoundError(f"Berkas basis pengetahuan tidak ditemukan: {path}")
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)

    def validate(self) -> Dict[str, Any]:
        """Validasi integritas basis pengetahuan."""
        errors = []
        warnings = []
        gejala = set(self.gejala_map.keys())
        antara = set(self.fakta_antara_map.keys())
        kesimpulan = set(self.kesimpulan_map.keys())
        valid_codes = gejala | antara | kesimpulan

        # Cek premis dan kesimpulan tiap aturan
        for r in self.aturan_list:
            rid = r.get("id", "Tanpa-ID")
            for p in r.get("jika", []):
                if p not in valid_codes:
                    errors.append(f"Aturan {rid}: Premis '{p}' tidak terdaftar dalam basis pengetahuan.")
            maka = r.get("maka")
            if maka not in (antara | kesimpulan):
                errors.append(f"Aturan {rid}: Konsekuensi/maka '{maka}' tidak terdaftar sebagai fakta antara atau kesimpulan.")
            cf = r.get("cf_pakar", 0.0)
            if not (0.0 <= cf <= 1.0):
                warnings.append(f"Aturan {rid}: Nilai CF pakar ({cf}) di luar rentang normal 0.0 - 1.0.")

        # Cek kesimpulan yang tidak pernah tercapai
        dipakai = {r["maka"] for r in self.aturan_list}
        for k in kesimpulan:
            if k not in dipakai:
                warnings.append(f"Kesimpulan {k} ({self.kesimpulan_map[k]['nama']}): Tidak pernah menjadi target aturan mana pun.")

        return {
            "valid": len(errors) == 0,
            "errors": errors,
            "warnings": warnings,
            "stats": {
                "total_gejala": len(gejala),
                "total_fakta_antara": len(antara),
                "total_kesimpulan": len(kesimpulan),
                "total_aturan": len(self.aturan_list)
            }
        }

    def bersihkan_input(self, input_cf: Any) -> Dict[str, float]:
        """Memvalidasi masukan gejala lalu mengembalikan hanya gejala ber-CF positif.

        Aturan validasi:
          - masukan harus berupa kamus {kode_gejala: CF};
          - kode harus terdaftar sebagai gejala (G..), bukan fakta antara/kesimpulan;
          - CF harus angka (bukan teks/boolean) pada rentang 0.0 - 1.0;
          - CF = 0.0 berarti gejala tidak dialami dan diabaikan.

        Raises:
            InputError: bila salah satu aturan di atas dilanggar.
        """
        if not isinstance(input_cf, dict):
            raise InputError("masukan gejala harus berupa kamus {kode_gejala: CF}")
        bersih = {}
        for kode, nilai in input_cf.items():
            if kode not in self.gejala_map:
                raise InputError(f"kode gejala tidak dikenal: {kode!r}")
            if isinstance(nilai, bool) or not isinstance(nilai, (int, float)):
                raise InputError(f"nilai CF untuk {kode} harus berupa angka, bukan {nilai!r}")
            if not math.isfinite(nilai) or not 0.0 <= nilai <= 1.0:
                raise InputError(f"nilai CF untuk {kode} harus pada rentang 0.0 - 1.0 (diterima: {nilai})")
            if nilai > 0.0:
                bersih[kode] = float(nilai)
        return bersih

    def get_confidence_label(self, cf: float) -> Tuple[str, str]:
        """Mengembalikan label dan kategori warna untuk nilai CF."""
        pct = cf * 100.0
        if pct >= 80.0:
            return "Sangat Yakin", "success"
        elif pct >= 60.0:
            return "Yakin", "primary"
        elif pct >= 40.0:
            return "Cukup Yakin", "warning"
        elif pct >= 20.0:
            return "Sedikit Yakin", "secondary"
        else:
            return "Kemungkinan Rendah", "danger"

    def diagnose(self, input_cf: Dict[str, float]) -> Dict[str, Any]:
        """Menjalankan mesin inferensi Forward Chaining dengan Certainty Factor.
        
        Args:
            input_cf: Dict dengan key kode gejala (misal 'G01') dan value CF pengguna (0.0 - 1.0).
            
        Returns:
            Dict berisi kesimpulan terurut, fakta antara, jejak aturan aktif, dan rincian langkah perhitungan.

        Raises:
            InputError: bila masukan gejala tidak valid (lihat bersihkan_input).
        """
        # Validasi masukan; hanya gejala ber-CF positif yang menjadi fakta awal
        masukan = self.bersihkan_input(input_cf)
        fakta = dict(masukan)
        jejak_aturan = []
        aturan_aktif = {}
        riwayat_iterasi = []
        
        berubah = True
        iterasi = 0
        
        while berubah:
            berubah = False
            iterasi += 1
            per_target = {}
            aturan_terpicu_iterasi = []
            
            for r in self.aturan_list:
                rid = r["id"]
                # Forward chaining: periksa apakah seluruh premis terpenuhi
                if all(p in fakta and fakta[p] > 0 for p in r["jika"]):
                    cf_premis = min(fakta[p] for p in r["jika"])
                    cf_pakar = float(r.get("cf_pakar", 0.0))
                    cf_r = cf_premis * cf_pakar
                    target = r["maka"]
                    
                    per_target.setdefault(target, []).append({
                        "aturan_id": rid,
                        "premis": r["jika"],
                        "premis_cf": {p: fakta[p] for p in r["jika"]},
                        "cf_premis": cf_premis,
                        "cf_pakar": cf_pakar,
                        "cf_hasil": cf_r,
                        "target": target
                    })
                    aturan_aktif[rid] = {
                        "aturan_id": rid,
                        "premis": r["jika"],
                        "target": target,
                        "cf_premis": cf_premis,
                        "cf_pakar": cf_pakar,
                        "cf_hasil": cf_r
                    }
                    aturan_terpicu_iterasi.append(rid)
            
            # Kombinasi CF untuk target yang sama
            kombinasi_langkah = {}
            for target, daftar in per_target.items():
                gab = 0.0
                langkah_target = []
                for idx, item in enumerate(daftar):
                    cf = item["cf_hasil"]
                    if idx == 0:
                        gab = cf
                        langkah_target.append({
                            "tahap": 1,
                            "aturan": item["aturan_id"],
                            "cf_input": cf,
                            "cf_gabung": gab,
                            "rumus": f"CF_awal = {cf:.4f}"
                        })
                    else:
                        cf_lama = gab
                        gab = cf_lama + cf * (1.0 - cf_lama)
                        langkah_target.append({
                            "tahap": idx + 1,
                            "aturan": item["aturan_id"],
                            "cf_input": cf,
                            "cf_sebelum": cf_lama,
                            "cf_gabung": gab,
                            "rumus": f"{cf_lama:.4f} + {cf:.4f} x (1 - {cf_lama:.4f}) = {gab:.4f}"
                        })
                kombinasi_langkah[target] = langkah_target
                
                # Periksa konvergensi
                if abs(fakta.get(target, 0.0) - gab) > 1e-12:
                    fakta[target] = gab
                    berubah = True
                    
            riwayat_iterasi.append({
                "iterasi": iterasi,
                "aturan_terpicu": aturan_terpicu_iterasi,
                "kombinasi": kombinasi_langkah
            })

        # Susun jejak aturan
        for rid, info in aturan_aktif.items():
            r = next((x for x in self.aturan_list if x["id"] == rid), None)
            if r:
                jejak_aturan.append({
                    "id": rid,
                    "jika": r["jika"],
                    "jika_nama": [self.get_item_name(p) for p in r["jika"]],
                    "maka": r["maka"],
                    "maka_nama": self.get_item_name(r["maka"]),
                    "cf_pakar": r.get("cf_pakar", 0.0),
                    "cf_premis": round(info["cf_premis"], 4),
                    "cf_hasil": round(info["cf_hasil"], 4),
                    "dasar": r.get("dasar", ""),
                    "status": r.get("status", "")
                })

        # Filter kesimpulan diagnosis (K...)
        hasil_kesimpulan = []
        for k_code, k_obj in self.kesimpulan_map.items():
            cf_val = fakta.get(k_code, 0.0)
            if cf_val > 0.0:
                pct = round(cf_val * 100.0, 2)
                label, badge = self.get_confidence_label(cf_val)
                
                # Cari aturan pendukung
                aturan_pendukung = [j for j in jejak_aturan if j["maka"] == k_code]
                
                hasil_kesimpulan.append({
                    "kode": k_code,
                    "nama": k_obj.get("nama", ""),
                    "cf": round(cf_val, 4),
                    "persentase": pct,
                    "label_keyakinan": label,
                    "badge_keyakinan": badge,
                    "saran": k_obj.get("saran", ""),
                    "komponen_katalog": k_obj.get("komponen_katalog", ""),
                    "dasar": k_obj.get("dasar", ""),
                    "aturan_pendukung": aturan_pendukung
                })
        
        # Urutkan berdasarkan CF tertinggi
        hasil_kesimpulan.sort(key=lambda x: x["cf"], reverse=True)

        # Filter fakta antara yang didapat (F...)
        hasil_fakta_antara = []
        for f_code, f_obj in self.fakta_antara_map.items():
            cf_val = fakta.get(f_code, 0.0)
            if cf_val > 0.0:
                aturan_pendukung = [j for j in jejak_aturan if j["maka"] == f_code]
                hasil_fakta_antara.append({
                    "kode": f_code,
                    "nama": f_obj.get("nama", ""),
                    "cf": round(cf_val, 4),
                    "persentase": round(cf_val * 100.0, 2),
                    "aturan_pendukung": aturan_pendukung
                })
        hasil_fakta_antara.sort(key=lambda x: x["cf"], reverse=True)

        # Gejala yang dipilih pengguna
        gejala_terpilih = []
        for g_code, cf_val in masukan.items():
            gejala_terpilih.append({
                "kode": g_code,
                "nama": self.gejala_map[g_code].get("nama", ""),
                "cf_pengguna": cf_val
            })

        return {
            "kesimpulan": hasil_kesimpulan,
            "diagnosa_utama": hasil_kesimpulan[0] if hasil_kesimpulan else None,
            "fakta_antara": hasil_fakta_antara,
            "jejak_aturan": jejak_aturan,
            "gejala_terpilih": gejala_terpilih,
            "riwayat_iterasi": riwayat_iterasi,
            "total_iterasi": iterasi,
            "sukses": len(hasil_kesimpulan) > 0
        }

    def get_item_name(self, code: str) -> str:
        """Mengambil nama item berdasarkan kode (G.., F.., K..)."""
        if code in self.gejala_map:
            return f"[{code}] {self.gejala_map[code]['nama']}"
        elif code in self.fakta_antara_map:
            return f"[{code}] {self.fakta_antara_map[code]['nama']}"
        elif code in self.kesimpulan_map:
            return f"[{code}] {self.kesimpulan_map[code]['nama']}"
        return code

    def get_scenarios(self) -> Dict[str, Any]:
        """Skenario pengujian bawaan untuk demonstrasi instan."""
        return {
            "Skenario A (Masalah Injektor/Bahan Bakar)": {
                "deskripsi": "Motor brebet saat digas, tarikan berat, bensin boros, dan knalpot keluar asap hitam.",
                "gejala": {"G03": 0.8, "G04": 0.8, "G06": 0.8, "G08": 0.6},
                "ekspektasi": "K01 (Injektor kotor/tersumbat) dan K07 (Filter udara kotor)"
            },
            "Skenario B (Masalah Sensor & Kelistrikan Kontrol)": {
                "deskripsi": "Lampu MIL menyala, langsam tidak stabil, brebet, boros bensin, asap hitam.",
                "gejala": {"G09": 1.0, "G05": 0.8, "G03": 0.6, "G06": 0.6, "G08": 0.6},
                "ekspektasi": "K05 (Sensor / Throttle Body bermasalah)"
            },
            "Skenario C (Masalah Aki & Sistem Pengisian)": {
                "deskripsi": "Motor sulit distarter listrik, lampu redup/klakson lemah, dinamo starter berputar lemah.",
                "gejala": {"G01": 0.8, "G12": 0.8, "G15": 0.6},
                "ekspektasi": "K04 (Aki lemah atau sistem kelistrikan bermasalah)"
            },
            "Skenario D (Masalah Overheat / Sistem Pendingin)": {
                "deskripsi": "Indikator suhu pendingin menyala/mesin panas berlebih dan tarikan gas terasa berat.",
                "gejala": {"G13": 0.8, "G04": 0.8},
                "ekspektasi": "K09 (Sistem pendingin bermasalah)"
            },
            "Skenario E (Masalah Pompa Bensin / Fuel Pump)": {
                "deskripsi": "Terdengar dengung berisik dari tangki bensin dan mesin sulit distarter.",
                "gejala": {"G11": 0.8, "G01": 0.8},
                "ekspektasi": "K02 (Pompa bahan bakar lemah/rusak)"
            }
        }

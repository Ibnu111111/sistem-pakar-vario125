"""Validasi basis pengetahuan + uji coba forward chaining dan Certainty Factor.

Pemakaian: python3 tools/validate_kb.py knowledge/rules.json
"""
import json
import sys


def muat(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def validasi(kb):
    galat = []
    gejala = {g["kode"] for g in kb["gejala"]}
    antara = {f["kode"] for f in kb["fakta_antara"]}
    kesimpulan = {k["kode"] for k in kb["kesimpulan"]}
    valid = gejala | antara | kesimpulan
    for r in kb["aturan"]:
        for p in r["jika"]:
            if p not in valid:
                galat.append(f"{r['id']}: premis {p} tidak dikenal")
        if r["maka"] not in antara | kesimpulan:
            galat.append(f"{r['id']}: kesimpulan {r['maka']} tidak dikenal")
    dipakai = {r["maka"] for r in kb["aturan"]}
    for k in kesimpulan:
        if k not in dipakai:
            galat.append(f"{k}: tidak pernah menjadi kesimpulan aturan mana pun")
    return galat


def inferensi(kb, input_cf):
    """Forward chaining sampai tidak ada aturan baru/perubahan nilai.
    input_cf: {kode_gejala: CF pengguna}. Mengembalikan (fakta_cf, jejak)."""
    fakta = dict(input_cf)
    jejak = []
    aktif = {}
    berubah = True
    while berubah:
        berubah = False
        per_target = {}
        for r in kb["aturan"]:
            if all(p in fakta and fakta[p] > 0 for p in r["jika"]):
                cf_premis = min(fakta[p] for p in r["jika"])
                cf_r = cf_premis * r["cf_pakar"]
                per_target.setdefault(r["maka"], []).append((r["id"], cf_r))
                aktif[r["id"]] = cf_r
        for target, daftar in per_target.items():
            gab = 0.0
            for _, cf in daftar:
                gab = cf if gab == 0.0 else gab + cf * (1 - gab)
            if abs(fakta.get(target, 0.0) - gab) > 1e-12:
                fakta[target] = gab
                berubah = True
    for rid, cf in aktif.items():
        r = next(x for x in kb["aturan"] if x["id"] == rid)
        jejak.append((rid, r["jika"], r["maka"], round(cf, 4)))
    return fakta, jejak


if __name__ == "__main__":
    kb = muat(sys.argv[1])
    galat = validasi(kb)
    print(f"Gejala: {len(kb['gejala'])} | Fakta antara: {len(kb['fakta_antara'])} | "
          f"Kesimpulan: {len(kb['kesimpulan'])} | Aturan: {len(kb['aturan'])}")
    print("Syarat minimum (>=10 gejala, >=10 aturan, >=5 kesimpulan):",
          "OK" if len(kb["gejala"]) >= 10 and len(kb["aturan"]) >= 10 and len(kb["kesimpulan"]) >= 5 else "TIDAK TERPENUHI")
    print("Galat integritas:", galat if galat else "tidak ada")
    skenario = {
        "S-A injektor": {"G03": 0.8, "G04": 0.8, "G06": 0.8, "G08": 0.6},
        "S-B sensor": {"G09": 1.0, "G05": 0.8, "G03": 0.6, "G06": 0.6, "G08": 0.6},
        "S-C aki": {"G01": 0.8, "G12": 0.8, "G15": 0.6},
    }
    for nama, inp in skenario.items():
        fakta, jejak = inferensi(kb, inp)
        hasil = sorted(((k, v) for k, v in fakta.items() if k.startswith("K")), key=lambda x: -x[1])
        print(f"\n{nama}: ", ", ".join(f"{k}={v:.4f}" for k, v in hasil))
        for j in jejak:
            print("  aturan aktif:", j)

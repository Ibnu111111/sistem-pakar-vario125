"""Pengujian otomatis Sistem Pakar Diagnosis Vario 125 eSP.

Jalankan dari folder proyek:
    python -m unittest discover -s tests -v
atau:
    python tests/test_engine.py
"""

import json
import math
import os
import re
import shutil
import subprocess
import sys
import threading
import unittest
import urllib.error
import urllib.request
from http.server import HTTPServer

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

import app  # noqa: E402  (server HTTP, dipakai untuk uji API)
import validate_kb  # noqa: E402
from expert_system import ExpertSystem, InputError  # noqa: E402

KB_PATH = os.path.join(RAIZ, "rules.json")
KB_JS_PATH = os.path.join(RAIZ, "static", "js", "kb_data.js")
APP_JS_PATH = os.path.join(RAIZ, "static", "js", "app.js")
with open(os.path.join(RAIZ, "tests", "test_cases.json"), encoding="utf-8") as _f:
    KASUS = json.load(_f)


def persentase(res, kunci):
    return {k["kode"]: k["persentase"] for k in res[kunci]}


class TestKasusUji(unittest.TestCase):
    """Hasil mesin harus sama dengan perhitungan manual pada setiap kasus uji."""

    @classmethod
    def setUpClass(cls):
        cls.es = ExpertSystem(KB_PATH)

    def test_kesimpulan_dan_fakta_antara(self):
        for kasus in KASUS["kasus"]:
            with self.subTest(kasus["id"], nama=kasus["nama"]):
                res = self.es.diagnose(kasus["masukan"])
                aktual = persentase(res, "kesimpulan")
                self.assertEqual(set(aktual), set(kasus["harapan_kesimpulan"]))
                for kode, harapan in kasus["harapan_kesimpulan"].items():
                    self.assertAlmostEqual(aktual[kode], harapan, delta=0.01)
                fakta = persentase(res, "fakta_antara")
                for kode, harapan in kasus["harapan_fakta_antara"].items():
                    self.assertAlmostEqual(fakta[kode], harapan, delta=0.01)
                self.assertEqual(res["sukses"], bool(kasus["harapan_kesimpulan"]))

    def test_urutan_kesimpulan_menurun(self):
        res = self.es.diagnose({"G03": 1.0, "G04": 1.0, "G06": 1.0, "G08": 1.0})
        nilai = [k["cf"] for k in res["kesimpulan"]]
        self.assertEqual(nilai, sorted(nilai, reverse=True))

    def test_jejak_aturan_memuat_aturan_aktif(self):
        res = self.es.diagnose({"G09": 1.0, "G05": 0.8, "G03": 0.6, "G06": 0.6, "G08": 0.6})
        self.assertEqual({j["id"] for j in res["jejak_aturan"]}, {"R04", "R09", "R10", "R17"})


class TestValidasiMasukan(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.es = ExpertSystem(KB_PATH)

    def test_masukan_tidak_valid_ditolak(self):
        for kasus in KASUS["masukan_tidak_valid"]:
            with self.subTest(kasus["nama"]):
                with self.assertRaises(InputError):
                    self.es.diagnose(kasus["masukan"])

    def test_nilai_tidak_hingga_ditolak(self):
        for nilai in (float("nan"), float("inf")):
            with self.subTest(nilai=nilai), self.assertRaises(InputError):
                self.es.diagnose({"G03": nilai})

    def test_cf_nol_diabaikan(self):
        res = self.es.diagnose({"G03": 0.0, "G04": 0.8})
        self.assertEqual(res["gejala_terpilih"], [{"kode": "G04", "nama": self.es.gejala_map["G04"]["nama"], "cf_pengguna": 0.8}])

    def test_masukan_integer_diterima(self):
        res = self.es.diagnose({"G09": 1, "G14": 1})
        self.assertAlmostEqual(persentase(res, "kesimpulan")["K06"], 60.0, delta=0.01)


class TestBasisPengetahuan(unittest.TestCase):
    def test_basis_pengetahuan_valid(self):
        hasil = ExpertSystem(KB_PATH).validate()
        self.assertTrue(hasil["valid"], hasil["errors"])
        self.assertEqual(hasil["errors"], [])

    def test_jumlah_minimum(self):
        stats = ExpertSystem(KB_PATH).validate()["stats"]
        self.assertGreaterEqual(stats["total_gejala"], 10)
        self.assertGreaterEqual(stats["total_aturan"], 10)
        self.assertGreaterEqual(stats["total_kesimpulan"], 5)

    def test_kb_data_js_sinkron_dengan_rules_json(self):
        """kb_data.js (mode offline) harus identik isinya dengan rules.json."""
        with open(KB_JS_PATH, encoding="utf-8") as f:
            teks = f.read().strip()
        isi = re.sub(r"^window\.EMBEDDED_KB\s*=\s*", "", teks).rstrip(";")
        with open(KB_PATH, encoding="utf-8") as f:
            self.assertEqual(json.loads(isi), json.load(f),
                             "kb_data.js tertinggal; jalankan: python build_kb_data.py")

    def test_implementasi_inferensi_independen_sama(self):
        """validate_kb.inferensi (implementasi terpisah) harus memberi hasil sama dengan mesin utama."""
        es = ExpertSystem(KB_PATH)
        kb = validate_kb.muat(KB_PATH)
        for kasus in KASUS["kasus"]:
            with self.subTest(kasus["id"]):
                fakta, _ = validate_kb.inferensi(kb, dict(kasus["masukan"]))
                independen = {k: round(v * 100, 2) for k, v in fakta.items() if k.startswith("K")}
                self.assertEqual(independen, persentase(es.diagnose(kasus["masukan"]), "kesimpulan"))


class TestApi(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        class Senyap(app.ExpertSystemHTTPHandler):
            def log_message(self, format, *args):
                pass

        cls.httpd = HTTPServer(("127.0.0.1", 0), Senyap)
        cls.base = f"http://127.0.0.1:{cls.httpd.server_address[1]}"
        threading.Thread(target=cls.httpd.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.httpd.server_close()

    def kirim(self, badan, mentah=False):
        data = badan if mentah else json.dumps(badan).encode()
        req = urllib.request.Request(self.base + "/api/diagnose", data=data, method="POST",
                                     headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req) as r:
                return r.status, json.loads(r.read())
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read() or b"{}")

    def test_diagnosis_valid(self):
        status, isi = self.kirim({"symptoms": {"G03": 0.8, "G04": 0.8, "G06": 0.8, "G08": 0.6}})
        self.assertEqual(status, 200)
        self.assertAlmostEqual(persentase(isi, "kesimpulan")["K01"], 38.4, delta=0.01)

    def test_masukan_kosong_tanpa_crash(self):
        status, isi = self.kirim({"symptoms": {}})
        self.assertEqual(status, 200)
        self.assertFalse(isi["sukses"])

    def test_masukan_tidak_valid_menghasilkan_400(self):
        for kasus in KASUS["masukan_tidak_valid"]:
            with self.subTest(kasus["nama"]):
                status, isi = self.kirim({"symptoms": kasus["masukan"]})
                self.assertEqual(status, 400)
                self.assertIn("error", isi)

    def test_json_rusak_dan_body_kosong(self):
        self.assertEqual(self.kirim(b"{bukan json", mentah=True)[0], 400)
        self.assertEqual(self.kirim(b"", mentah=True)[0], 400)

    def test_path_di_luar_static_ditolak(self):
        for path, kode in (("/../rules.json", 403), ("/tidak-ada", 404)):
            with self.subTest(path):
                try:
                    urllib.request.urlopen(self.base + path)
                    self.fail("seharusnya ditolak")
                except urllib.error.HTTPError as e:
                    self.assertEqual(e.code, kode)


@unittest.skipUnless(shutil.which("node"), "Node.js tidak tersedia; uji mesin JavaScript dilewati")
class TestMesinJavaScript(unittest.TestCase):
    """Mesin inferensi JS (mode offline) harus sama dengan mesin Python."""

    SKRIP = r"""
const fs = require('fs');
global.window = {};
eval(fs.readFileSync(process.argv[1], 'utf8'));
const src = fs.readFileSync(process.argv[2], 'utf8');
const a = src.indexOf('function runLocalInference');
const b = src.indexOf('function renderDiagnosisResults');
eval(src.slice(a, b) + ';global.runLocalInference = runLocalInference;');
const masukan = JSON.parse(fs.readFileSync(0, 'utf8'));
const keluaran = {};
for (const [id, gejala] of Object.entries(masukan)) {
  const r = runLocalInference(window.EMBEDDED_KB, gejala);
  keluaran[id] = Object.fromEntries((r.kesimpulan || []).map((k) => [k.kode, Math.round(k.cf * 10000) / 100]));
}
console.log(JSON.stringify(keluaran));
"""

    def test_sama_dengan_python(self):
        es = ExpertSystem(KB_PATH)
        masukan = {k["id"]: k["masukan"] for k in KASUS["kasus"]}
        proses = subprocess.run(["node", "-e", self.SKRIP, KB_JS_PATH, APP_JS_PATH],
                                input=json.dumps(masukan), capture_output=True, text=True, cwd=RAIZ)
        self.assertEqual(proses.returncode, 0, proses.stderr)
        hasil_js = json.loads(proses.stdout)
        for kasus in KASUS["kasus"]:
            with self.subTest(kasus["id"]):
                aktual = persentase(es.diagnose(kasus["masukan"]), "kesimpulan")
                self.assertEqual(set(hasil_js[kasus["id"]]), set(aktual))
                for kode, nilai in aktual.items():
                    self.assertAlmostEqual(hasil_js[kasus["id"]][kode], nilai, delta=0.01)


if __name__ == "__main__":
    unittest.main(verbosity=2)

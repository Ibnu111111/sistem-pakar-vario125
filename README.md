# Sistem Pakar Diagnosis Kerusakan Honda Vario 125 eSP (PGM-FI)

| | |
|:--|:--|
| **Nama** | Ibnu Ramadhan |
| **NIM** | 241011400490 |
| **Program Studi** | Teknik Informatika, Universitas Pamulang |
| **Domain** | Diagnosis kerusakan sepeda motor injeksi Honda Vario 125 eSP (K60, tipe CBS dan ISS, generasi 2015) |
| **Metode** | Forward Chaining + Certainty Factor (CF) |

> **Disclaimer.** Aplikasi bersifat **edukatif** dan memberi dugaan awal berbasis aturan. Hasilnya bukan pengganti pemeriksaan teknisi atau manual servis resmi.

## 1. Deskripsi

Pengguna memilih gejala yang dialami motor beserta tingkat keyakinannya (Pasti 1.0, Hampir pasti 0.8, Cukup yakin 0.6, Mungkin 0.4). Sistem menarik kesimpulan kerusakan dengan forward chaining, menghitung keyakinan dengan Certainty Factor, lalu menampilkan diagnosa utama, alternatif, saran penanganan, nomor suku cadang rujukan katalog Honda, dan **jejak penalaran** (fakta perantara, aturan aktif, rincian perhitungan CF).

Ringkasan: 18 gejala, 3 fakta perantara, 9 kerusakan, 21 aturan. Tersedia dalam empat antarmuka: web (dengan mode offline), desktop (Tkinter), terminal (CLI), dan REST API.

## 2. Teknologi dan Cara Menjalankan

**Prasyarat**
- Python 3 (dikembangkan dengan Python 3.13; pengujian ulang berhasil pada Python 3.12). Tidak ada dependensi pihak ketiga, jadi **tidak perlu `pip install`**.
- Tkinter (sudah termasuk pada instalasi Python untuk Windows) hanya diperlukan untuk aplikasi desktop.
- Node.js bersifat opsional, hanya untuk satu tes yang membandingkan mesin JavaScript dengan mesin Python (dilewati otomatis bila tidak ada).

**Menjalankan** (dari folder proyek)

| Tujuan | Perintah |
|:--|:--|
| Aplikasi web (membuka `http://127.0.0.1:5000`) | `python app.py` atau klik ganda `run_web.bat` |
| Web tanpa server (mode offline) | buka `static/index.html` langsung di browser |
| Aplikasi desktop | `python gui_app.py` atau klik ganda `run_desktop.bat` |
| Terminal interaktif | `python cli.py` |
| Semua pengujian otomatis | `python -m unittest discover -s tests -v` |
| Validasi integritas basis pengetahuan | `python validate_kb.py rules.json` |
| Bangun ulang data offline web setelah `rules.json` diubah | `python build_kb_data.py` |


**Struktur berkas**

```
.
├── README.md
├── rules.json            # BASIS PENGETAHUAN: gejala, fakta perantara, kerusakan, aturan, bobot, sumber
├── expert_system.py      # MESIN INFERENSI: forward chaining, CF, validasi masukan, jejak penjelasan
├── app.py                # ANTARMUKA web: server HTTP + REST API
├── cli.py                # ANTARMUKA terminal
├── gui_app.py            # ANTARMUKA desktop (Tkinter)
├── static/               # ANTARMUKA web (index.html, css/style.css, js/app.js, js/kb_data.js)
├── validate_kb.py        # validasi integritas KB + implementasi inferensi independen (pembanding uji)
├── build_kb_data.py      # membangun static/js/kb_data.js dari rules.json
├── tests/
│   ├── test_cases.json   # kasus uji dan harapan hasil (hitungan manual)
│   └── test_engine.py    # pengujian otomatis (unittest)
├── run_web.bat
└── run_desktop.bat
```

Pemisahan tanggung jawab: pengetahuan hanya ada di `rules.json`; logika inferensi hanya di `expert_system.py` (dipakai CLI, GUI, dan API); antarmuka tidak berisi aturan. `static/js/kb_data.js` dan mesin JavaScript di `app.js` ada agar web tetap berjalan tanpa server; kesamaan datanya dijaga oleh `build_kb_data.py` dan tes sinkronisasi.

## 3. Basis Pengetahuan

Sumber S1–S10 ada di bagian akhir README. Kolom "Dasar" merujuk ke kode sumber tersebut.

### 3.1 Gejala (input, kode G)

| Kode | Gejala | Dasar |
|---|---|---|
| G01 | Mesin sulit atau tidak mau distarter listrik | S1 G1; S2 G09; S7 hal. 93 (motor starter bekerja tapi mesin tidak hidup) |
| G02 | Mesin sering mati mendadak saat hidup | S2 G11 |
| G03 | Mesin brebet atau tersendat-sendat saat digas | S1 G4; S2 G10 |
| G04 | Tarikan gas terasa berat atau kurang responsif | S1 G3; S2 G14 |
| G05 | Putaran langsam mesin tidak stabil | S2 G15 |
| G06 | Konsumsi bahan bakar boros | S1 G5 |
| G07 | Knalpot meletus-letus | S1 G14; S2 G18 |
| G08 | Asap knalpot hitam atau pekat | S1 G15; S2 G12 |
| G09 | Lampu indikator MIL/check engine menyala atau berkedip | S2 G01; S4; S7 hal. 95 (MIL PGM-FI menyala saat berkendara) |
| G10 | Mesin tidak bertenaga atau performa menurun | S2 G17, G19 |
| G11 | Terdengar bunyi berisik/dengung dari area tangki bensin | S2 G06 |
| G12 | Lampu redup atau klakson lemah/tidak berbunyi | S1 G6, G7, G8 |
| G13 | Indikator suhu tinggi cairan pendingin menyala atau mesin panas berlebihan (akselerasi lamban) | S7 hal. 94; S8; (S1 G19) |
| G14 | Mesin tidak mau hidup sama sekali padahal bensin ada | S1 G2, G21; S2 G13 |
| G15 | Dinamo starter berputar lemah atau lambat | S7 hal. 93 (kondisi baterai/starter) - bentuk 'lemah' adalah usulan |
| G16 | Indikator kondisi pengisian baterai menyala saat berkendara | S7 hal. 95 |
| G17 | Motor starter tidak bekerja sama sekali | S7 hal. 93 |
| G19 | Operasi mesin tidak stabil sesekali saat berkendara (bensin cukup) | S7 hal. 104 |

### 3.2 Fakta perantara (dihasilkan aturan, kode F)

| Kode | Fakta perantara |
|---|---|
| F01 | Indikasi gangguan suplai bahan bakar |
| F02 | Indikasi gangguan kelistrikan/pengisian daya |
| F03 | Indikasi gangguan sistem kontrol elektronik (ECM/sensor) |

### 3.3 Kerusakan (kesimpulan, kode K)

| Kode | Kerusakan | Aturan penyokong |
|---|---|---|
| K01 | Injektor kotor/tersumbat atau rusak | R05, R16 |
| K02 | Pompa bahan bakar lemah atau rusak | R06, R21 |
| K03 | Busi aus atau rusak | R07 |
| K04 | Aki lemah atau sistem kelistrikan bermasalah | R08, R18, R19 |
| K05 | Sensor atau throttle body bermasalah (sensor O2, sensor suhu cairan pendingin, sensor pada throttle body) | R09, R10, R17 |
| K06 | ECU/ECM bermasalah | R11, R12 |
| K07 | Filter udara kotor atau saluran udara tersumbat | R13 |
| K08 | Koil pengapian lemah | R14 |
| K09 | Sistem pendingin bermasalah (cairan pendingin kurang, kebocoran selang radiator) | R15 |

### 3.4 Aturan IF-THEN dan bobot CF pakar

| ID | JIKA (semua premis terpenuhi) | MAKA | CF pakar | Status | Dasar |
|---|---|---|---|---|---|
| R01 | G03 AND G04 | F01 | 0.6 | Adaptasi jurnal | S1, S2 |
| R02 | G11 AND G01 | F01 | 0.6 | Usulan (perlu verifikasi) | S2 G06 |
| R03 | G01 AND G12 | F02 | 0.6 | Adaptasi jurnal | S1 R3 (diadaptasi) |
| R04 | G09 AND G05 | F03 | 0.6 | Usulan (perlu verifikasi) | S2 G01, G15; S4 |
| R05 | F01 AND G06 AND G08 | K01 | 0.8 | Adaptasi jurnal | S1 R1 (diadaptasi); S3 kode 39 |
| R06 | F01 AND G11 | K02 | 0.8 | Adaptasi jurnal | S2 K02 |
| R07 | G01 AND G04 AND G07 AND G08 | K03 | 0.6 | Adaptasi jurnal | S1 R2 (diadaptasi) |
| R08 | F02 AND G12 | K04 | 0.8 | Adaptasi jurnal | S1 R3 |
| R09 | G09 AND G05 AND G03 | K05 | 0.8 | Usulan (perlu verifikasi) | S2 K04; S3 kode 13-16, 21, 22, 28; S4 |
| R10 | G09 AND G06 AND G08 | K05 | 0.6 | Usulan (perlu verifikasi) | S3 kode 24 (O2) |
| R11 | G09 AND G14 | K06 | 0.6 | Adaptasi jurnal | S1 R8; S2 K01 |
| R12 | F03 AND G02 | K06 | 0.8 | Usulan (perlu verifikasi) | S2 K01 |
| R13 | G04 AND G06 AND G08 | K07 | 0.6 | Usulan (perlu verifikasi) | S1 (filter udara) |
| R14 | G01 AND G05 AND G03 | K08 | 0.6 | Usulan (perlu verifikasi) | S3 kode 33 |
| R15 | G13 AND G04 | K09 | 0.6 | Dasar manual | S7 hal. 94 (indikator suhu tinggi + akselerasi lamban) |
| R16 | F01 AND G10 | K01 | 0.6 | Usulan (perlu verifikasi) | S2 G17, G19 |
| R17 | F03 AND G03 | K05 | 0.6 | Usulan (perlu verifikasi) | S4 |
| R18 | G15 AND G12 | K04 | 0.8 | Usulan (perlu verifikasi) | USULAN |
| R19 | G17 AND G16 | K04 | 0.8 | Dasar manual | S7 hal. 93, 95 |
| R20 | G19 | F01 | 0.6 | Dasar manual | S7 hal. 104 |
| R21 | F01 AND G19 | K02 | 0.6 | Dasar manual | S7 hal. 104 |

Status aturan: 4 dasar manual (ada dasar langsung pada buku pedoman/katalog), 7 adaptasi jurnal, dan 10 usulan yang belum diverifikasi pada manual reparasi atau pakar. Status ini ditampilkan juga pada hasil diagnosis di web.

Konsistensi aturan diperiksa otomatis (`python validate_kb.py rules.json` dan `ExpertSystem.validate()`): setiap premis dan konsekuensi terdaftar, CF pakar berada pada 0-1, dan setiap kerusakan menjadi target minimal satu aturan.

### 3.5 Skala CF pengguna

Mengacu pada Firmansyah dkk. (2024):

| Istilah keyakinan | Nilai CF |
|---|---|
| Pasti | 1.0 |
| Hampir pasti | 0.8 |
| Cukup yakin / kemungkinan besar | 0.6 |
| Mungkin | 0.4 |
| Tidak tahu / tidak ada | 0.0 (diabaikan) |

## 4. Metode Inferensi dan Contoh Perhitungan

### 4.1 Alur

1. **Fakta awal** = gejala yang dipilih dengan CF > 0 (masukan divalidasi dulu).
2. **Forward chaining**: setiap aturan diperiksa; aturan aktif bila *semua* premisnya ada pada fakta dengan CF > 0.
3. **CF aturan** = `min(CF premis) x CF pakar`.
4. Hasil beberapa aturan yang menuju target sama **digabung**: `CF_gab = CF1 + CF2 x (1 - CF1)`.
5. Fakta/kesimpulan yang CF-nya berubah dimasukkan ke fakta, lalu aturan dievaluasi ulang (iterasi) sampai tidak ada perubahan. Karena itu fakta perantara (F) dapat memicu aturan tahap berikutnya.
6. Kesimpulan K dengan CF > 0 diurutkan menurun; persentase = `CF x 100%`.

```
UNTUK setiap aturan R:
    JIKA semua premis R ada di fakta:
        cf_aturan = min(CF premis R) x cf_pakar(R)
        simpan ke kelompok[target R]
UNTUK setiap target: cf = kombinasi CF1 + CF2 x (1 - CF1) atas semua cf_aturan
ULANGI sampai tidak ada CF yang berubah
```

### 4.2 Contoh 1: Skenario B (G09=1.0, G05=0.8, G03=0.6, G06=0.6, G08=0.6)

Aturan aktif: R04, R09, R10, R17.

```
R04: min(G09=1.0, G05=0.8) x 0.6 = 0.8 x 0.6 = 0.480        -> F03 = 0.480
R09: min(G09=1.0, G05=0.8, G03=0.6) x 0.8 = 0.6 x 0.8 = 0.480 -> K05
R10: min(G09=1.0, G06=0.6, G08=0.6) x 0.6 = 0.6 x 0.6 = 0.360 -> K05
R17: min(F03=0.48, G03=0.6) x 0.6 = 0.48 x 0.6 = 0.288       -> K05
Kombinasi K05: 0.480 + 0.360 x (1 - 0.480) = 0.6672
               0.6672 + 0.288 x (1 - 0.6672) = 0.7630
K05 = 0.7630 -> 76.30%
```

### 4.3 Contoh 2: Skenario C (G01=0.8, G12=0.8, G15=0.6)

```
R03: min(0.8, 0.8) x 0.6 = 0.480                        -> F02 = 0.480
R08: min(F02=0.48, G12=0.8) x 0.8 = 0.48 x 0.8 = 0.384  -> K04
R18: min(G15=0.6, G12=0.8) x 0.8 = 0.6 x 0.8 = 0.480    -> K04
Kombinasi K04: 0.384 + 0.480 x (1 - 0.384) = 0.6797
K04 = 67.97%
```

### 4.4 Contoh 3: penalaran berantai dari satu gejala (G19 = 1.0)

```
Iterasi 1: R20: G19 (1.0) x 0.6 = 0.6                   -> F01 = 0.60
Iterasi 2: R21: min(F01=0.6, G19=1.0) x 0.6 = 0.36      -> K02 = 0.36
Iterasi 3: tidak ada perubahan -> berhenti (konvergen)
```

## 5. Fitur Penjelasan (Explanation Facility)

Setiap hasil diagnosis memuat alasan lengkap, tersedia di web (tab *Hasil Diagnosa*), desktop (tab *Transparansi Inferensi*), CLI, dan JSON API (`POST /api/diagnose`):

- **Gejala yang dinyatakan** beserta CF pengguna (fakta yang terpenuhi).
- **Fakta perantara** (F01-F03) yang berhasil disimpulkan dan aturan pemicunya.
- **Aturan yang terpicu (fired rules)**: ID aturan, premis, CF premis, CF pakar, dan CF hasil.
- **Rincian kombinasi CF** per kesimpulan, langkah demi langkah, dan **riwayat iterasi**.
- **Status asal-usul aturan** pendukung (dasar manual / adaptasi jurnal / usulan).

Contoh keluaran CLI untuk Skenario B (`python cli.py`, menu 2, skenario 2):

```
===========================================================================
  HASIL DIAGNOSIS SISTEM PAKAR
===========================================================================

DIAGNOSA UTAMA:
   Kode Kerusakan    : K05
   Nama Kerusakan    : Sensor atau throttle body bermasalah (sensor O2, sensor suhu cairan pendingin, sensor pada throttle body)
   Tingkat Kepastian : 76.3% (CF: 0.7630)
   Status Keyakinan  : Yakin

REKOMENDASI SOLUSI:
   Baca kode MIL dan uji sensor (tegangan/resistansi) sesuai manual servis; bersihkan throttle body.

SUKU CADANG TERKAIT (KATALOG HONDA K60):
   SENSOR, OXYGEN 36532-K60-B01; SENSOR ASSY., WATER TEMP 37870-KZR-601; THROTTLE BODY ASSY. 16400-K60-B01 (S10 hal. E-3, E-22). Sensor MAP/TPS/IAT tidak terdaftar sendiri.

TRANSPARANSI INFERENSI (EXPLANATION FACILITY):
   - Fakta Perantara : 1 terbentuk
     - [F03] Indikasi gangguan sistem kontrol elektronik (ECM/sensor) (CF: 0.4800)
   - Aturan Terpicu  : 4 aturan aktif
     - Aturan R04: JIKA G09 AND G05 MAKA F03 (CF: 0.4800)
     - Aturan R09: JIKA G09 AND G05 AND G03 MAKA K05 (CF: 0.4800)
     - Aturan R10: JIKA G09 AND G06 AND G08 MAKA K05 (CF: 0.3600)
     - Aturan R17: JIKA F03 AND G03 MAKA K05 (CF: 0.2880)

===========================================================================
```

## 6. Skenario Pengujian

Harapan dihitung **manual** dari aturan (rumus pada bagian 4), lalu dibandingkan dengan keluaran aplikasi. Data uji ada di `tests/test_cases.json`; dijalankan oleh `tests/test_engine.py`.

### 6.1 Uji fungsional (12 kasus)

| ID | Skenario | Masukan | Hasil diharapkan | Hasil aplikasi | Status |
|---|---|---|---|---|---|
| U1 | Skenario A - Injektor/bahan bakar | G03=0.8, G04=0.8, G06=0.8, G08=0.6 | K01 38.40%; K07 36.00% | K01 38.40%; K07 36.00% | Sesuai |
| U2 | Skenario B - Sensor/kelistrikan kontrol | G09=1.0, G05=0.8, G03=0.6, G06=0.6, G08=0.6 | K05 76.30% | K05 76.30% | Sesuai |
| U3 | Skenario C - Aki/sistem pengisian | G01=0.8, G12=0.8, G15=0.6 | K04 67.97% | K04 67.97% | Sesuai |
| U4 | Skenario D - Sistem pendingin | G13=0.8, G04=0.8 | K09 48.00% | K09 48.00% | Sesuai |
| U5 | Skenario E - Pompa bahan bakar | G11=0.8, G01=0.8 | K02 38.40% | K02 38.40% | Sesuai |
| U6 | Sensitivitas CF: Skenario A dengan semua CF = 1.0 | G03=1.0, G04=1.0, G06=1.0, G08=1.0 | K01 48.00%; K07 60.00% | K07 60.00%; K01 48.00% | Sesuai |
| U7 | Rantai bertingkat dari satu gejala (G19) | G19=1.0 | K02 36.00% | K02 36.00% | Sesuai |
| U8 | Cakupan K03 - Busi | G01=0.8, G04=0.8, G07=0.8, G08=0.8 | K03 48.00% | K03 48.00% | Sesuai |
| U9 | Cakupan K06 - ECU/ECM | G09=1.0, G14=1.0 | K06 60.00% | K06 60.00% | Sesuai |
| U10 | Cakupan K08 - Koil pengapian | G01=0.8, G05=0.8, G03=0.8 | K08 48.00% | K08 48.00% | Sesuai |
| U11 | Gejala tidak memenuhi aturan apa pun (hanya G02) | G02=1.0 | Tidak ada kesimpulan | Tidak ada kesimpulan | Sesuai |
| U12 | Tanpa gejala (masukan kosong) | (kosong) | Tidak ada kesimpulan | Tidak ada kesimpulan | Sesuai |

U1-U5 adalah lima skenario bawaan aplikasi. U6 menunjukkan bahwa peringkat bergantung pada tingkat keyakinan yang dimasukkan (pada CF 1.0, K07 mengungguli K01). U11 dan U12 menunjukkan sistem tidak memaksakan jawaban bila tidak ada aturan yang cocok.

### 6.2 Uji validasi masukan dan penanganan kesalahan

| Kasus | Masukan | Diharapkan | Hasil aplikasi | Status |
|---|---|---|---|---|
| kode non-gejala (K01) dikirim sebagai gejala | `{"K01": 1.0}` | Ditolak dengan pesan jelas | InputError: kode gejala tidak dikenal: 'K01' (API: HTTP 400) | Sesuai |
| kode gejala tidak dikenal (G99) | `{"G99": 0.8}` | Ditolak dengan pesan jelas | InputError: kode gejala tidak dikenal: 'G99' (API: HTTP 400) | Sesuai |
| CF di atas 1.0 | `{"G03": 5}` | Ditolak dengan pesan jelas | InputError: nilai CF untuk G03 harus pada rentang 0.0 - 1.0 (diterima: 5) (API: HTTP 400) | Sesuai |
| CF negatif | `{"G03": -0.5}` | Ditolak dengan pesan jelas | InputError: nilai CF untuk G03 harus pada rentang 0.0 - 1.0 (diterima: -0.5) (API: HTTP 400) | Sesuai |
| CF berupa teks | `{"G03": "abc"}` | Ditolak dengan pesan jelas | InputError: nilai CF untuk G03 harus berupa angka, bukan 'abc' (API: HTTP 400) | Sesuai |
| CF berupa boolean | `{"G03": true}` | Ditolak dengan pesan jelas | InputError: nilai CF untuk G03 harus berupa angka, bukan True (API: HTTP 400) | Sesuai |
| masukan berupa daftar, bukan kamus | `["G01", "G02"]` | Ditolak dengan pesan jelas | InputError: masukan gejala harus berupa kamus {kode_gejala: CF} (API: HTTP 400) | Sesuai |

Selain itu diuji: masukan kosong (hasil "tidak ada kesimpulan" tanpa crash), JSON rusak dan body kosong (HTTP 400), akses di luar folder `static` (403), endpoint tak dikenal (404), dan tombol analisis pada web yang nonaktif sampai ada gejala dipilih.

### 6.3 Pengujian otomatis

```
python -m unittest discover -s tests -v
```

Mencakup: 12 kasus uji, validasi masukan, validitas dan jumlah minimum basis pengetahuan, sinkronisasi `kb_data.js` dengan `rules.json`, kesamaan hasil dengan implementasi inferensi independen di `validate_kb.py`, kesamaan hasil dengan mesin JavaScript, serta uji REST API. Hasil terakhir: **17 tes, semuanya lolos**.

## Keterbatasan

- 10 dari 21 aturan masih berstatus usulan dan belum diverifikasi pakar; akurasi terhadap kasus bengkel nyata belum diukur. Pengujian di atas membuktikan perhitungan program sesuai aturan, bukan kebenaran aturan di lapangan.
- Hanya CF positif yang dipakai; gejala yang pasti tidak ada tidak mengurangi keyakinan.
- Karena CF pengguna dikalikan CF pakar, nilai absolut cenderung moderat (misalnya 36-48% pada skenario yang tepat); baca hasil sebagai **peringkat dugaan**.
- Cakupan: sistem injeksi, pengapian, pendinginan, dan kelistrikan mesin Vario 125 eSP; rem, suspensi, dan CVT tidak dicakup.
- Antarmuka desktop (Tkinter) hanya dapat dijalankan pada lingkungan yang menyediakan Tkinter.

## Sumber Pengetahuan dan Literatur

| Kode | Sumber |
|---|---|
| S1 | Selan, R. D., Nababan, D., Kelen, Y. P. K., & Ullu, H. H. (2023). Sistem Pakar Diagnosa Kerusakan Motor Matic Injection Menggunakan Metode Forward Chaining Berbasis Web. SISINFO, 5(1), 16-22. doi:10.37278/sisinfo.v5i1.603 |
| S2 | Firmansyah, T. N., Rahmat, B., & Wahanani, H. E. (2024). Penerapan Metode Dempster Shafer Sistem Pakar untuk Mendiagnosa Kerusakan Mesin Motor Injeksi. JATI, 8(5), 10828-10835. doi:10.36040/jati.v8i5.11156 |
| S3 | Sitorus, A. J. H., Gultom, F., & Syaifuddin (2025). Mendiagnosa Kerusakan Sistem Injeksi Sepeda Motor dengan Menggunakan Sistem Pakar Berbasis Komputer. Jurnal Pendidikan Sains dan Komputer, 5(2). (tabel kode kerusakan sistem Yamaha FI) |
| S4 | Darmawan, R. M., & Warju (2014). Rancang Bangun Trainer Sistem Kelistrikan Honda Supra X 125 PGM-FI Sebagai Media Pembelajaran Praktik Sepeda Motor. JRM, 3(2), 20-29. |
| S5 | Mustopa, G., Irsan, M., & Ritonga, M. S. (2026). Sistem Pakar Pendeteksi Kerusakan Sepeda Motor Matik Injeksi Menggunakan Metode Forward Chaining. JRAMI, 7(1), 192-200. doi:10.30998/jrami.v7i01.819 (hanya latar belakang; isi gejala/aturan tidak tersedia lengkap) |
| S6 | Ginting, F., & Hasugian, P. S. (2020). Expert System Diagnoses Damage to Injection Motorcycles with the Certainty Factor Method. |
| S7 | AHM/Honda Motor Co., Ltd. (2018). Buku Pedoman Pemilik Vario 125 (00X3H-K60-B600), bagian Mengatasi Masalah hal. 93-104 dan Jadwal Perawatan Berkala hal. 58-59. |
| S8 | AHM/Honda Motor Co., Ltd. (2018). Buku Pedoman Pemilik Vario 150 (00X3H-K59-A700), bagian Mengatasi Masalah. (pembanding, bukan acuan utama) |
| S9 | Honda Motor Co., Ltd. (2014). Katalog Suku Cadang Honda Vario 150 eSP (K59), PGM-FI ACB150, edisi pertama 20 Oktober 2014. (pembanding, bukan acuan utama) |
| S10 | Honda Motor Co., Ltd. (2014). Katalog Suku Cadang Honda Vario 125 eSP (K60), PGM-FI ACB125 CBS/ISS, edisi pertama 20 November 2014. |

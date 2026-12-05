window.EMBEDDED_KB = {
  "_meta": {
    "judul": "Basis Pengetahuan Sistem Pakar Diagnosis Kerusakan Honda Vario 125 eSP Injeksi (PGM-FI) - DRAF v3",
    "ruang_lingkup": "Honda Vario 125 eSP PGM-FI (K60), tipe CBS (ACB125CBFF) dan ISS (ACB125CBTF), generasi 2015, berpendingin cair. Sistem injeksi, pengapian, pendinginan, dan kelistrikan mesin. Rem, suspensi, CVT tidak dicakup.",
    "metode": "Forward chaining + Certainty Factor",
    "status": "DRAF v3. Item berlabel S7/S10 sudah dicocokkan dengan dokumen acuan. Kode MIL tidak ada di buku pedoman pemilik dan belum dimasukkan. Hubungan sebab-akibat yang berstatus 'usulan' masih perlu manual reparasi.",
    "status_verifikasi_manual_servis": "belum",
    "skala_cf": {
      "sumber": "Firmansyah dkk. (2024), JATI 8(5), Tabel 1 (konversi istilah pakar ke nilai CF)",
      "pasti_tidak": -1.0,
      "hampir_pasti_tidak": -0.8,
      "kemungkinan_besar_tidak": -0.6,
      "mungkin_tidak": -0.4,
      "tidak_tahu": 0.0,
      "mungkin": 0.4,
      "kemungkinan_besar": 0.6,
      "hampir_pasti": 0.8,
      "pasti": 1.0
    },
    "rumus": {
      "cf_premis": "min(CF semua premis aturan)",
      "cf_aturan": "cf_premis x cf_pakar",
      "kombinasi": "CF_gab = CF1 + CF2 x (1 - CF1), untuk aturan yang menuju kesimpulan yang sama (nilai positif)"
    },
    "model_acuan": "Honda Vario 125 eSP (K60) generasi 2015. Dokumen utama: S7 (buku pedoman) + S10 (katalog suku cadang). S8/S9 (Vario 150) hanya pembanding.",
    "catatan_dokumen": [
      "S7 (buku pedoman Vario 125, 00X3H-K60-B600, (c) 2018) dan S10 (katalog Vario 125 PGM-FI ACB125 CBS/ISS 2015, edisi 20.11.2014) sama-sama model K60 dan sama-sama memuat tipe CBS dan ISS, sehingga cocok sebagai pasangan acuan.",
      "Buku pedoman bercetak 2018 sedangkan katalog edisi pertama 2014: nama/nomor part bisa berubah antar revisi (katalog sendiri menyatakan hal ini).",
      "S8 (buku pedoman Vario 150, memuat SMART Key) dan S9 (katalog Vario 150 2015) bukan generasi yang sama; dipakai hanya sebagai pembanding.",
      "Berkas '...vario-160.pdf.txt' yang dilampirkan sebenarnya buku pedoman Vario 150, bukan Vario 160.",
      "Sensor MAP/TPS/IAT tidak terdaftar sebagai part tersendiri di katalog K60 (yang terdaftar: sensor O2, sensor suhu air, sensor kecepatan roda); kemungkinan menyatu dalam throttle body, perlu manual reparasi."
    ],
    "status_aturan": {
      "dasar_manual": "ada dasar langsung di buku pedoman pemilik/katalog yang dilampirkan",
      "adaptasi_jurnal": "diadaptasi dari jurnal (S1-S6)",
      "usulan_perlu_verifikasi": "masuk akal tetapi belum ada sumber; perlu manual reparasi/pakar"
    }
  },
  "sumber": {
    "S1": "Selan, R. D., Nababan, D., Kelen, Y. P. K., & Ullu, H. H. (2023). Sistem Pakar Diagnosa Kerusakan Motor Matic Injection Menggunakan Metode Forward Chaining Berbasis Web. SISINFO, 5(1), 16-22. doi:10.37278/sisinfo.v5i1.603",
    "S2": "Firmansyah, T. N., Rahmat, B., & Wahanani, H. E. (2024). Penerapan Metode Dempster Shafer Sistem Pakar untuk Mendiagnosa Kerusakan Mesin Motor Injeksi. JATI, 8(5), 10828-10835. doi:10.36040/jati.v8i5.11156",
    "S3": "Sitorus, A. J. H., Gultom, F., & Syaifuddin (2025). Mendiagnosa Kerusakan Sistem Injeksi Sepeda Motor dengan Menggunakan Sistem Pakar Berbasis Komputer. Jurnal Pendidikan Sains dan Komputer, 5(2). (tabel kode kerusakan sistem Yamaha FI)",
    "S4": "Darmawan, R. M., & Warju (2014). Rancang Bangun Trainer Sistem Kelistrikan Honda Supra X 125 PGM-FI Sebagai Media Pembelajaran Praktik Sepeda Motor. JRM, 3(2), 20-29.",
    "S5": "Mustopa, G., Irsan, M., & Ritonga, M. S. (2026). Sistem Pakar Pendeteksi Kerusakan Sepeda Motor Matik Injeksi Menggunakan Metode Forward Chaining. JRAMI, 7(1), 192-200. doi:10.30998/jrami.v7i01.819 (hanya latar belakang; isi gejala/aturan tidak tersedia lengkap)",
    "S6": "Ginting, F., & Hasugian, P. S. (2020). Expert System Diagnoses Damage to Injection Motorcycles with the Certainty Factor Method.",
    "S7": "AHM/Honda Motor Co., Ltd. (2018). Buku Pedoman Pemilik Vario 125 (00X3H-K60-B600), bagian Mengatasi Masalah hal. 93-104 dan Jadwal Perawatan Berkala hal. 58-59.",
    "S8": "AHM/Honda Motor Co., Ltd. (2018). Buku Pedoman Pemilik Vario 150 (00X3H-K59-A700), bagian Mengatasi Masalah. (pembanding, bukan acuan utama)",
    "S9": "Honda Motor Co., Ltd. (2014). Katalog Suku Cadang Honda Vario 150 eSP (K59), PGM-FI ACB150, edisi pertama 20 Oktober 2014. (pembanding, bukan acuan utama)",
    "S10": "Honda Motor Co., Ltd. (2014). Katalog Suku Cadang Honda Vario 125 eSP (K60), PGM-FI ACB125 CBS/ISS, edisi pertama 20 November 2014."
  },
  "gejala": [
    {
      "kode": "G01",
      "nama": "Mesin sulit atau tidak mau distarter listrik",
      "dasar": "S1 G1; S2 G09; S7 hal. 93 (motor starter bekerja tapi mesin tidak hidup)",
      "catatan": ""
    },
    {
      "kode": "G02",
      "nama": "Mesin sering mati mendadak saat hidup",
      "dasar": "S2 G11",
      "catatan": ""
    },
    {
      "kode": "G03",
      "nama": "Mesin brebet atau tersendat-sendat saat digas",
      "dasar": "S1 G4; S2 G10",
      "catatan": ""
    },
    {
      "kode": "G04",
      "nama": "Tarikan gas terasa berat atau kurang responsif",
      "dasar": "S1 G3; S2 G14",
      "catatan": ""
    },
    {
      "kode": "G05",
      "nama": "Putaran langsam mesin tidak stabil",
      "dasar": "S2 G15",
      "catatan": ""
    },
    {
      "kode": "G06",
      "nama": "Konsumsi bahan bakar boros",
      "dasar": "S1 G5",
      "catatan": ""
    },
    {
      "kode": "G07",
      "nama": "Knalpot meletus-letus",
      "dasar": "S1 G14; S2 G18",
      "catatan": ""
    },
    {
      "kode": "G08",
      "nama": "Asap knalpot hitam atau pekat",
      "dasar": "S1 G15; S2 G12",
      "catatan": ""
    },
    {
      "kode": "G09",
      "nama": "Lampu indikator MIL/check engine menyala atau berkedip",
      "dasar": "S2 G01; S4; S7 hal. 95 (MIL PGM-FI menyala saat berkendara)",
      "catatan": ""
    },
    {
      "kode": "G10",
      "nama": "Mesin tidak bertenaga atau performa menurun",
      "dasar": "S2 G17, G19",
      "catatan": ""
    },
    {
      "kode": "G11",
      "nama": "Terdengar bunyi berisik/dengung dari area tangki bensin",
      "dasar": "S2 G06",
      "catatan": ""
    },
    {
      "kode": "G12",
      "nama": "Lampu redup atau klakson lemah/tidak berbunyi",
      "dasar": "S1 G6, G7, G8",
      "catatan": ""
    },
    {
      "kode": "G13",
      "nama": "Indikator suhu tinggi cairan pendingin menyala atau mesin panas berlebihan (akselerasi lamban)",
      "dasar": "S7 hal. 94; S8; (S1 G19)",
      "catatan": ""
    },
    {
      "kode": "G14",
      "nama": "Mesin tidak mau hidup sama sekali padahal bensin ada",
      "dasar": "S1 G2, G21; S2 G13",
      "catatan": ""
    },
    {
      "kode": "G15",
      "nama": "Dinamo starter berputar lemah atau lambat",
      "dasar": "S7 hal. 93 (kondisi baterai/starter) - bentuk 'lemah' adalah usulan",
      "catatan": "Perlu rujukan"
    },
    {
      "kode": "G16",
      "nama": "Indikator kondisi pengisian baterai menyala saat berkendara",
      "dasar": "S7 hal. 95",
      "catatan": ""
    },
    {
      "kode": "G17",
      "nama": "Motor starter tidak bekerja sama sekali",
      "dasar": "S7 hal. 93",
      "catatan": ""
    },
    {
      "kode": "G19",
      "nama": "Operasi mesin tidak stabil sesekali saat berkendara (bensin cukup)",
      "dasar": "S7 hal. 104",
      "catatan": ""
    }
  ],
  "fakta_antara": [
    {
      "kode": "F01",
      "nama": "Indikasi gangguan suplai bahan bakar"
    },
    {
      "kode": "F02",
      "nama": "Indikasi gangguan kelistrikan/pengisian daya"
    },
    {
      "kode": "F03",
      "nama": "Indikasi gangguan sistem kontrol elektronik (ECM/sensor)"
    }
  ],
  "kesimpulan": [
    {
      "kode": "K01",
      "nama": "Injektor kotor/tersumbat atau rusak",
      "dasar": "S1 P1; S2 K03; S3 (kode 39)",
      "saran": "Bersihkan atau uji injektor (resistansi dan pola semprot) sesuai spesifikasi manual servis.",
      "komponen_katalog": "INJECTOR ASSY., FUEL 16450-KZR-B21; THROTTLE BODY ASSY. 16400-K60-B01 (S10 hal. E-22)"
    },
    {
      "kode": "K02",
      "nama": "Pompa bahan bakar lemah atau rusak",
      "dasar": "S2 K02; S7 hal. 104 (saringan pompa bahan bakar tersumbat)",
      "saran": "Periksa saringan dan pompa bahan bakar; uji tekanan sesuai manual reparasi. Gejala berselang-seling dapat berasal dari saringan pompa tersumbat (S7 hal. 104); bila bensin cukup dan masih tidak stabil, periksakan ke AHASS.",
      "komponen_katalog": "PUMP UNIT, FUEL 16700-K60-B11 (S10 hal. F-26)"
    },
    {
      "kode": "K03",
      "nama": "Busi aus atau rusak",
      "dasar": "S1 P2; S6",
      "saran": "Periksa celah dan kondisi elektroda busi; ganti bila aus.",
      "komponen_katalog": "PLUG, SPARK CPR9EA-9 (NGK) 31926-KRM-841 / U27EPR9 (Denso) 31926-KYT-901 (S10 hal. E-3)"
    },
    {
      "kode": "K04",
      "nama": "Aki lemah atau sistem kelistrikan bermasalah",
      "dasar": "S1 P3; S7 hal. 93, 95, 101-103",
      "saran": "Periksa sekring, kekenduran koneksi, korosi terminal, dan kondisi baterai. Isi ulang dengan charger khusus motor; jangan jump start dengan aki mobil (S7 hal. 101-103)."
    },
    {
      "kode": "K05",
      "nama": "Sensor atau throttle body bermasalah (sensor O2, sensor suhu cairan pendingin, sensor pada throttle body)",
      "dasar": "S2 K04; S3 (kode 13-16, 21, 22, 24, 28); S4; S9",
      "saran": "Baca kode MIL dan uji sensor (tegangan/resistansi) sesuai manual servis; bersihkan throttle body.",
      "komponen_katalog": "SENSOR, OXYGEN 36532-K60-B01; SENSOR ASSY., WATER TEMP 37870-KZR-601; THROTTLE BODY ASSY. 16400-K60-B01 (S10 hal. E-3, E-22). Sensor MAP/TPS/IAT tidak terdaftar sendiri."
    },
    {
      "kode": "K06",
      "nama": "ECU/ECM bermasalah",
      "dasar": "S1 P8; S2 K01; S3 (kode 44, 50)",
      "saran": "Setelah komponen lain dipastikan normal, periksa catu daya/massa ECM; pertimbangkan servis ECM.",
      "komponen_katalog": "CONTROL UNIT, ENGINE 30400-K60-B01 (ECM) (S10 hal. F-41)"
    },
    {
      "kode": "K07",
      "nama": "Filter udara kotor atau saluran udara tersumbat",
      "dasar": "S1 (filter udara)",
      "saran": "Periksa dan bersihkan atau ganti filter udara.",
      "komponen_katalog": "ELEMENT SET, AIR CLEANER 17220-K59-A10 (S10 hal. F-28)"
    },
    {
      "kode": "K08",
      "nama": "Koil pengapian lemah",
      "dasar": "S3 (kode 33)",
      "saran": "Uji resistansi koil primer/sekunder sesuai manual servis.",
      "komponen_katalog": "COIL, IGNITION (S10 hal. F-41)"
    },
    {
      "kode": "K09",
      "nama": "Sistem pendingin bermasalah (cairan pendingin kurang, kebocoran selang radiator)",
      "dasar": "S7 hal. 94; S9 (radiator, pompa air, sensor suhu)",
      "saran": "Matikan mesin, tunggu dingin, periksa selang radiator dari kebocoran dan tinggi cairan di tangki cadangan; tambahkan cairan seperlunya. Jangan hidupkan mesin bila ada kebocoran (S7 hal. 94).",
      "komponen_katalog": "RADIATOR ASSY. 19100-K60-B00 (TA) / 19500-K60-B00 (TH); PUMP ASSY., WATER 19200-KWN-901; THERMOSTAT ASSY. 19300-K59-A11; SENSOR ASSY., WATER TEMP 37870-KZR-601 (S10 hal. E-3, E-9, E-14)"
    }
  ],
  "aturan": [
    {
      "id": "R01",
      "jika": [
        "G03",
        "G04"
      ],
      "maka": "F01",
      "cf_pakar": 0.6,
      "dasar": "S1, S2",
      "status": "adaptasi_jurnal"
    },
    {
      "id": "R02",
      "jika": [
        "G11",
        "G01"
      ],
      "maka": "F01",
      "cf_pakar": 0.6,
      "dasar": "S2 G06",
      "status": "usulan_perlu_verifikasi"
    },
    {
      "id": "R03",
      "jika": [
        "G01",
        "G12"
      ],
      "maka": "F02",
      "cf_pakar": 0.6,
      "dasar": "S1 R3 (diadaptasi)",
      "status": "adaptasi_jurnal"
    },
    {
      "id": "R04",
      "jika": [
        "G09",
        "G05"
      ],
      "maka": "F03",
      "cf_pakar": 0.6,
      "dasar": "S2 G01, G15; S4",
      "status": "usulan_perlu_verifikasi"
    },
    {
      "id": "R05",
      "jika": [
        "F01",
        "G06",
        "G08"
      ],
      "maka": "K01",
      "cf_pakar": 0.8,
      "dasar": "S1 R1 (diadaptasi); S3 kode 39",
      "status": "adaptasi_jurnal"
    },
    {
      "id": "R06",
      "jika": [
        "F01",
        "G11"
      ],
      "maka": "K02",
      "cf_pakar": 0.8,
      "dasar": "S2 K02",
      "status": "adaptasi_jurnal"
    },
    {
      "id": "R07",
      "jika": [
        "G01",
        "G04",
        "G07",
        "G08"
      ],
      "maka": "K03",
      "cf_pakar": 0.6,
      "dasar": "S1 R2 (diadaptasi)",
      "status": "adaptasi_jurnal"
    },
    {
      "id": "R08",
      "jika": [
        "F02",
        "G12"
      ],
      "maka": "K04",
      "cf_pakar": 0.8,
      "dasar": "S1 R3",
      "status": "adaptasi_jurnal"
    },
    {
      "id": "R09",
      "jika": [
        "G09",
        "G05",
        "G03"
      ],
      "maka": "K05",
      "cf_pakar": 0.8,
      "dasar": "S2 K04; S3 kode 13-16, 21, 22, 28; S4",
      "status": "usulan_perlu_verifikasi"
    },
    {
      "id": "R10",
      "jika": [
        "G09",
        "G06",
        "G08"
      ],
      "maka": "K05",
      "cf_pakar": 0.6,
      "dasar": "S3 kode 24 (O2)",
      "status": "usulan_perlu_verifikasi"
    },
    {
      "id": "R11",
      "jika": [
        "G09",
        "G14"
      ],
      "maka": "K06",
      "cf_pakar": 0.6,
      "dasar": "S1 R8; S2 K01",
      "status": "adaptasi_jurnal"
    },
    {
      "id": "R12",
      "jika": [
        "F03",
        "G02"
      ],
      "maka": "K06",
      "cf_pakar": 0.8,
      "dasar": "S2 K01",
      "status": "usulan_perlu_verifikasi"
    },
    {
      "id": "R13",
      "jika": [
        "G04",
        "G06",
        "G08"
      ],
      "maka": "K07",
      "cf_pakar": 0.6,
      "dasar": "S1 (filter udara)",
      "status": "usulan_perlu_verifikasi"
    },
    {
      "id": "R14",
      "jika": [
        "G01",
        "G05",
        "G03"
      ],
      "maka": "K08",
      "cf_pakar": 0.6,
      "dasar": "S3 kode 33",
      "status": "usulan_perlu_verifikasi"
    },
    {
      "id": "R15",
      "jika": [
        "G13",
        "G04"
      ],
      "maka": "K09",
      "cf_pakar": 0.6,
      "dasar": "S7 hal. 94 (indikator suhu tinggi + akselerasi lamban)",
      "status": "dasar_manual"
    },
    {
      "id": "R16",
      "jika": [
        "F01",
        "G10"
      ],
      "maka": "K01",
      "cf_pakar": 0.6,
      "dasar": "S2 G17, G19",
      "status": "usulan_perlu_verifikasi"
    },
    {
      "id": "R17",
      "jika": [
        "F03",
        "G03"
      ],
      "maka": "K05",
      "cf_pakar": 0.6,
      "dasar": "S4",
      "status": "usulan_perlu_verifikasi"
    },
    {
      "id": "R18",
      "jika": [
        "G15",
        "G12"
      ],
      "maka": "K04",
      "cf_pakar": 0.8,
      "dasar": "USULAN",
      "status": "usulan_perlu_verifikasi"
    },
    {
      "id": "R19",
      "jika": [
        "G17",
        "G16"
      ],
      "maka": "K04",
      "cf_pakar": 0.8,
      "dasar": "S7 hal. 93, 95",
      "status": "dasar_manual"
    },
    {
      "id": "R20",
      "jika": [
        "G19"
      ],
      "maka": "F01",
      "cf_pakar": 0.6,
      "dasar": "S7 hal. 104",
      "status": "dasar_manual"
    },
    {
      "id": "R21",
      "jika": [
        "F01",
        "G19"
      ],
      "maka": "K02",
      "cf_pakar": 0.6,
      "dasar": "S7 hal. 104",
      "status": "dasar_manual"
    }
  ]
};

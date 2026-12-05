#!/usr/bin/env python3
"""Aplikasi Desktop GUI Sistem Pakar Diagnosis Honda Vario 125 eSP (PGM-FI)
Menggunakan Python Tkinter (Tk/Ttk) bawaan Windows.
"""

import os
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime
from expert_system import ExpertSystem, InputError

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
KB_PATH = os.path.join(BASE_DIR, "rules.json")


class ExpertSystemGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Sistem Pakar Diagnosis Kerusakan Honda Vario 125 eSP (PGM-FI)")
        self.root.geometry("1050x720")
        self.root.minsize(850, 600)

        # Load Sistem Pakar
        try:
            self.es = ExpertSystem(KB_PATH)
        except Exception as e:
            messagebox.showerror("Galat Basis Pengetahuan", f"Gagal memuat rules.json: {e}")
            self.root.destroy()
            return

        self.symptom_vars = {}     # {kode: BooleanVar}
        self.symptom_cfs = {}      # {kode: DoubleVar}
        self.last_result = None

        self._apply_theme()
        self._build_ui()

    def _apply_theme(self):
        self.style = ttk.Style()
        try:
            self.style.theme_use("clam")
        except Exception:
            pass

        # Warna tema
        self.bg_color = "#f8fafc"
        self.primary_color = "#dc2626"
        self.secondary_color = "#1e293b"
        self.root.configure(bg=self.bg_color)

        self.style.configure(".", background=self.bg_color, font=("Segoe UI", 9))
        self.style.configure("TNotebook", background=self.bg_color)
        self.style.configure("TNotebook.Tab", padding=[16, 8], font=("Segoe UI", 10, "bold"))
        self.style.map("TNotebook.Tab",
                       background=[("selected", "white"), ("!selected", "#e2e8f0")],
                       foreground=[("selected", self.primary_color), ("!selected", self.secondary_color)])
        
        self.style.configure("Primary.TButton", font=("Segoe UI", 10, "bold"), background=self.primary_color, foreground="white")
        self.style.map("Primary.TButton", background=[("active", "#b91c1c")])

    def _build_ui(self):
        # Header banner
        header = tk.Frame(self.root, bg=self.secondary_color, padx=20, pady=14)
        header.pack(fill=tk.X)

        title = tk.Label(header, text="SISTEM PAKAR DIAGNOSIS HONDA VARIO 125 eSP (PGM-FI)",
                         font=("Segoe UI", 13, "bold"), fg="white", bg=self.secondary_color)
        title.pack(anchor="w")

        subtitle = tk.Label(header, text="Metode: Forward Chaining + Certainty Factor (CF) | Model Acuan K60 (CBS/ISS 2015)",
                            font=("Segoe UI", 9), fg="#cbd5e1", bg=self.secondary_color)
        subtitle.pack(anchor="w")

        # Notebook tabs
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=12, pady=10)

        # Tab 1: Konsultasi
        self.tab_konsultasi = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(self.tab_konsultasi, text=" Konsultasi Diagnosis ")
        self._build_tab_konsultasi()

        # Tab 2: Hasil
        self.tab_hasil = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(self.tab_hasil, text=" Hasil Diagnosa ")
        self._build_tab_hasil()

        # Tab 3: Penjelasan Inferensi
        self.tab_penjelasan = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(self.tab_penjelasan, text=" Transparansi Inferensi ")
        self._build_tab_penjelasan()

        # Tab 4: Basis Pengetahuan
        self.tab_kb = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(self.tab_kb, text=" Basis Pengetahuan ")
        self._build_tab_kb()

    def _build_tab_konsultasi(self):
        # Frame atas: Skenario cepat
        top_frame = ttk.LabelFrame(self.tab_konsultasi, text="Uji Cepat Skenario (1-Klik)", padding=8)
        top_frame.pack(fill=tk.X, pady=(0, 10))

        scenarios = self.es.get_scenarios()
        btn_frame = ttk.Frame(top_frame)
        btn_frame.pack(fill=tk.X)

        for name, data in scenarios.items():
            btn = ttk.Button(btn_frame, text=name.split(" ")[0] + " " + name.split(" ")[1],
                             command=lambda s=data["gejala"]: self._load_scenario(s))
            btn.pack(side=tk.LEFT, padx=4)

        btn_reset = ttk.Button(btn_frame, text="Reset Pilihan", command=self._reset_selection)
        btn_reset.pack(side=tk.RIGHT, padx=4)

        # Frame tengah: Tabel Gejala yang dapat di-scroll
        mid_frame = ttk.LabelFrame(self.tab_konsultasi, text="Pilih Gejala yang Dirasakan Motor dan Tingkat Keyakinan", padding=8)
        mid_frame.pack(fill=tk.BOTH, expand=True)

        canvas = tk.Canvas(mid_frame, bg="white", highlightthickness=0)
        scrollbar = ttk.Scrollbar(mid_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(xscrollcommand=scrollbar.set)

        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Header kolom
        h_frame = tk.Frame(scrollable_frame, bg="#e2e8f0", padx=6, pady=4)
        h_frame.pack(fill=tk.X, pady=2)
        tk.Label(h_frame, text="Pilih", width=6, font=("Segoe UI", 9, "bold"), bg="#e2e8f0").pack(side=tk.LEFT)
        tk.Label(h_frame, text="Kode", width=8, font=("Segoe UI", 9, "bold"), bg="#e2e8f0").pack(side=tk.LEFT)
        tk.Label(h_frame, text="Nama Gejala Kerusakan", font=("Segoe UI", 9, "bold"), bg="#e2e8f0").pack(side=tk.LEFT, fill=tk.X, expand=True)
        tk.Label(h_frame, text="Tingkat Keyakinan (Nilai CF)", width=28, font=("Segoe UI", 9, "bold"), bg="#e2e8f0").pack(side=tk.RIGHT)

        cf_labels = ["Pasti (1.0)", "Hampir Pasti (0.8)", "Cukup Yakin (0.6)", "Mungkin (0.4)"]
        cf_vals = [1.0, 0.8, 0.6, 0.4]

        for g in self.es.kb.get("gejala", []):
            code = g["kode"]
            row = tk.Frame(scrollable_frame, bg="white", padx=6, pady=4)
            row.pack(fill=tk.X, pady=1)

            chk_var = tk.BooleanVar(value=False)
            cf_var = tk.DoubleVar(value=0.8)
            self.symptom_vars[code] = chk_var
            self.symptom_cfs[code] = cf_var

            chk = tk.Checkbutton(row, variable=chk_var, bg="white", activebackground="white")
            chk.pack(side=tk.LEFT)

            tk.Label(row, text=code, width=8, font=("Segoe UI", 9, "bold"), fg=self.secondary_color, bg="white").pack(side=tk.LEFT)
            tk.Label(row, text=g["nama"], font=("Segoe UI", 9), anchor="w", bg="white").pack(side=tk.LEFT, fill=tk.X, expand=True)

            cb = ttk.Combobox(row, values=cf_labels, width=22, state="readonly")
            cb.current(1)  # 0.8 default
            cb.pack(side=tk.RIGHT)

            def make_handler(c_code, c_cb):
                def on_change(event):
                    idx = c_cb.current()
                    if idx >= 0:
                        self.symptom_cfs[c_code].set(cf_vals[idx])
                        self.symptom_vars[c_code].set(True)
                return on_change

            cb.bind("<<ComboboxSelected>>", make_handler(code, cb))

        # Bottom Frame tombol proses
        bot_frame = tk.Frame(self.tab_konsultasi, bg=self.bg_color, pady=10)
        bot_frame.pack(fill=tk.X)

        btn_run = ttk.Button(bot_frame, text="Mulai Analisis Kerusakan &raquo;",
                              style="Primary.TButton", command=self._run_diagnosis)
        btn_run.pack(side=tk.RIGHT, padx=6)

    def _load_scenario(self, symptoms):
        self._reset_selection()
        for k, v in symptoms.items():
            if k in self.symptom_vars:
                self.symptom_vars[k].set(True)
                self.symptom_cfs[k].set(float(v))
        self._run_diagnosis()

    def _reset_selection(self):
        for var in self.symptom_vars.values():
            var.set(False)

    def _run_diagnosis(self):
        input_cf = {}
        for code, var in self.symptom_vars.items():
            if var.get():
                input_cf[code] = self.symptom_cfs[code].get()

        if not input_cf:
            messagebox.showwarning("Peringatan", "Silakan pilih minimal 1 gejala terlebih dahulu.")
            return

        try:
            res = self.es.diagnose(input_cf)
        except InputError as e:
            messagebox.showerror("Masukan Tidak Valid", str(e))
            return
        self.last_result = res
        self._display_results(res)
        self._display_explanation(res)
        self.notebook.select(self.tab_hasil)

    def _build_tab_hasil(self):
        self.hasil_text = tk.Text(self.tab_hasil, wrap=tk.WORD, font=("Segoe UI", 10), padx=14, pady=14)
        scrollbar = ttk.Scrollbar(self.tab_hasil, orient="vertical", command=self.hasil_text.yview)
        self.hasil_text.configure(yscrollcommand=scrollbar.set)

        self.hasil_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Action buttons on bottom of hasil
        bot_frame = tk.Frame(self.tab_hasil, bg=self.bg_color, pady=8)
        bot_frame.pack(fill=tk.X, side=tk.BOTTOM)

        btn_save = ttk.Button(bot_frame, text="Simpan Laporan Diagnosis (.txt)", command=self._save_report)
        btn_save.pack(side=tk.RIGHT, padx=4)

        btn_back = ttk.Button(bot_frame, text="&laquo; Konsultasi Ulang", command=lambda: self.notebook.select(self.tab_konsultasi))
        btn_back.pack(side=tk.LEFT, padx=4)

    def _display_results(self, res):
        self.hasil_text.delete("1.0", tk.END)

        if not res["sukses"] or not res["diagnosa_utama"]:
            self.hasil_text.insert(tk.END, "TIDAK DITEMUKAN KESIMPULAN KERUSAKAN YANG COCOK\n\n"
                                          "Gejala yang dipilih belum memicu satupun aturan inferensi dalam basis pengetahuan.\n"
                                          "Silakan periksa kembali gejala-gejala yang dialami.")
            return

        utama = res["diagnosa_utama"]
        now = datetime.now().strftime("%d-%m-%Y %H:%M:%S")

        out = []
        out.append("=" * 80)
        out.append("       LEMBAR HASIL DIAGNOSIS SISTEM PAKAR HONDA VARIO 125 eSP (PGM-FI)")
        out.append(f"       Waktu Diagnosis : {now}")
        out.append("=" * 80)
        out.append("")
        out.append(f"HASIL DIAGNOSA UTAMA:")
        out.append(f"   Kode Kerusakan    : {utama['kode']}")
        out.append(f"   Nama Kerusakan    : {utama['nama']}")
        out.append(f"   Tingkat Kepastian : {utama['persentase']}% (CF: {utama['cf']:.4f})")
        out.append(f"   Status Keyakinan  : {utama['label_keyakinan']}")
        out.append("")
        out.append("REKOMENDASI SOLUSI & TINDAKAN:")
        out.append(f"   {utama['saran']}")
        out.append("")
        out.append("SUKU CADANG TERKAIT (KATALOG HONDA K60):")
        out.append(f"   {utama['komponen_katalog'] or '-'}")
        out.append("")
        out.append("-" * 80)

        # Alternatif
        alternatif = res["kesimpulan"][1:]
        if alternatif:
            out.append("KEMUNGKINAN KERUSAKAN LAINNYA:")
            for alt in alternatif:
                out.append(f"   - [{alt['kode']}] {alt['nama']} -> {alt['persentase']}% ({alt['label_keyakinan']})")
                out.append(f"     Saran: {alt['saran']}")
            out.append("")
            out.append("-" * 80)

        # Gejala terpilih
        out.append(f"GEJALA YANG DIALAMI PENGGUNA ({len(res['gejala_terpilih'])} Gejala):")
        for g in res["gejala_terpilih"]:
            out.append(f"   - [{g['kode']}] {g['nama']} (CF: {g['cf_pengguna']:.2f})")
        out.append("")
        out.append("=" * 80)
        out.append("Catatan: Hasil analisis ini berbasis metode Certainty Factor & Forward Chaining.")
        out.append("=" * 80)

        self.hasil_text.insert(tk.END, "\n".join(out))

    def _build_tab_penjelasan(self):
        self.penjelasan_text = tk.Text(self.tab_penjelasan, wrap=tk.WORD, font=("Consolas", 10), padx=14, pady=14)
        scrollbar = ttk.Scrollbar(self.tab_penjelasan, orient="vertical", command=self.penjelasan_text.yview)
        self.penjelasan_text.configure(yscrollcommand=scrollbar.set)

        self.penjelasan_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def _display_explanation(self, res):
        self.penjelasan_text.delete("1.0", tk.END)
        out = []
        out.append("=" * 80)
        out.append(" TRANSPARANSI PENALARAN SISTEM PAKAR (EXPLANATION FACILITY)")
        out.append("=" * 80)
        out.append("")
        out.append(f"1. FAKTA PERANTARA (INTERMEDIATE FACTS) TERBENTUK ({len(res['fakta_antara'])}):")
        if res["fakta_antara"]:
            for f in res["fakta_antara"]:
                out.append(f"   - [{f['kode']}] {f['nama']} -> CF: {f['cf']:.4f} ({f['persentase']}%)")
        else:
            out.append("   (Tidak ada fakta antara yang terbentuk)")
        out.append("")

        out.append(f"2. ATURAN YANG TERPICU ({len(res['jejak_aturan'])} Aturan):")
        for j in res["jejak_aturan"]:
            out.append(f"   - Aturan {j['id']}:")
            out.append(f"     JIKA  : {' AND '.join(j['jika'])} (CF Premis min: {j['cf_premis']:.4f})")
            out.append(f"     MAKA  : {j['maka']} (CF Pakar: {j['cf_pakar']:.2f})")
            out.append(f"     HASIL : CF Aturan = {j['cf_premis']:.4f} x {j['cf_pakar']:.2f} = {j['cf_hasil']:.4f}")
        out.append("")

        out.append("3. RINCIAN PERHITUNGAN MATEMATIS KOMBINASI CF PER TARGET:")
        out.append("   Rumus: CF_gabungan = CF1 + CF2 x (1 - CF1)")
        for iter_info in res.get("riwayat_iterasi", []):
            out.append(f"   --- Iterasi ke-{iter_info['iterasi']} ---")
            for target, steps in iter_info.get("kombinasi", {}).items():
                out.append(f"   Target {target}:")
                for s in steps:
                    out.append(f"     Tahap {s['tahap']} (Aturan {s['aturan']}): {s['rumus']}")
        out.append("")
        out.append("=" * 80)

        self.penjelasan_text.insert(tk.END, "\n".join(out))

    def _build_tab_kb(self):
        nb_kb = ttk.Notebook(self.tab_kb)
        nb_kb.pack(fill=tk.BOTH, expand=True)

        # Subtab 1: Gejala
        t_gejala = ttk.Frame(nb_kb, padding=6)
        nb_kb.add(t_gejala, text="Gejala (18)")
        tree_g = ttk.Treeview(t_gejala, columns=("Kode", "Nama", "Dasar"), show="headings")
        tree_g.heading("Kode", text="Kode")
        tree_g.heading("Nama", text="Nama Gejala")
        tree_g.heading("Dasar", text="Dasar Rujukan")
        tree_g.column("Kode", width=80, anchor="center")
        tree_g.column("Nama", width=500)
        tree_g.column("Dasar", width=300)
        tree_g.pack(fill=tk.BOTH, expand=True)
        for g in self.es.kb.get("gejala", []):
            tree_g.insert("", tk.END, values=(g["kode"], g["nama"], g.get("dasar", "")))

        # Subtab 2: Kesimpulan
        t_kesimpulan = ttk.Frame(nb_kb, padding=6)
        nb_kb.add(t_kesimpulan, text="Kerusakan (9)")
        tree_k = ttk.Treeview(t_kesimpulan, columns=("Kode", "Nama", "Saran", "Katalog"), show="headings")
        tree_k.heading("Kode", text="Kode")
        tree_k.heading("Nama", text="Nama Kerusakan")
        tree_k.heading("Saran", text="Solusi Servis")
        tree_k.heading("Katalog", text="Suku Cadang")
        tree_k.column("Kode", width=80, anchor="center")
        tree_k.column("Nama", width=250)
        tree_k.column("Saran", width=350)
        tree_k.column("Katalog", width=250)
        tree_k.pack(fill=tk.BOTH, expand=True)
        for k in self.es.kb.get("kesimpulan", []):
            tree_k.insert("", tk.END, values=(k["kode"], k["nama"], k.get("saran", ""), k.get("komponen_katalog", "")))

        # Subtab 3: Aturan
        t_aturan = ttk.Frame(nb_kb, padding=6)
        nb_kb.add(t_aturan, text="Aturan (21)")
        tree_r = ttk.Treeview(t_aturan, columns=("ID", "Jika", "Maka", "CF Pakar", "Status"), show="headings")
        tree_r.heading("ID", text="ID")
        tree_r.heading("Jika", text="JIKA (Premis)")
        tree_r.heading("Maka", text="MAKA (Konsekuensi)")
        tree_r.heading("CF Pakar", text="CF Pakar")
        tree_r.heading("Status", text="Status / Rujukan")
        tree_r.column("ID", width=70, anchor="center")
        tree_r.column("Jika", width=280)
        tree_r.column("Maka", width=90, anchor="center")
        tree_r.column("CF Pakar", width=90, anchor="center")
        tree_r.column("Status", width=250)
        tree_r.pack(fill=tk.BOTH, expand=True)
        for r in self.es.kb.get("aturan", []):
            tree_r.insert("", tk.END, values=(r["id"], " AND ".join(r["jika"]), r["maka"], r.get("cf_pakar", 0.0), r.get("dasar", "")))

    def _save_report(self):
        if not self.last_result:
            messagebox.showinfo("Informasi", "Belum ada hasil diagnosis untuk disimpan.")
            return

        file_path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text File", "*.txt"), ("All Files", "*.*")],
            initialfile=f"Laporan_Diagnosis_Vario_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        )
        if file_path:
            try:
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(self.hasil_text.get("1.0", tk.END))
                    f.write("\n\n" + self.penjelasan_text.get("1.0", tk.END))
                messagebox.showinfo("Berhasil", f"Laporan berhasil disimpan ke:\n{file_path}")
            except Exception as e:
                messagebox.showerror("Galat", f"Gagal menyimpan berkas: {e}")


def main():
    root = tk.Tk()
    app = ExpertSystemGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()

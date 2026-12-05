#!/usr/bin/env python3
"""Aplikasi Web Sistem Pakar Diagnosis Kerusakan Honda Vario 125 eSP (PGM-FI)
Menggunakan Python Standard Library (Tanpa dependensi luar / zero dependencies).
"""

import json
import os
import sys
import mimetypes
import webbrowser
import socket
from typing import Any
from http.server import HTTPServer, BaseHTTPRequestHandler
from expert_system import ExpertSystem, InputError

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(BASE_DIR, "static")
KB_PATH = os.path.join(BASE_DIR, "rules.json")

es = ExpertSystem(KB_PATH)


class ExpertSystemHTTPHandler(BaseHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(204)
        self.end_headers()

    def do_GET(self):
        url_path = self.path.split("?")[0]

        # API Endpoints
        if url_path == "/api/kb":
            self.send_json_response({
                "meta": es.kb.get("_meta", {}),
                "sumber": es.kb.get("sumber", {}),
                "gejala": es.kb.get("gejala", []),
                "fakta_antara": es.kb.get("fakta_antara", []),
                "kesimpulan": es.kb.get("kesimpulan", []),
                "aturan": es.kb.get("aturan", []),
                "validasi": es.validate()
            })
            return

        if url_path == "/api/scenarios":
            self.send_json_response(es.get_scenarios())
            return

        if url_path == "/api/validate":
            self.send_json_response(es.validate())
            return

        # Static File Serving
        if url_path == "/" or url_path == "":
            file_path = os.path.join(STATIC_DIR, "index.html")
        else:
            rel_path = url_path.lstrip("/")
            file_path = os.path.join(STATIC_DIR, rel_path)

        # Normalize and prevent directory traversal
        file_path = os.path.normpath(file_path)
        if not file_path.startswith(STATIC_DIR):
            self.send_error(403, "Akses dilarang")
            return

        if os.path.exists(file_path) and os.path.isfile(file_path):
            mime_type, _ = mimetypes.guess_type(file_path)
            if mime_type is None:
                mime_type = "application/octet-stream"

            try:
                with open(file_path, "rb") as f:
                    content = f.read()
                self.send_response(200)
                self.send_header("Content-Type", f"{mime_type}; charset=utf-8")
                self.send_header("Content-Length", str(len(content)))
                self.end_headers()
                self.wfile.write(content)
            except Exception as e:
                self.send_error(500, f"Gagal membaca berkas: {e}")
        else:
            self.send_error(404, "Berkas tidak ditemukan")

    def do_POST(self):
        url_path = self.path.split("?")[0]

        if url_path == "/api/diagnose":
            content_length = int(self.headers.get("Content-Length", 0))
            if content_length <= 0:
                self.send_json_response({"error": "Body kosong"}, status=400)
                return

            try:
                body_raw = self.rfile.read(content_length).decode("utf-8")
                data = json.loads(body_raw)
            except Exception as e:
                self.send_json_response({"error": f"Format JSON tidak valid: {e}"}, status=400)
                return

            symptoms = data.get("symptoms", {})
            if not isinstance(symptoms, dict):
                self.send_json_response({"error": "'symptoms' harus berupa dictionary"}, status=400)
                return

            try:
                result = es.diagnose(symptoms)
                self.send_json_response(result)
            except InputError as e:
                self.send_json_response({"error": f"Masukan tidak valid: {e}"}, status=400)
            except Exception as e:
                self.send_json_response({"error": f"Gagal memproses diagnosis: {e}"}, status=500)
            return

        self.send_error(404, "Endpoint API tidak ditemukan")

    def send_json_response(self, data: Any, status: int = 200):
        body = json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        # Format log ringkas
        sys.stderr.write(f"[{self.log_date_time_string()}] {format % args}\n")


def find_free_port(start_port: int = 5000, max_attempts: int = 20) -> int:
    for port in range(start_port, start_port + max_attempts):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            if s.connect_ex(("127.0.0.1", port)) != 0:
                return port
    return start_port


def run_server(port: int = 5000, auto_open: bool = True):
    port = find_free_port(port)
    server_address = ("127.0.0.1", port)
    httpd = HTTPServer(server_address, ExpertSystemHTTPHandler)
    url = f"http://127.0.0.1:{port}"

    print("=" * 70)
    print("  SISTEM PAKAR DIAGNOSIS HONDA VARIO 125 eSP (PGM-FI)")
    print("  Metode: Forward Chaining + Certainty Factor (CF)")
    print("=" * 70)
    print(f"Server aktif di: {url}")
    print("Tekan Ctrl + C di terminal untuk menghentikan server.")
    print("-" * 70)

    # Validasi awal basis pengetahuan
    val = es.validate()
    print(f"Status Basis Pengetahuan: {'VALID (Siap Pakai)' if val['valid'] else 'GALAT'}")
    print(f"Statistik: {val['stats']['total_gejala']} Gejala | {val['stats']['total_fakta_antara']} Fakta Antara | "
          f"{val['stats']['total_kesimpulan']} Kesimpulan | {val['stats']['total_aturan']} Aturan")
    print("=" * 70)

    if auto_open:
        try:
            webbrowser.open(url)
        except Exception:
            pass

    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nServer dihentikan oleh pengguna.")
    finally:
        httpd.server_close()


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Aplikasi Web Sistem Pakar Vario 125")
    parser.add_argument("--port", type=int, default=5000, help="Port server HTTP (default: 5000)")
    parser.add_argument("--no-browser", action="store_true", help="Jangan buka browser secara otomatis")
    args = parser.parse_args()

    run_server(port=args.port, auto_open=not args.no_browser)

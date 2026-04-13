#!/usr/bin/env python3
"""
==============================================================
  HTTP Login Server - Wireshark Capture Lab
  Untuk tujuan EDUKASI - memahami bahaya HTTP plain text
==============================================================

Cara pakai:
  1. python3 server.py
  2. Buka Wireshark -> pilih Loopback: lo
  3. Buka browser -> http://localhost:8080
  4. Isi form login -> klik Login
  5. Lihat paket di Wireshark!

Filter Wireshark:
  http.request.method == "POST"
  tcp.port == 8080
==============================================================
"""

from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse, unquote_plus
import os

PORT = 8080
HOST = "0.0.0.0"   # 0.0.0.0 agar bisa diakses dari LAN juga

# Path ke file login.html (harus di folder yang sama)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOGIN_HTML = os.path.join(BASE_DIR, "login.html")


class LoginHandler(BaseHTTPRequestHandler):

    # ------------------------------------------------------------------ #
    #  GET  ->  Tampilkan halaman login.html                               #
    # ------------------------------------------------------------------ #
    def do_GET(self):
        if self.path in ("/", "/index.html"):
            self._serve_file(LOGIN_HTML, "text/html")
        else:
            self._not_found()

    # ------------------------------------------------------------------ #
    #  POST  ->  Tangkap data login (inilah yang tertangkap Wireshark!)   #
    # ------------------------------------------------------------------ #
    def do_POST(self):
        if self.path == "/login":
            content_length = int(self.headers.get("Content-Length", 0))
            raw_body       = self.rfile.read(content_length).decode("utf-8")
            params         = parse_qs(raw_body)

            username = unquote_plus(params.get("username", [""])[0])
            password = unquote_plus(params.get("password", [""])[0])

            # ===================================================
            # DATA INI TERLIHAT JELAS DI WIRESHARK (PLAIN TEXT!)
            # ===================================================
            print("\n" + "="*55)
            print("  [!] DATA LOGIN DITERIMA SERVER")
            print("="*55)
            print(f"  Username  : {username}")
            print(f"  Password  : {password}")
            print(f"  Raw Body  : {raw_body}")
            print(f"  Client IP : {self.client_address[0]}")
            print("="*55)
            print("  [Wireshark] Filter: http.request.method == \"POST\"")
            print("="*55 + "\n")

            # Kirim response sukses ke browser
            response_html = f"""<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8">
  <title>Login Berhasil</title>
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      font-family: 'JetBrains Mono', monospace;
      background: #0a0a0f;
      color: #e8e8f0;
      min-height: 100vh;
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 1rem;
    }}
    .card {{
      background: #111118;
      border: 1px solid #1e1e2e;
      border-radius: 12px;
      padding: 2rem;
      max-width: 420px;
      width: 100%;
      text-align: center;
    }}
    .icon {{ font-size: 36px; margin-bottom: 1rem; }}
    h2 {{ font-size: 18px; font-weight: 600; margin-bottom: 8px; color: #00ff88; }}
    p {{ font-size: 13px; color: #888; margin-bottom: 1.5rem; }}
    .data-box {{
      background: #0d0d12;
      border: 1px solid #1e1e2e;
      border-radius: 8px;
      padding: 14px;
      text-align: left;
      font-size: 12px;
      line-height: 2;
      margin-bottom: 1rem;
    }}
    .key {{ color: #9cdcfe; }}
    .val {{ color: #ce9178; }}
    .warn {{
      background: rgba(255,68,68,0.1);
      border: 1px solid rgba(255,68,68,0.3);
      border-radius: 6px;
      padding: 10px 14px;
      font-size: 11px;
      color: #ff6666;
      text-align: left;
      line-height: 1.7;
    }}
    a {{
      display: inline-block;
      margin-top: 1.25rem;
      color: #00ff88;
      font-size: 12px;
      text-decoration: none;
    }}
    a:hover {{ text-decoration: underline; }}
  </style>
</head>
<body>
  <div class="card">
    <div class="icon">&#128275;</div>
    <h2>Login Berhasil!</h2>
    <p>Data kamu berhasil dikirim ke server — dan tertangkap Wireshark!</p>
    <div class="data-box">
      <span class="key">username</span> = <span class="val">{username}</span><br>
      <span class="key">password</span> = <span class="val">{password}</span><br>
    </div>
    <div class="warn">
      &#9888; Data di atas dikirim dalam bentuk <b>plain text</b> via HTTP.<br>
      Siapapun di jaringan yang sama bisa menangkapnya dengan Wireshark!<br><br>
      Solusi: Gunakan <b>HTTPS</b> agar data terenkripsi.
    </div>
    <a href="/">&#8592; Coba lagi</a>
  </div>
</body>
</html>"""

            self._send_response(200, response_html.encode("utf-8"), "text/html")
        else:
            self._not_found()

    # ------------------------------------------------------------------ #
    #  Helper methods                                                      #
    # ------------------------------------------------------------------ #
    def _serve_file(self, filepath, content_type):
        try:
            with open(filepath, "rb") as f:
                data = f.read()
            self._send_response(200, data, content_type)
        except FileNotFoundError:
            self._send_response(404, b"<h1>404 - File not found</h1>", "text/html")

    def _send_response(self, code, body, content_type):
        self.send_response(code)
        self.send_header("Content-Type", f"{content_type}; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        # Matikan cache agar tidak pakai HTTPS redirect
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _not_found(self):
        self._send_response(404, b"<h1>404 Not Found</h1>", "text/html")

    def log_message(self, format, *args):
        # Custom log format
        print(f"  [HTTP] {self.client_address[0]} - {format % args}")


# ------------------------------------------------------------------ #
#  Main                                                                #
# ------------------------------------------------------------------ #
if __name__ == "__main__":
    server = HTTPServer((HOST, PORT), LoginHandler)

    print("\n" + "="*55)
    print("  HTTP Login Server - Wireshark Lab")
    print("="*55)
    print(f"  Server jalan di  : http://localhost:{PORT}")
    print(f"  Akses dari LAN   : http://<IP-kamu>:{PORT}")
    print()
    print("  [Wireshark] Interface : Loopback: lo")
    print("  [Wireshark] Filter    : http.request.method == \"POST\"")
    print("              atau      : tcp.port == 8080")
    print()
    print("  Tekan Ctrl+C untuk stop server")
    print("="*55 + "\n")

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n  [!] Server dihentikan.")
        server.server_close()
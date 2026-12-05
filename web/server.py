"""Serveri web për demonstrimet (vetëm me librarinë standarde të Python-it).

Pjesë e përbashkët (Altina & Blenda).

Serveri bën dy gjëra:
  1. shërben faqet nga dosja web/static (HTML, CSS, JavaScript);
  2. pranon kërkesa /api/... dhe i ekzekuton në klasat tona Python
     (Stack, Queue), që faqja të tregojë sjelljen e kodit të vërtetë.

Secili modul API (p.sh. web/stack_api.py) ka një fjalor ROUTES:
    {("POST", "/api/stack/push"): funksioni, ...}
Funksioni merr trupin JSON të kërkesës dhe kthen (status_http, të_dhëna).

Ekzekutimi: python -m web.server   (pastaj hap http://localhost:8000)
"""

import argparse
import json
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from web import stack_api
from web import queue_api

# Blenda: këtu shto `from web import queue_api` dhe më poshtë `ROUTES.update(queue_api.ROUTES)`.

STATIC_DIR = (Path(__file__).parent / "static").resolve()

ROUTES = {}
ROUTES.update(stack_api.ROUTES)
ROUTES.update(queue_api.ROUTES)

CONTENT_TYPES = {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "text/javascript; charset=utf-8",
    ".svg": "image/svg+xml",
    ".png": "image/png",
    ".ico": "image/x-icon",
}

MAX_BODY = 10_000  # bajt; kërkesat e demove janë shumë më të vogla


class Handler(BaseHTTPRequestHandler):

    def do_GET(self):
        self._dispatch("GET")

    def do_POST(self):
        self._dispatch("POST")

    def _dispatch(self, method):
        path = urlparse(self.path).path
        handler = ROUTES.get((method, path))
        if handler is not None:
            body = self._read_json() if method == "POST" else {}
            if body is None:
                self._send_json(400, {"error": "Kërkesa nuk është JSON i vlefshëm."})
                return
            status, data = handler(body)
            self._send_json(status, data)
        elif method == "GET":
            self._send_static(path)
        else:
            self._send_json(404, {"error": "Adresa nuk u gjet."})

    def _read_json(self):
        length = int(self.headers.get("Content-Length") or 0)
        if length == 0:
            return {}
        if length > MAX_BODY:
            return None
        try:
            data = json.loads(self.rfile.read(length).decode("utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError):
            return None
        return data if isinstance(data, dict) else None

    def _send_json(self, status, data):
        payload = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(payload)

    def _send_static(self, path):
        if path.endswith("/"):
            path += "index.html"
        file = (STATIC_DIR / path.lstrip("/")).resolve()
        # mos lejo dalje jashtë dosjes static (p.sh. /../structures/stack.py)
        if not file.is_relative_to(STATIC_DIR) or not file.is_file():
            self._send_json(404, {"error": "Faqja nuk u gjet."})
            return
        payload = file.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", CONTENT_TYPES.get(file.suffix, "application/octet-stream"))
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, format, *args):
        pass  # mos e mbush terminalin me çdo kërkesë


def main():
    parser = argparse.ArgumentParser(description="Serveri i demove Stack & Queue")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--no-browser", action="store_true", help="mos e hap shfletuesin")
    args = parser.parse_args()

    server = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    url = f"http://localhost:{args.port}"
    print(f"Serveri po punon në {url}  (Ctrl+C për ta ndalur)")
    if not args.no_browser:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServeri u ndal.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()

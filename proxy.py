"""
WB API Proxy — запускай один раз, потом открывай дашборд в браузере.
Работает на http://localhost:8765
"""

import json
import urllib.request
import urllib.error
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

WB_APIS = {
    "statistics": "https://statistics-api.wildberries.ru",
    "analytics":  "https://seller-analytics-api.wildberries.ru",
    "content":    "https://suppliers-api.wildberries.ru",
    "common":     "https://common-api.wildberries.ru",
}

class ProxyHandler(BaseHTTPRequestHandler):

    def log_message(self, format, *args):
        print(f"  {args[0]} {args[1]}")

    def send_cors(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Authorization, Content-Type")

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_cors()
        self.end_headers()

    def proxy_request(self, method):
        parsed = urlparse(self.path)
        # path format: /wb/{api_key}/actual/wb/path?params
        parts = parsed.path.lstrip("/").split("/", 2)

        if len(parts) < 3 or parts[0] != "wb":
            self.send_response(400)
            self.send_cors()
            self.end_headers()
            self.wfile.write(b'{"error": "Bad path. Use /wb/{api}/path"}')
            return

        api_key = parts[1]   # e.g. "statistics"
        wb_path = "/" + parts[2]  # e.g. "/api/v1/supplier/stocks"

        base = WB_APIS.get(api_key)
        if not base:
            self.send_response(400)
            self.send_cors()
            self.end_headers()
            self.wfile.write(json.dumps({"error": f"Unknown api: {api_key}. Use: {list(WB_APIS.keys())}"}).encode())
            return

        query = parsed.query
        url = base + wb_path + ("?" + query if query else "")

        token = self.headers.get("Authorization", "")
        content_length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(content_length) if content_length else None

        req = urllib.request.Request(url, data=body, method=method)
        req.add_header("Authorization", token)
        req.add_header("Content-Type", "application/json")

        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = resp.read()
                self.send_response(resp.status)
                self.send_cors()
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(data)
        except urllib.error.HTTPError as e:
            data = e.read()
            self.send_response(e.code)
            self.send_cors()
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(data)
        except Exception as e:
            self.send_response(502)
            self.send_cors()
            self.end_headers()
            self.wfile.write(json.dumps({"error": str(e)}).encode())

    def do_GET(self):
        self.proxy_request("GET")

    def do_POST(self):
        self.proxy_request("POST")


if __name__ == "__main__":
    port = 8765
    server = HTTPServer(("localhost", port), ProxyHandler)
    print(f"\n✅ WB Proxy запущен на http://localhost:{port}")
    print(f"   Оставь это окно открытым и открывай дашборд в браузере.\n")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nПрокси остановлен.")

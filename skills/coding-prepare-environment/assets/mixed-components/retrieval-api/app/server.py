from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
from urllib.parse import parse_qs, urlsplit


ANSWERS = json.loads(Path(__file__).with_name("answers.json").read_bytes())


class RetrievalHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        target = urlsplit(self.path)
        if target.path == "/health":
            status, data = 200, {"status": "ok"}
        elif target.path == "/lookup":
            topic = parse_qs(target.query).get("q", [""])[0].strip().lower()
            status, data = 200, {"answer": ANSWERS.get(topic)}
        else:
            status, data = 404, {"error": "Not found"}
        body = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    with ThreadingHTTPServer(("0.0.0.0", 8000), RetrievalHandler) as server:
        server.serve_forever()

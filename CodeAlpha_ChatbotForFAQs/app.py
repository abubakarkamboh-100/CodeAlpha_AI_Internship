"""
CodeAlpha - Task 2: Chatbot for FAQs
Web server exposing the NLP FAQ matching engine and chat interface.
"""

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
from nlp_engine import FAQChatbotEngine

HOST = "127.0.0.1"
PORT = int(os.environ.get("PORT", "5002"))
BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"

engine = FAQChatbotEngine(BASE_DIR / "faqs.json")


class FAQChatbotHandler(BaseHTTPRequestHandler):
    """HTTP request handler for the FAQ Chatbot."""

    def _send_json(self, status: int, payload: dict) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _send_file(self, file_path: Path, content_type: str) -> None:
        if not file_path.exists() or not file_path.is_file():
            self.send_error(404, "File not found")
            return
        data = file_path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self) -> None:
        if self.path == "/" or self.path == "/index.html":
            self._send_file(STATIC_DIR / "index.html", "text/html; charset=utf-8")
        elif self.path == "/style.css":
            self._send_file(STATIC_DIR / "style.css", "text/css; charset=utf-8")
        elif self.path == "/script.js":
            self._send_file(
                STATIC_DIR / "script.js", "application/javascript; charset=utf-8"
            )
        elif self.path == "/api/faqs":
            self._send_json(
                200, {"faqs": engine.faqs, "nlp_backend": engine.nlp_backend}
            )
        elif self.path == "/health":
            self._send_json(
                200,
                {
                    "status": "ok",
                    "app": "CodeAlpha FAQ Chatbot",
                    "nlp_backend": engine.nlp_backend,
                    "faq_count": len(engine.faqs),
                },
            )
        else:
            self.send_error(404, "Not found")

    def do_POST(self) -> None:
        if self.path != "/api/chat":
            self.send_error(404, "Not found")
            return

        try:
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length).decode("utf-8")
            payload = json.loads(raw) if raw else {}
            message = str(payload.get("message", "")).strip()

            if not message:
                self._send_json(400, {"error": "Message cannot be empty."})
                return

            response = engine.get_response(message)
            self._send_json(200, response)
        except Exception as exc:
            self._send_json(500, {"error": str(exc)})

    def log_message(self, format: str, *args) -> None:
        print(f"[FAQBot] {self.address_string()} - {format % args}")


def main() -> None:
    server = ThreadingHTTPServer((HOST, PORT), FAQChatbotHandler)
    print(
        f"CodeAlpha FAQ Chatbot ({engine.nlp_backend}) running at http://{HOST}:{PORT}"
    )
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down server...")
        server.server_close()


if __name__ == "__main__":
    main()

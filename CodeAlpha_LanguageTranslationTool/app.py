"""
CodeAlpha - Task 1: Language Translation Tool
A web-based Language Translation Tool using Python's HTTP server and
Google Translate / MyMemory Translation APIs.
"""

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
from urllib.parse import quote
import requests

HOST = "127.0.0.1"
PORT = int(os.environ.get("PORT", "5001"))
BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"

LANGUAGES = [
    {"code": "auto", "name": "Auto Detect", "tts": "en-US"},
    {"code": "en", "name": "English", "tts": "en-US"},
    {"code": "ur", "name": "Urdu", "tts": "ur-PK"},
    {"code": "hi", "name": "Hindi", "tts": "hi-IN"},
    {"code": "ar", "name": "Arabic", "tts": "ar-SA"},
    {"code": "es", "name": "Spanish", "tts": "es-ES"},
    {"code": "fr", "name": "French", "tts": "fr-FR"},
    {"code": "de", "name": "German", "tts": "de-DE"},
    {"code": "zh-CN", "name": "Chinese (Simplified)", "tts": "zh-CN"},
    {"code": "ja", "name": "Japanese", "tts": "ja-JP"},
    {"code": "ko", "name": "Korean", "tts": "ko-KR"},
    {"code": "pt", "name": "Portuguese", "tts": "pt-PT"},
    {"code": "ru", "name": "Russian", "tts": "ru-RU"},
    {"code": "tr", "name": "Turkish", "tts": "tr-TR"},
    {"code": "it", "name": "Italian", "tts": "it-IT"},
    {"code": "nl", "name": "Dutch", "tts": "nl-NL"},
    {"code": "bn", "name": "Bengali", "tts": "bn-BD"},
    {"code": "fa", "name": "Persian", "tts": "fa-IR"},
]


def translate_with_google(text: str, source: str, target: str) -> dict:
    """Translate text using the Google Translate public endpoint."""
    url = (
        "https://translate.googleapis.com/translate_a/single"
        f"?client=gtx&sl={quote(source)}&tl={quote(target)}&dt=t&q={quote(text)}"
    )
    resp = requests.get(url, timeout=10)
    resp.raise_for_status()
    data = resp.json()

    translated_parts = [part[0] for part in data[0] if part and part[0]]
    translated_text = "".join(translated_parts)
    detected_source = data[2] if len(data) > 2 and data[2] else source

    return {
        "translated_text": translated_text,
        "detected_source": detected_source,
        "provider": "Google Translate API",
    }


def translate_with_mymemory(text: str, source: str, target: str) -> dict:
    """Fallback translation using MyMemory Translation API."""
    src = "en" if source == "auto" else source
    url = (
        "https://api.mymemory.translated.net/get"
        f"?q={quote(text)}&langpair={quote(src)}|{quote(target)}"
    )
    resp = requests.get(url, timeout=10)
    resp.raise_for_status()
    data = resp.json()

    if data.get("responseStatus") != 200:
        raise RuntimeError(data.get("responseDetails", "MyMemory API error"))

    return {
        "translated_text": data["responseData"]["translatedText"],
        "detected_source": src,
        "provider": "MyMemory Translation API",
    }


def translate_text(text: str, source: str, target: str) -> dict:
    """Translate text with Google Translate and fallback to MyMemory."""
    if not text.strip():
        raise ValueError("Input text cannot be empty.")
    if target == "auto":
        raise ValueError("Target language cannot be 'auto'.")
    if source == target:
        return {
            "translated_text": text,
            "detected_source": source,
            "provider": "Direct (Same Language)",
        }

    errors = []
    for fn in (translate_with_google, translate_with_mymemory):
        try:
            return fn(text, source, target)
        except Exception as exc:
            errors.append(str(exc))

    raise RuntimeError(
        "All translation providers failed. Check your internet connection. "
        f"Details: {' | '.join(errors)}"
    )


class TranslationHandler(BaseHTTPRequestHandler):
    """HTTP request handler for the Language Translation Tool."""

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
        elif self.path == "/api/languages":
            self._send_json(200, {"languages": LANGUAGES})
        elif self.path == "/health":
            self._send_json(200, {"status": "ok", "app": "CodeAlpha Language Translator"})
        else:
            self.send_error(404, "Not found")

    def do_POST(self) -> None:
        if self.path != "/api/translate":
            self.send_error(404, "Not found")
            return

        try:
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length).decode("utf-8")
            payload = json.loads(raw) if raw else {}

            text = str(payload.get("text", ""))
            source = str(payload.get("source", "auto"))
            target = str(payload.get("target", "ur"))

            result = translate_text(text, source, target)
            self._send_json(200, result)
        except ValueError as exc:
            self._send_json(400, {"error": str(exc)})
        except Exception as exc:
            self._send_json(502, {"error": str(exc)})

    def log_message(self, format: str, *args) -> None:
        print(f"[Translator] {self.address_string()} - {format % args}")


def main() -> None:
    server = ThreadingHTTPServer((HOST, PORT), TranslationHandler)
    print(f"CodeAlpha Language Translation Tool running at http://{HOST}:{PORT}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down server...")
        server.server_close()


if __name__ == "__main__":
    main()

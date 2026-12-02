from __future__ import annotations

import json
import mimetypes
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from src.service import DEFAULT_DEPTH, ModelService, ValidationError

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_DATA_PATH = BASE_DIR / "data" / "data_balita.csv"
WEB_DIR = BASE_DIR / "web"
MAX_BODY_BYTES = 65_536


def dispatch_api(
    service: ModelService, method: str, full_path: str, raw_body: bytes = b""
) -> tuple[int, dict]:
    parsed = urlparse(full_path)

    if method == "GET" and parsed.path == "/api/model":
        qs = parse_qs(parsed.query)
        try:
            max_depth = int(qs.get("max_depth", [str(DEFAULT_DEPTH)])[0])
        except ValueError:
            return (
                HTTPStatus.BAD_REQUEST,
                {"error": "Parameter max_depth harus berupa angka bulat (4–7)."},
            )
        criterion = qs.get("criterion", ["entropy"])[0].strip().lower()
        try:
            payload = service.get_model_payload(max_depth=max_depth, criterion=criterion)
            return HTTPStatus.OK, payload
        except ValidationError as exc:
            return HTTPStatus.BAD_REQUEST, {"error": str(exc)}

    if method == "POST" and parsed.path == "/api/predict":
        if not raw_body or len(raw_body) > MAX_BODY_BYTES:
            return HTTPStatus.BAD_REQUEST, {"error": "Ukuran payload JSON tidak valid."}
        try:
            body = json.loads(raw_body.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            return HTTPStatus.BAD_REQUEST, {"error": "Format JSON tidak valid."}
        if not isinstance(body, dict):
            return HTTPStatus.BAD_REQUEST, {"error": "Payload harus berupa objek JSON."}

        max_depth = body.get("max_depth", DEFAULT_DEPTH)
        criterion = str(body.get("criterion", "entropy")).strip().lower()
        try:
            result = service.predict(
                raw_features=body.get("features"),
                max_depth=max_depth,
                criterion=criterion,
            )
            return HTTPStatus.OK, result
        except ValidationError as exc:
            return HTTPStatus.BAD_REQUEST, {"error": str(exc)}

    return HTTPStatus.NOT_FOUND, {"error": "Endpoint tidak ditemukan."}


def _make_handler(service: ModelService, web_dir: Path):
    web_root = web_dir.resolve()

    class KBSHandler(BaseHTTPRequestHandler):
        def log_message(self, format: str, *args) -> None:
            return

        def _send_json(self, status: int, payload: dict) -> None:
            raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(raw)

        def _serve_static(self, rel_path: str) -> None:
            clean = "index.html" if rel_path in ("", "/") else rel_path.lstrip("/")
            target = (web_root / clean).resolve()
            if not str(target).startswith(str(web_root)) or not target.is_file():
                self._send_json(HTTPStatus.NOT_FOUND, {"error": "Halaman tidak ditemukan."})
                return

            mime, _ = mimetypes.guess_type(str(target))
            content_type = mime or "application/octet-stream"
            if content_type.startswith("text/") or content_type == "application/javascript":
                content_type += "; charset=utf-8"

            data = target.read_bytes()
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self) -> None:
            parsed = urlparse(self.path)
            if parsed.path.startswith("/api/"):
                status, payload = dispatch_api(service, "GET", self.path)
                self._send_json(status, payload)
                return
            self._serve_static(parsed.path)

        def do_POST(self) -> None:
            try:
                length = int(self.headers.get("Content-Length", "0"))
            except ValueError:
                self._send_json(HTTPStatus.BAD_REQUEST, {"error": "Header Content-Length tidak valid."})
                return
            if length < 0 or length > MAX_BODY_BYTES:
                self._send_json(HTTPStatus.BAD_REQUEST, {"error": "Ukuran payload JSON tidak valid."})
                return
            raw_body = self.rfile.read(length) if length else b""
            status, payload = dispatch_api(service, "POST", self.path, raw_body)
            self._send_json(status, payload)

    return KBSHandler


def create_server(
    host: str = "127.0.0.1",
    port: int = 8000,
    csv_path: str | Path = DEFAULT_DATA_PATH,
    web_dir: Path = WEB_DIR,
) -> ThreadingHTTPServer:
    service = ModelService(csv_path)
    handler = _make_handler(service, web_dir)
    return ThreadingHTTPServer((host, port), handler)


def main() -> None:
    server = create_server("127.0.0.1", 8000)
    print("Aplikasi Deteksi Stunting Balita Indonesia aktif di:")
    print("  http://localhost:8000")
    print("Tekan Ctrl+C untuk menghentikan server.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer dihentikan.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()

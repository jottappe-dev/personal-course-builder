"""
Servidor local da plataforma de estudos (gerado pela skill personal-course-builder).

- Serve a plataforma em http://127.0.0.1 (evita o erro 153 do YouTube em file://).
- Suporta requisicoes Range, necessarias para o video retomar do ponto exato.
- Salva o progresso do aluno em progresso.json, na propria pasta do curso.
"""

import http.server
import json
import os
import shutil
import socket
import socketserver
import subprocess
import sys
import threading
import webbrowser

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
PROGRESS_FILE = os.path.join(ROOT_DIR, "progresso.json")
MAX_PROGRESS_BYTES = 5 * 1024 * 1024
PORT_RANGE = range(8000, 8020)
_lock = threading.Lock()


def detect_python_command() -> str:
    """Comando que o aluno deve digitar no terminal para rodar os labs."""
    for candidate in ("python", "py"):
        if not shutil.which(candidate):
            continue
        try:
            subprocess.run(
                [candidate, "--version"],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=5,
            )
            return candidate
        except Exception:
            continue
    exe = sys.executable
    return f'& "{exe}"' if " " in exe else exe


PYTHON_CMD = detect_python_command()


class CourseHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=ROOT_DIR, **kwargs)

    # ---------- API de progresso ----------
    def _send_json(self, status: int, payload) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _same_origin(self) -> bool:
        origin = self.headers.get("Origin")
        if not origin:
            return True
        host = self.headers.get("Host", "")
        return origin in (f"http://{host}", f"https://{host}")

    def do_GET(self) -> None:
        path = self.path.split("?", 1)[0]
        if path == "/api/progress":
            with _lock:
                if os.path.exists(PROGRESS_FILE):
                    try:
                        with open(PROGRESS_FILE, "r", encoding="utf-8") as f:
                            return self._send_json(200, json.load(f))
                    except Exception:
                        pass
            return self._send_json(200, {})
        if path == "/api/info":
            return self._send_json(200, {"root": ROOT_DIR, "python": PYTHON_CMD})
        return super().do_GET()

    def do_POST(self) -> None:
        if self.path.split("?", 1)[0] != "/api/progress":
            return self._send_json(404, {"error": "not found"})
        if not self._same_origin():
            return self._send_json(403, {"error": "origin"})
        if not self.headers.get("Content-Type", "").startswith("application/json"):
            return self._send_json(415, {"error": "content-type"})
        length = int(self.headers.get("Content-Length") or 0)
        if length <= 0 or length > MAX_PROGRESS_BYTES:
            return self._send_json(413, {"error": "size"})
        try:
            data = json.loads(self.rfile.read(length).decode("utf-8"))
            if not isinstance(data, dict):
                raise ValueError("payload deve ser um objeto")
        except Exception:
            return self._send_json(400, {"error": "json"})
        tmp = PROGRESS_FILE + ".tmp"
        with _lock:
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False)
            os.replace(tmp, PROGRESS_FILE)
        self.send_response(204)
        self.end_headers()

    # ---------- Suporte a Range (seek/retomada de video) ----------
    def send_head(self):
        range_header = self.headers.get("Range")
        if not range_header or not range_header.startswith("bytes="):
            return super().send_head()
        path = self.translate_path(self.path)
        if os.path.isdir(path) or not os.path.isfile(path):
            return super().send_head()
        size = os.path.getsize(path)
        try:
            start_s, end_s = range_header[6:].split(",")[0].strip().split("-")
            if start_s == "":
                start = max(0, size - int(end_s))
                end = size - 1
            else:
                start = int(start_s)
                end = int(end_s) if end_s else size - 1
            end = min(end, size - 1)
            if start > end or start >= size:
                raise ValueError
        except ValueError:
            self.send_response(416)
            self.send_header("Content-Range", f"bytes */{size}")
            self.end_headers()
            return None
        f = open(path, "rb")
        f.seek(start)
        self._range_remaining = end - start + 1
        self.send_response(206)
        self.send_header("Content-Type", self.guess_type(path))
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        self.send_header("Content-Length", str(self._range_remaining))
        self.end_headers()
        return f

    def copyfile(self, source, outputfile):
        remaining = getattr(self, "_range_remaining", None)
        if remaining is None:
            return super().copyfile(source, outputfile)
        self._range_remaining = None
        while remaining > 0:
            chunk = source.read(min(64 * 1024, remaining))
            if not chunk:
                break
            outputfile.write(chunk)
            remaining -= len(chunk)

    def end_headers(self) -> None:
        self.send_header("Referrer-Policy", "strict-origin-when-cross-origin")
        self.send_header("Cache-Control", "no-store")
        if not self.headers.get("Range"):
            self.send_header("Accept-Ranges", "bytes")
        super().end_headers()

    def log_message(self, format: str, *args) -> None:
        pass

    def handle(self):
        try:
            super().handle()
        except (ConnectionResetError, BrokenPipeError, ConnectionAbortedError):
            pass

    def finish(self):
        try:
            super().finish()
        except (ConnectionResetError, BrokenPipeError, ConnectionAbortedError, OSError):
            pass


class ThreadingServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True

    def handle_error(self, request, client_address) -> None:
        exc = sys.exc_info()[1]
        if isinstance(exc, (ConnectionResetError, BrokenPipeError, ConnectionAbortedError)):
            return
        super().handle_error(request, client_address)


def find_free_port() -> int:
    for port in PORT_RANGE:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            if s.connect_ex(("127.0.0.1", port)) != 0:
                return port
    return 0


def main() -> None:
    port = find_free_port()
    if not port:
        print("[ERRO] Nenhuma porta livre entre 8000 e 8019.")
        raise SystemExit(1)
    url = f"http://127.0.0.1:{port}/"
    print("=" * 62)
    print("  Plataforma de estudos rodando")
    print(f"  Endereco: {url}")
    print(f"  Pasta:    {ROOT_DIR}")
    print("  Seu progresso e salvo automaticamente em progresso.json.")
    print("  Para encerrar, feche esta janela ou pressione CTRL+C.")
    print("=" * 62)
    if "--no-browser" not in sys.argv:
        threading.Timer(1.0, lambda: webbrowser.open(url)).start()
    with ThreadingServer(("127.0.0.1", port), CourseHandler) as httpd:
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nServidor encerrado.")


if __name__ == "__main__":
    main()

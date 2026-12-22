#!/usr/bin/env python3
"""Python 学习 Bot 入口（同时托管原静态站点，如目录里有 site.zip 或 dist/）

环境变量：
  BOT_TOKEN     Telegram Bot Token（必需，也可写在同目录 .env 文件里）
  BOT_ENABLED   设为 0 可只跑静态站点（默认 1）
  PORT / SERVER_PORT  静态站点端口，默认 25712
"""
import os
import sys
import threading
import time
import zipfile
import http.server
import mimetypes
import posixpath
import socketserver
import urllib.parse

BASE = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(BASE, "dist")
ZIP = os.path.join(BASE, "site.zip")
DATA_DIR = os.path.join(BASE, "data")
DB_PATH = os.path.join(DATA_DIR, "learn.db")
HOST = "0.0.0.0"
PORT = int(os.environ.get("SERVER_PORT") or os.environ.get("PORT") or 25712)

sys.path.insert(0, BASE)


def load_dotenv(path):
    if not os.path.exists(path):
        return
    try:
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = line.split("=", 1)
                k = k.strip()
                v = v.strip().strip('"').strip("'")
                if k and k not in os.environ:
                    os.environ[k] = v
    except Exception as e:
        print(f"[init] 读取 .env 失败: {e}", flush=True)


load_dotenv(os.path.join(BASE, ".env"))


# ---------------- 静态站点（可选：有 site.zip 或 dist/ 时启动） ----------------
def start_static_server():
    if not os.path.exists(os.path.join(DIST, "index.html")) and os.path.exists(ZIP):
        print("[init] 解压 site.zip ...", flush=True)
        with zipfile.ZipFile(ZIP) as zf:
            zf.extractall(DIST)
        print("[init] 解压完成", flush=True)

    if not os.path.exists(os.path.join(DIST, "index.html")):
        return None

    mimetypes.add_type("image/webp", ".webp")
    mimetypes.add_type("application/javascript", ".js")
    mimetypes.add_type("application/json", ".json")
    mimetypes.add_type("image/svg+xml", ".svg")
    mimetypes.add_type("font/woff2", ".woff2")

    class Handler(http.server.BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, fmt, *args):
            pass

        def _resolve(self):
            parsed = urllib.parse.urlparse(self.path)
            path = posixpath.normpath(urllib.parse.unquote(parsed.path))
            parts = [p for p in path.split("/") if p and p not in (".", "..")]
            file_path = os.path.join(DIST, *parts)
            if os.path.isdir(file_path):
                file_path = os.path.join(file_path, "index.html")
            if not os.path.isfile(file_path):
                if parts and parts[0] in ("assets", "data"):
                    return None
                file_path = os.path.join(DIST, "index.html")
                if not os.path.isfile(file_path):
                    return None
            return file_path

        def _serve(self, head_only=False):
            file_path = self._resolve()
            if not file_path:
                body = b"Not Found"
                self.send_response(404)
                self.send_header("Content-Type", "text/plain; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                if not head_only:
                    self.wfile.write(body)
                return
            rel = os.path.relpath(file_path, DIST).replace(os.sep, "/")
            ctype = mimetypes.guess_type(file_path)[0] or "application/octet-stream"
            size = os.path.getsize(file_path)
            if rel == "index.html":
                cache = "no-cache"
            elif rel.startswith("assets/") or rel.startswith("data/"):
                cache = "public, max-age=86400"
            else:
                cache = "public, max-age=3600"
            self.send_response(200)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(size))
            self.send_header("Cache-Control", cache)
            self.end_headers()
            if head_only:
                return
            with open(file_path, "rb") as f:
                while True:
                    chunk = f.read(64 * 1024)
                    if not chunk:
                        break
                    self.wfile.write(chunk)

        def do_GET(self):
            if self.path == "/__health":
                body = b"ok"
                self.send_response(200)
                self.send_header("Content-Type", "text/plain")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return
            self._serve(False)

        def do_HEAD(self):
            self._serve(True)

    class Server(socketserver.ThreadingMixIn, http.server.HTTPServer):
        daemon_threads = True
        allow_reuse_address = True

    try:
        httpd = Server((HOST, PORT), Handler)
    except OSError as e:
        print(f"[static] 端口 {PORT} 启动失败: {e}", flush=True)
        return None

    def serve():
        print(f"[static] 静态站点已启动 http://{HOST}:{PORT}  (dist={DIST})", flush=True)
        httpd.serve_forever()

    t = threading.Thread(target=serve, name="static-server", daemon=True)
    t.start()
    return httpd


# ---------------- Telegram Bot（可选：有 BOT_TOKEN 时启动） ----------------
def start_bot():
    token = os.environ.get("BOT_TOKEN", "").strip()
    if not token:
        print("[bot] 未配置 BOT_TOKEN，跳过 Bot 启动（只跑静态站点）", flush=True)
        return
    try:
        from store import Store
        import bot as botmod
        store = Store(DB_PATH)
        botmod.run_polling(token, store)
    except Exception as e:
        import traceback
        print(f"[bot] 启动失败: {e}", flush=True)
        traceback.print_exc()


if __name__ == "__main__":
    static_httpd = start_static_server()

    if os.environ.get("BOT_ENABLED", "1") == "1":
        threading.Thread(target=start_bot, name="telegram-bot", daemon=True).start()
    else:
        print("[init] BOT_ENABLED=0，仅运行静态站点", flush=True)

    try:
        while True:
            time.sleep(60)
    except KeyboardInterrupt:
        print("[init] 正在退出…", flush=True)

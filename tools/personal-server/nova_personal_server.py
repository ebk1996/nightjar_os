#!/usr/bin/env python3
"""NOVA Personal Server: local-only, read-only host status API."""
from __future__ import annotations

import argparse
import hmac
import json
import os
import platform
import secrets
import shutil
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

APP_DIR = Path.home() / ".config" / "nova"
TOKEN_FILE = APP_DIR / "personal-server.token"
DEFAULT_PORT = 8765


def load_or_create_token() -> str:
    APP_DIR.mkdir(mode=0o700, parents=True, exist_ok=True)
    APP_DIR.chmod(0o700)
    try:
        fd = os.open(TOKEN_FILE, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except FileExistsError:
        if TOKEN_FILE.is_symlink() or not TOKEN_FILE.is_file():
            raise RuntimeError(f"Token path must be a regular, non-symlink file: {TOKEN_FILE}")
        token_stat = TOKEN_FILE.stat()
        if token_stat.st_uid != os.getuid():
            raise RuntimeError(f"Token file must be owned by the current user: {TOKEN_FILE}")
        token = TOKEN_FILE.read_text(encoding="utf-8").strip()
        if len(token) < 32:
            raise RuntimeError(f"Invalid or weak token file: {TOKEN_FILE}")
        if TOKEN_FILE.stat().st_mode & 0o077:
            raise RuntimeError(f"Token permissions must be 0600: {TOKEN_FILE}")
        return token
    token = secrets.token_urlsafe(48)
    with os.fdopen(fd, "w", encoding="utf-8") as stream:
        stream.write(token + "\n")
    return token


def host_status() -> dict:
    home = Path.home()
    disk = shutil.disk_usage(home)
    memory = {}
    meminfo = Path("/proc/meminfo")
    if meminfo.is_file():
        for line in meminfo.read_text(encoding="ascii", errors="replace").splitlines():
            key, _, value = line.partition(":")
            if key in {"MemTotal", "MemAvailable"}:
                try:
                    memory[key] = int(value.strip().split()[0]) * 1024
                except (ValueError, IndexError):
                    pass
    return {
        "service": "nova-personal-server",
        "version": "0.1.0",
        "hostname": platform.node(),
        "platform": platform.platform(),
        "architecture": platform.machine(),
        "cpu_count": os.cpu_count(),
        "memory_bytes": memory,
        "home_disk": {
            "total_bytes": disk.total,
            "used_bytes": disk.used,
            "free_bytes": disk.free,
        },
        "observed_at": datetime.now(timezone.utc).isoformat(),
        "capabilities": {
            "host_status": True,
            "terminal": False,
            "vm_management": False,
            "remote_access": False,
        },
    }


class Handler(BaseHTTPRequestHandler):
    server_version = "NOVA-Personal-Server"
    sys_version = ""

    def _send(self, status: int, payload: dict) -> None:
        body = json.dumps(payload, separators=(",", ":")).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        if self.path == "/health":
            self._send(200, {"ok": True, "service": "nova-personal-server"})
            return
        if self.path != "/v1/status":
            self._send(404, {"error": "not_found"})
            return
        supplied = self.headers.get("Authorization", "")
        expected = "Bearer " + self.server.token
        if not hmac.compare_digest(supplied, expected):
            self._send(401, {"error": "unauthorized"})
            return
        self._send(200, host_status())

    def do_POST(self) -> None:
        self._send(405, {"error": "method_not_allowed"})

    def log_message(self, fmt: str, *args) -> None:
        # Never log request headers or bearer credentials.
        sys.stderr.write("nova-personal-server: " + (fmt % args) + "\n")


class LocalServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True


def serve(port: int) -> None:
    token = load_or_create_token()
    server = LocalServer(("127.0.0.1", port), Handler)
    server.token = token
    print(f"NOVA Personal Server listening on http://127.0.0.1:{port}", flush=True)
    print(f"Token file: {TOKEN_FILE} (mode 0600)", flush=True)
    try:
        server.serve_forever(poll_interval=0.5)
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


def status(port: int) -> int:
    try:
        token = TOKEN_FILE.read_text(encoding="utf-8").strip()
    except OSError:
        print("Personal Server token not found. Start the service first.", file=sys.stderr)
        return 1
    request = urllib.request.Request(
        f"http://127.0.0.1:{port}/v1/status",
        headers={"Authorization": "Bearer " + token},
    )
    try:
        with urllib.request.urlopen(request, timeout=3) as response:
            print(json.dumps(json.loads(response.read()), indent=2))
        return 0
    except (urllib.error.URLError, TimeoutError) as exc:
        print(f"Personal Server is unavailable: {exc}", file=sys.stderr)
        return 1


def main() -> int:
    parser = argparse.ArgumentParser(description="NOVA Personal Server local host service")
    sub = parser.add_subparsers(dest="command", required=True)
    run = sub.add_parser("serve", help="run the loopback-only status service")
    run.add_argument("--port", type=int, default=DEFAULT_PORT)
    show = sub.add_parser("status", help="show authenticated local host status")
    show.add_argument("--port", type=int, default=DEFAULT_PORT)
    args = parser.parse_args()
    if not 1024 <= args.port <= 65535:
        parser.error("port must be between 1024 and 65535")
    if args.command == "serve":
        serve(args.port)
        return 0
    return status(args.port)


if __name__ == "__main__":
    raise SystemExit(main())

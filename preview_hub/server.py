#!/usr/bin/env python3
"""Local preview server with HTTP Range (206 Partial Content) support for Safari/iOS/desktop media playback."""

from __future__ import annotations

import mimetypes
import os
import re
import socket
import sys
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(os.environ.get("AI_VIDEO_VAULT_ROOT") or Path(__file__).resolve().parents[1]).resolve()
HUB_INDEX = ROOT / "preview_hub" / "index.html"

EXTRA_MIME = {
    ".glb": "model/gltf-binary",
    ".gltf": "model/gltf+json",
    ".obj": "text/plain; charset=utf-8",
    ".mtl": "text/plain; charset=utf-8",
    ".cube": "text/plain; charset=utf-8",
    ".md": "text/markdown; charset=utf-8",
    ".json": "application/json; charset=utf-8",
    ".mp4": "video/mp4",
    ".webm": "video/webm",
    ".mp3": "audio/mpeg",
    ".wav": "audio/wav",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".html": "text/html; charset=utf-8",
}

RANGE_RE = re.compile(r"bytes=(\d*)-(\d*)")


def guess_mime(path: Path) -> str:
    ext = path.suffix.lower()
    if ext in EXTRA_MIME:
        return EXTRA_MIME[ext]
    mt, _ = mimetypes.guess_type(str(path))
    return mt or "application/octet-stream"


class RangeAssetHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, fmt: str, *args) -> None:
        # Quiet clean stdout logging
        sys.stdout.write(f"[hub] {self.address_string()} - {fmt % args}\n")
        sys.stdout.flush()

    def _resolve_target(self) -> Path | None:
        raw_path = unquote(urlsplit(self.path).path)
        if raw_path in ("/", "/index.html"):
            return HUB_INDEX
        rel = raw_path.lstrip("/")
        candidate = (ROOT / rel).resolve()
        if not candidate.is_relative_to(ROOT) or not candidate.is_file():
            return None
        return candidate

    def _serve(self, head_only: bool) -> None:
        target = self._resolve_target()
        if target is None:
            body = b"Not Found"
            self.send_response(HTTPStatus.NOT_FOUND)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            if not head_only:
                self.wfile.write(body)
            return

        file_size = target.stat().st_size
        ctype = guess_mime(target)
        range_hdr = self.headers.get("Range")

        start, end = 0, file_size - 1
        status = HTTPStatus.OK

        if range_hdr:
            m = RANGE_RE.match(range_hdr.strip())
            if m:
                s_str, e_str = m.groups()
                if s_str:
                    start = int(s_str)
                    end = int(e_str) if e_str else file_size - 1
                elif e_str:
                    suffix = int(e_str)
                    start = max(0, file_size - suffix)
                    end = file_size - 1
                if start >= file_size or start > end:
                    self.send_response(HTTPStatus.REQUESTED_RANGE_NOT_SATISFIABLE)
                    self.send_header("Content-Range", f"bytes */{file_size}")
                    self.send_header("Content-Length", "0")
                    self.end_headers()
                    return
                end = min(end, file_size - 1)
                status = HTTPStatus.PARTIAL_CONTENT

        length = end - start + 1
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(length))
        self.send_header("Cache-Control", "no-cache")
        if status == HTTPStatus.PARTIAL_CONTENT:
            self.send_header("Content-Range", f"bytes {start}-{end}/{file_size}")
        self.end_headers()

        if head_only:
            return

        chunk_size = 64 * 1024
        try:
            with target.open("rb") as f:
                f.seek(start)
                remaining = length
                while remaining > 0:
                    data = f.read(min(chunk_size, remaining))
                    if not data:
                        break
                    self.wfile.write(data)
                    remaining -= len(data)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def do_HEAD(self) -> None:
        self._serve(head_only=True)

    def do_GET(self) -> None:
        self._serve(head_only=False)


def pick_port(preferred: int = 18920) -> int:
    for port in range(preferred, preferred + 20):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            if s.connect_ex(("127.0.0.1", port)) != 0:
                return port
    raise RuntimeError("No free port found in range 18920..18939")


def main() -> None:
    preferred = int(os.environ.get("HUB_PORT", "18920"))
    port = pick_port(preferred)
    server = ThreadingHTTPServer(("127.0.0.1", port), RangeAssetHandler)
    print(f"LISTENING=http://127.0.0.1:{port}", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()

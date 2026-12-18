#!/usr/bin/env python3
"""Local preview server with HTTP Range (206 Partial Content) support and local AI search APIs.

Endpoints:
  - GET /                     -> preview_hub/index.html
  - GET /<vault-relative>     -> static file serving with HTTP 206 Range support
  - GET /api/search           -> fast (<50ms) hybrid retrieval via 26_/ai_asset_retriever.py
  - GET /api/neural_search    -> cross-lingual ChromaDB + MiniLM via persistent .venv stdio worker
  - GET /api/health           -> server & warm neural worker status
"""

from __future__ import annotations

import atexit
import contextlib
import importlib.util
import inspect
import io
import json
import mimetypes
import os
import re
import signal
import socket
import subprocess
import sys
import threading
import time
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, unquote, urlsplit

sys.dont_write_bytecode = True

ROOT = Path(os.environ.get("AI_VIDEO_VAULT_ROOT") or Path(__file__).resolve().parents[1]).resolve()
HUB_INDEX = ROOT / "preview_hub" / "index.html"
CAT26_DIR = ROOT / "26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库"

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
    ".js": "application/javascript; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".svg": "image/svg+xml",
}

RANGE_RE = re.compile(r"bytes=(\d*)-(\d*)")


def guess_mime(path: Path) -> str:
    ext = path.suffix.lower()
    if ext in EXTRA_MIME:
        return EXTRA_MIME[ext]
    mt, _ = mimetypes.guess_type(str(path))
    return mt or "application/octet-stream"


def _parse_bool_param(raw: str | None, default: bool = False) -> bool:
    if raw is None or raw == "":
        return default
    low = raw.strip().lower()
    if low in {"1", "true", "yes", "y", "on"}:
        return True
    if low in {"0", "false", "no", "n", "off"}:
        return False
    return default


def _parse_int_param(raw: str | None, default: int, lo: int = 1, hi: int = 100) -> int:
    if raw is None or raw == "":
        return default
    try:
        val = int(raw)
    except ValueError:
        return default
    return max(lo, min(hi, val))


def _parse_float_param(raw: str | None) -> float | None:
    if raw is None or raw == "":
        return None
    try:
        return float(raw)
    except ValueError:
        return None


def _norm_category_param(raw: str | None) -> str | None:
    if not raw:
        return None
    parts = []
    for tok in raw.split(","):
        t = tok.strip()
        if not t or t.lower() == "all":
            continue
        if t.lower().startswith("cat_") and t[4:].isdigit():
            t = f"{int(t[4:]):02d}"
        parts.append(t)
    return ",".join(parts) if parts else None


class _HybridRetrieverCache:
    """Thread-safe lazy loader for 26_/ai_asset_retriever.py."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._mtime: tuple[float, float] | None = None
        self._instance: Any = None

    def get(self) -> Any:
        idx_path = ROOT / "ai_catalog_index.jsonl"
        ret_path = CAT26_DIR / "ai_asset_retriever.py"
        if not ret_path.is_file():
            raise FileNotFoundError(f"retriever missing: {ret_path}")
        mtime = (
            idx_path.stat().st_mtime if idx_path.is_file() else 0.0,
            ret_path.stat().st_mtime,
        )
        with self._lock:
            if self._instance is not None and self._mtime == mtime:
                return self._instance
            if str(CAT26_DIR) not in sys.path:
                sys.path.insert(0, str(CAT26_DIR))
            spec = importlib.util.spec_from_file_location("ai_asset_retriever_hub", str(ret_path))
            if spec is None or spec.loader is None:
                raise ImportError(f"cannot load {ret_path}")
            mod = importlib.util.module_from_spec(spec)
            with contextlib.redirect_stdout(io.StringIO()):
                spec.loader.exec_module(mod)
            sig = inspect.signature(mod.AssetRetriever.__init__)
            kwargs: dict[str, Any] = {"index_path": idx_path, "repo_root": ROOT}
            sem_path = ROOT / "ai_semantic_index.npz"
            if "semantic_index_path" in sig.parameters and sem_path.is_file():
                kwargs["semantic_index_path"] = sem_path
            with contextlib.redirect_stdout(io.StringIO()):
                inst = mod.AssetRetriever(**kwargs)
            self._instance = inst
            self._mtime = mtime
            return inst


class _PersistentNeuralWorker:
    """Thread-safe manager for a single persistent .venv chroma_search.py --stdio-worker child."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._proc: subprocess.Popen[str] | None = None
        self._req_seq = 0
        self._ready_info: dict[str, Any] = {}

    def is_warm(self) -> bool:
        proc = self._proc
        return proc is not None and proc.poll() is None

    def _kill_locked(self) -> None:
        proc = self._proc
        self._proc = None
        if proc is None:
            return
        try:
            if proc.poll() is None:
                if proc.stdin:
                    try:
                        proc.stdin.write('{"cmd":"quit"}\n')
                        proc.stdin.flush()
                        proc.stdin.close()
                    except Exception:
                        pass
                try:
                    proc.wait(timeout=2.0)
                except subprocess.TimeoutExpired:
                    proc.terminate()
                    try:
                        proc.wait(timeout=2.0)
                    except subprocess.TimeoutExpired:
                        proc.kill()
        except Exception:
            pass

    def stop(self) -> None:
        with self._lock:
            self._kill_locked()

    def _start_locked(self) -> None:
        venv_py = ROOT / ".venv" / "bin" / "python"
        script = ROOT / "scripts" / "chroma_search.py"
        chroma_dir = ROOT / ".chroma"
        if not venv_py.is_file():
            raise FileNotFoundError(f"neural venv python missing: {venv_py}")
        if not script.is_file():
            raise FileNotFoundError(f"chroma_search.py missing: {script}")
        if not chroma_dir.is_dir():
            raise FileNotFoundError(
                f"chroma index missing: {chroma_dir} (run .venv/bin/python -B scripts/build_chroma_index.py)"
            )

        env = dict(os.environ)
        env["AI_VIDEO_VAULT_ROOT"] = str(ROOT)
        env["PYTHONUNBUFFERED"] = "1"
        env.setdefault("HF_HUB_DISABLE_PROGRESS_BARS", "1")
        env.setdefault("TOKENIZERS_PARALLELISM", "false")

        proc = subprocess.Popen(
            [str(venv_py), "-B", str(script), "--stdio-worker", "--root", str(ROOT)],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=sys.stderr,
            text=True,
            encoding="utf-8",
            bufsize=1,
            cwd=str(ROOT),
            env=env,
        )
        assert proc.stdout is not None
        ready_line = proc.stdout.readline()
        if not ready_line:
            rc = proc.poll()
            raise RuntimeError(f"neural worker exited before ready handshake (rc={rc})")
        try:
            ready = json.loads(ready_line)
        except json.JSONDecodeError as exc:
            proc.terminate()
            raise RuntimeError(f"neural worker invalid handshake: {ready_line[:200]}") from exc
        if not isinstance(ready, dict) or not ready.get("ready"):
            proc.terminate()
            raise RuntimeError(f"neural worker failed init: {ready}")

        self._proc = proc
        self._ready_info = ready
        sys.stdout.write(
            f"[hub] neural worker ready: indexed={ready.get('indexed')} load_ms={ready.get('load_ms')}\n"
        )
        sys.stdout.flush()

    def query(self, payload: dict[str, Any]) -> dict[str, Any]:
        t0 = time.perf_counter()
        with self._lock:
            was_warm = self.is_warm()
            last_err: Exception | None = None
            for attempt in range(2):
                if not self.is_warm():
                    was_warm = False
                    self._kill_locked()
                    self._start_locked()
                proc = self._proc
                assert proc is not None and proc.stdin is not None and proc.stdout is not None
                self._req_seq += 1
                req = dict(payload)
                req["id"] = self._req_seq
                try:
                    proc.stdin.write(json.dumps(req, ensure_ascii=False, separators=(",", ":")) + "\n")
                    proc.stdin.flush()
                    line = proc.stdout.readline()
                    if not line:
                        raise BrokenPipeError("neural worker closed stdout unexpectedly")
                    resp = json.loads(line)
                    if not isinstance(resp, dict):
                        raise ValueError("neural worker returned non-object JSON")
                    if "elapsed_ms" in resp:
                        resp["worker_ms"] = resp["elapsed_ms"]
                    resp["elapsed_ms"] = round((time.perf_counter() - t0) * 1000.0, 2)
                    resp["warm"] = bool(was_warm)
                    resp["mode"] = "neural"
                    resp["source"] = "preview_hub_daemon"
                    return resp
                except (BrokenPipeError, OSError, json.JSONDecodeError, ValueError) as exc:
                    last_err = exc
                    self._kill_locked()
                    if attempt == 0:
                        continue
            raise RuntimeError(f"neural worker failed after retry: {last_err}")


_HYBRID_CACHE = _HybridRetrieverCache()
_NEURAL_WORKER = _PersistentNeuralWorker()
atexit.register(_NEURAL_WORKER.stop)


def _handle_signal(signum: int, _frame: Any) -> None:
    _NEURAL_WORKER.stop()
    raise SystemExit(0)


class RangeAssetHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, fmt: str, *args: Any) -> None:
        sys.stdout.write(f"[hub] {self.address_string()} - {fmt % args}\n")
        sys.stdout.flush()

    def _send_json(self, status: HTTPStatus, payload: dict[str, Any], *, head_only: bool = False) -> None:
        raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        if not head_only:
            self.wfile.write(raw)

    def _api_health(self, head_only: bool) -> None:
        self._send_json(
            HTTPStatus.OK,
            {
                "ok": True,
                "root": str(ROOT),
                "neural_worker_warm": _NEURAL_WORKER.is_warm(),
                "chroma_present": (ROOT / ".chroma").is_dir(),
                "venv_present": (ROOT / ".venv" / "bin" / "python").is_file(),
            },
            head_only=head_only,
        )

    def _api_hybrid_search(self, qs: dict[str, list[str]], head_only: bool) -> None:
        t0 = time.perf_counter()

        def _first(key: str) -> str | None:
            vals = qs.get(key)
            return vals[0] if vals else None

        q = (_first("q") or _first("query") or "").strip()
        limit = _parse_int_param(_first("limit") or _first("top_k"), default=20, lo=1, hi=100)
        category = _norm_category_param(_first("category"))
        aspect = (_first("aspect") or "").strip() or None
        if aspect and aspect.lower() in {"all", "any"}:
            aspect = None
        room_pack = (_first("room_pack") or "").strip() or None
        color_temp = (_first("color_temp") or "").strip() or None
        luma_min = _parse_float_param(_first("luma_min"))
        luma_max = _parse_float_param(_first("luma_max"))
        include_people = _parse_bool_param(_first("include_people"), default=False)
        include_vocals = _parse_bool_param(_first("include_vocals"), default=False)

        if not q and not category and not aspect and not room_pack:
            self._send_json(
                HTTPStatus.BAD_REQUEST,
                {"ok": False, "error": "Provide query parameter 'q' (or category/aspect/room_pack)"},
                head_only=head_only,
            )
            return

        try:
            ret = _HYBRID_CACHE.get()
            sig = inspect.signature(ret.search)
            allowed = set(sig.parameters.keys())
            raw_kw: dict[str, Any] = {
                "query": q or None,
                "category": category,
                "aspect": aspect,
                "room_pack": room_pack,
                "color_temp": color_temp,
                "luma_min": luma_min,
                "luma_max": luma_max,
                "no_people": not include_people,
                "no_vocals": not include_vocals,
                "top_k": limit,
                "semantic": True,
            }
            fwd = {k: v for k, v in raw_kw.items() if k in allowed and v is not None}
            with contextlib.redirect_stdout(io.StringIO()):
                res = ret.search(**fwd)
            raw_results = res.get("results") or []
            items: list[dict[str, Any]] = []
            for r in raw_results:
                rel = str(r.get("relative_path") or "")
                items.append(
                    {
                        "asset_id": str(r.get("asset_id") or ""),
                        "score": float(r.get("score") or 0.0),
                        "file_name": Path(rel).name if rel else "",
                        "relative_path": rel,
                        "category": str(r.get("category") or ""),
                        "asset_type": str(r.get("asset_type") or ""),
                        "aspect_ratio": str(r.get("aspect_ratio") or ""),
                        "license_tier": str(r.get("license_tier") or ""),
                        "duration_sec": r.get("duration_sec"),
                        "contains_people": bool(r.get("contains_people", False)),
                        "contains_vocals": bool(r.get("contains_vocals", False)),
                        "summary_zh": str(r.get("summary_zh") or ""),
                    }
                )
            elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 2)
            self._send_json(
                HTTPStatus.OK,
                {
                    "ok": True,
                    "mode": "hybrid",
                    "query": q,
                    "total_matches": int(res.get("total_matches") or len(items)),
                    "returned": len(items),
                    "total": len(items),
                    "elapsed_ms": elapsed_ms,
                    "query_ms": res.get("query_ms", elapsed_ms),
                    "warm": True,
                    "filters": {
                        "no_people": not include_people,
                        "no_vocals": not include_vocals,
                        "category": category,
                        "aspect": aspect,
                        "room_pack": room_pack,
                    },
                    "items": items,
                    "results": raw_results,
                },
                head_only=head_only,
            )
        except Exception as exc:
            self._send_json(
                HTTPStatus.INTERNAL_SERVER_ERROR,
                {"ok": False, "mode": "hybrid", "error": str(exc)},
                head_only=head_only,
            )

    def _api_neural_search(self, qs: dict[str, list[str]], head_only: bool) -> None:
        def _first(key: str) -> str | None:
            vals = qs.get(key)
            return vals[0] if vals else None

        q = (_first("q") or _first("query") or "").strip()
        if not q:
            self._send_json(
                HTTPStatus.BAD_REQUEST,
                {"ok": False, "mode": "neural", "error": "Missing required query parameter 'q'"},
                head_only=head_only,
            )
            return

        limit = _parse_int_param(_first("limit") or _first("top_k"), default=10, lo=1, hi=100)
        category = _norm_category_param(_first("category"))
        aspect = (_first("aspect") or "").strip() or None
        if aspect and aspect.lower() in {"all", "any"}:
            aspect = None
        asset_type = (_first("asset_type") or "").strip() or None
        include_people = _parse_bool_param(_first("include_people"), default=False)
        include_vocals = _parse_bool_param(_first("include_vocals"), default=False)

        try:
            resp = _NEURAL_WORKER.query(
                {
                    "cmd": "search",
                    "query": q,
                    "limit": limit,
                    "category": category,
                    "aspect": aspect,
                    "asset_type": asset_type,
                    "include_people": include_people,
                    "include_vocals": include_vocals,
                }
            )
            status = HTTPStatus.OK if resp.get("ok") else HTTPStatus.INTERNAL_SERVER_ERROR
            self._send_json(status, resp, head_only=head_only)
        except FileNotFoundError as exc:
            self._send_json(
                HTTPStatus.SERVICE_UNAVAILABLE,
                {"ok": False, "mode": "neural", "error": str(exc)},
                head_only=head_only,
            )
        except Exception as exc:
            self._send_json(
                HTTPStatus.INTERNAL_SERVER_ERROR,
                {"ok": False, "mode": "neural", "error": str(exc)},
                head_only=head_only,
            )

    def _resolve_target(self, raw_path: str) -> Path | None:
        if raw_path in ("/", "/index.html"):
            return HUB_INDEX
        rel = raw_path.lstrip("/")
        candidate = (ROOT / rel).resolve()
        if not candidate.is_relative_to(ROOT) or not candidate.is_file():
            return None
        return candidate

    def _serve(self, head_only: bool) -> None:
        parsed = urlsplit(self.path)
        raw_path = unquote(parsed.path)

        if raw_path == "/api/health":
            self._api_health(head_only)
            return
        if raw_path == "/api/search":
            self._api_hybrid_search(parse_qs(parsed.query, keep_blank_values=False), head_only)
            return
        if raw_path == "/api/neural_search":
            self._api_neural_search(parse_qs(parsed.query, keep_blank_values=False), head_only)
            return

        target = self._resolve_target(raw_path)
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
    signal.signal(signal.SIGTERM, _handle_signal)
    signal.signal(signal.SIGINT, _handle_signal)
    preferred = int(os.environ.get("HUB_PORT", "18920"))
    port = pick_port(preferred)
    server = ThreadingHTTPServer(("127.0.0.1", port), RangeAssetHandler)
    print(f"LISTENING=http://127.0.0.1:{port}", flush=True)
    try:
        server.serve_forever()
    finally:
        _NEURAL_WORKER.stop()


if __name__ == "__main__":
    main()

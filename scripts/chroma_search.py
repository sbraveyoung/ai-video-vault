#!/usr/bin/env python3
"""Query the ChromaDB neural semantic index built by build_chroma_index.py.

Supports:
  - Direct CLI query (auto-accelerated via warm 18920 preview hub daemon unless --direct)
  - Metadata filtering: default --no-people / --no-vocals (opt-in --include-people /
    --include-vocals), plus --category, --aspect, --asset-type
  - --top-k alias for --limit
  - Persistent JSON-lines stdio worker (--stdio-worker / --daemon-stdio) so
    preview_hub/server.py keeps MiniLM warm in a single .venv child process (<100ms/query)

Run with the vault-local venv:

    .venv/bin/python -B scripts/chroma_search.py "古筝 转场" --top-k 8
    .venv/bin/python -B scripts/chroma_search.py "雨夜霓虹" --category 08 --aspect 9:16 --json
    .venv/bin/python -B scripts/chroma_search.py --stdio-worker
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

sys.dont_write_bytecode = True

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from build_chroma_index import COLLECTION_NAME, MODEL_NAME, ROOT  # noqa: E402

MAX_LIMIT = 100
DEFAULT_PREVIEW_URL = "http://127.0.0.1:18920"
DEFAULT_HTTP_TIMEOUT = 1.5
ASPECT_DIM_RE = re.compile(r"(\d+)\s*[x×]\s*(\d+)")


def _split_csv(val: str | list[str] | None) -> list[str]:
    if not val:
        return []
    raw_list = [val] if isinstance(val, str) else list(val)
    out: list[str] = []
    for item in raw_list:
        for part in str(item).split(","):
            p = part.strip()
            if p:
                out.append(p)
    return out


def _norm_aspect(aspect: str | None) -> str | None:
    if not aspect:
        return None
    raw = str(aspect).strip().lower()
    if not raw or raw in {"all", "any", "*"}:
        return None
    mapping = {
        "9:16": "9:16",
        "9x16": "9:16",
        "9/16": "9:16",
        "vertical": "9:16",
        "portrait": "9:16",
        "1080:1920": "9:16",
        "1080x1920": "9:16",
        "16:9": "16:9",
        "16x9": "16:9",
        "16/9": "16:9",
        "horizontal": "16:9",
        "landscape": "16:9",
        "wide": "16:9",
        "1920:1080": "16:9",
        "1920x1080": "16:9",
        "1:1": "1:1",
        "1x1": "1:1",
        "1/1": "1:1",
        "square": "1:1",
        "3:4": "3:4",
        "3x4": "3:4",
        "3/4": "3:4",
        "1080:1440": "3:4",
        "1080x1440": "3:4",
        "xhs": "3:4",
        "xiaohongshu": "3:4",
        "4:5": "4:5",
        "4x5": "4:5",
        "4/5": "4:5",
    }
    if raw in mapping:
        return mapping[raw]
    s = ASPECT_DIM_RE.sub(r"\1:\2", raw).replace("/", ":")
    return mapping.get(s, s)


def _category_matches(meta_cat: str, meta_rel: str, tokens: list[str]) -> bool:
    if not tokens:
        return True
    mc = (meta_cat or "").lower()
    mr = (meta_rel or "").lower()
    for tok in tokens:
        t = tok.lower().strip()
        if not t:
            continue
        if t.isdigit() and len(t) <= 2:
            prefix = f"{int(t):02d}_"
            if mc.startswith(prefix) or mr.startswith(prefix):
                return True
        elif t.startswith("cat_") and t[4:].isdigit():
            prefix = f"{int(t[4:]):02d}_"
            if mc.startswith(prefix) or mr.startswith(prefix):
                return True
        else:
            if mc == t or mc.startswith(t) or mr.startswith(t):
                return True
    return False


def _asset_type_matches(meta_type: str, tokens: list[str]) -> bool:
    if not tokens:
        return True
    mt = (meta_type or "").lower()
    for tok in tokens:
        t = tok.lower().strip()
        if t and (mt == t or t in mt):
            return True
    return False


def _load_sentence_transformer(model_name: str) -> Any:
    os.environ.setdefault("HF_HUB_DISABLE_PROGRESS_BARS", "1")
    os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
    from sentence_transformers import SentenceTransformer

    try:
        return SentenceTransformer(model_name, local_files_only=True)
    except Exception:
        return SentenceTransformer(model_name)


class WarmNeuralSearcher:
    """Keeps ChromaDB client + SentenceTransformer warm in-process."""

    def __init__(self, root: Path, model_name: str = MODEL_NAME, *, warmup: bool = False) -> None:
        import chromadb

        self.root = Path(root).resolve()
        self.model_name = model_name
        self.chroma_dir = self.root / ".chroma"
        if not self.chroma_dir.is_dir():
            raise FileNotFoundError(
                f"chroma index not built yet: {self.chroma_dir} "
                "(run .venv/bin/python -B scripts/build_chroma_index.py)"
            )

        t0 = time.perf_counter()
        self.client = chromadb.PersistentClient(path=str(self.chroma_dir))
        try:
            self.collection = self.client.get_collection(COLLECTION_NAME)
        except chromadb.errors.NotFoundError as exc:
            raise FileNotFoundError(
                f"chroma collection '{COLLECTION_NAME}' missing; run scripts/build_chroma_index.py first"
            ) from exc

        self.n_indexed = int(self.collection.count())
        self._known_categories: list[str] = []
        self._known_asset_types: list[str] = []
        self._all_have_people_bool = False
        self._all_have_vocals_bool = False
        self._inspect_collection_metadata()

        self.model = _load_sentence_transformer(model_name)
        if warmup:
            self.model.encode(["warmup"], convert_to_numpy=True, normalize_embeddings=True, show_progress_bar=False)
        self.load_ms = round((time.perf_counter() - t0) * 1000.0, 1)

    def _inspect_collection_metadata(self) -> None:
        if self.n_indexed <= 0:
            return
        data = self.collection.get(include=["metadatas"])
        metas = data.get("metadatas") or []
        cats: set[str] = set()
        atypes: set[str] = set()
        people_bool_cnt = 0
        vocals_bool_cnt = 0
        for m in metas:
            if not isinstance(m, dict):
                continue
            c = str(m.get("category") or "")
            if c:
                cats.add(c)
            at = str(m.get("asset_type") or "")
            if at:
                atypes.add(at)
            if isinstance(m.get("contains_people"), bool):
                people_bool_cnt += 1
            if isinstance(m.get("contains_vocals"), bool):
                vocals_bool_cnt += 1
        self._known_categories = sorted(cats)
        self._known_asset_types = sorted(atypes)
        self._all_have_people_bool = (len(metas) > 0 and people_bool_cnt == len(metas))
        self._all_have_vocals_bool = (len(metas) > 0 and vocals_bool_cnt == len(metas))

    def _build_where(
        self,
        *,
        no_people: bool,
        no_vocals: bool,
        cat_tokens: list[str],
        aspect_norm: str | None,
        type_tokens: list[str],
    ) -> tuple[dict[str, Any] | None, bool]:
        """Return (where_clause, empty_short_circuit)."""
        clauses: list[dict[str, Any]] = []

        if no_people and self._all_have_people_bool:
            clauses.append({"contains_people": False})
        if no_vocals and self._all_have_vocals_bool:
            clauses.append({"contains_vocals": False})
        if aspect_norm:
            clauses.append({"aspect_ratio": aspect_norm})

        if cat_tokens and self._known_categories:
            matched_cats = [c for c in self._known_categories if _category_matches(c, c, cat_tokens)]
            if not matched_cats:
                return None, True
            if len(matched_cats) == 1:
                clauses.append({"category": matched_cats[0]})
            else:
                clauses.append({"category": {"$in": matched_cats}})

        if type_tokens and self._known_asset_types:
            matched_types = [t for t in self._known_asset_types if _asset_type_matches(t, type_tokens)]
            if not matched_types:
                return None, True
            if len(matched_types) == 1:
                clauses.append({"asset_type": matched_types[0]})
            else:
                clauses.append({"asset_type": {"$in": matched_types}})

        if not clauses:
            return None, False
        if len(clauses) == 1:
            return clauses[0], False
        return {"$and": clauses}, False

    def search(
        self,
        query: str,
        *,
        limit: int = 10,
        no_people: bool = True,
        no_vocals: bool = True,
        category: str | list[str] | None = None,
        aspect: str | None = None,
        asset_type: str | list[str] | None = None,
    ) -> dict[str, Any]:
        t0 = time.perf_counter()
        q = str(query or "").strip()
        if not q:
            raise ValueError("query cannot be empty")
        lim = max(1, min(int(limit), MAX_LIMIT))
        cat_tokens = _split_csv(category)
        type_tokens = _split_csv(asset_type)
        aspect_norm = _norm_aspect(aspect)

        filters_meta = {
            "no_people": bool(no_people),
            "no_vocals": bool(no_vocals),
            "category": ",".join(cat_tokens) if cat_tokens else None,
            "aspect": aspect_norm,
            "asset_type": ",".join(type_tokens) if type_tokens else None,
        }

        if self.n_indexed == 0:
            return {
                "ok": True,
                "items": [],
                "total": 0,
                "query": q,
                "filters": filters_meta,
                "elapsed_ms": round((time.perf_counter() - t0) * 1000.0, 2),
            }

        where, empty_short = self._build_where(
            no_people=no_people,
            no_vocals=no_vocals,
            cat_tokens=cat_tokens,
            aspect_norm=aspect_norm,
            type_tokens=type_tokens,
        )
        if empty_short:
            return {
                "ok": True,
                "items": [],
                "total": 0,
                "query": q,
                "filters": filters_meta,
                "elapsed_ms": round((time.perf_counter() - t0) * 1000.0, 2),
            }

        vec = self.model.encode(
            [q],
            convert_to_numpy=True,
            normalize_embeddings=True,
            show_progress_bar=False,
        )
        # Over-fetch candidate pool so safe post-filtering never drops valid assets
        n_fetch = min(self.n_indexed, max(lim * 4, 40))
        q_kwargs: dict[str, Any] = {
            "query_embeddings": [v.tolist() for v in vec],
            "n_results": n_fetch,
        }
        if where is not None:
            q_kwargs["where"] = where

        try:
            res = self.collection.query(**q_kwargs)
        except Exception:
            # Fallback to unfiltered over-fetch + Python post-filter if Chroma where complains
            q_kwargs.pop("where", None)
            q_kwargs["n_results"] = min(self.n_indexed, max(lim * 8, 80))
            res = self.collection.query(**q_kwargs)

        ids = (res.get("ids") or [[]])[0]
        dists = (res.get("distances") or [[]])[0]
        metas = (res.get("metadatas") or [[]])[0]

        items: list[dict[str, Any]] = []
        for asset_id, dist, meta in zip(ids, dists, metas):
            m = dict(meta or {})
            if no_people and m.get("contains_people") is True:
                continue
            if no_vocals and m.get("contains_vocals") is True:
                continue
            if aspect_norm and str(m.get("aspect_ratio") or "") != aspect_norm:
                continue
            if cat_tokens and not _category_matches(str(m.get("category") or ""), str(m.get("relative_path") or ""), cat_tokens):
                continue
            if type_tokens and not _asset_type_matches(str(m.get("asset_type") or ""), type_tokens):
                continue

            items.append(
                {
                    "asset_id": str(asset_id),
                    "score": round(1.0 - float(dist), 6),
                    "file_name": str(m.get("file_name") or ""),
                    "relative_path": str(m.get("relative_path") or ""),
                    "category": str(m.get("category") or ""),
                    "asset_type": str(m.get("asset_type") or ""),
                    "aspect_ratio": str(m.get("aspect_ratio") or ""),
                    "license_tier": str(m.get("license_tier") or ""),
                    "duration_sec": m.get("duration_sec"),
                    "contains_people": bool(m.get("contains_people", False)),
                    "contains_vocals": bool(m.get("contains_vocals", False)),
                    "summary_zh": str(m.get("summary_zh") or ""),
                }
            )
            if len(items) >= lim:
                break

        return {
            "ok": True,
            "items": items,
            "total": len(items),
            "query": q,
            "filters": filters_meta,
            "elapsed_ms": round((time.perf_counter() - t0) * 1000.0, 2),
        }


def search(
    root: Path,
    query: str,
    *,
    limit: int = 10,
    model_name: str = MODEL_NAME,
    no_people: bool = True,
    no_vocals: bool = True,
    category: str | list[str] | None = None,
    aspect: str | None = None,
    asset_type: str | list[str] | None = None,
) -> dict[str, Any]:
    searcher = WarmNeuralSearcher(root, model_name=model_name, warmup=False)
    payload = searcher.search(
        query,
        limit=limit,
        no_people=no_people,
        no_vocals=no_vocals,
        category=category,
        aspect=aspect,
        asset_type=asset_type,
    )
    payload["warm"] = False
    payload["source"] = "local_chroma_direct"
    return payload


def try_warm_daemon_search(
    query: str,
    *,
    limit: int = 10,
    no_people: bool = True,
    no_vocals: bool = True,
    category: str | None = None,
    aspect: str | None = None,
    asset_type: str | None = None,
    timeout: float | None = None,
) -> dict[str, Any] | None:
    """Fast HTTP GET to the warm preview_hub /api/neural_search daemon."""
    base_url = os.environ.get("AI_VIDEO_VAULT_PREVIEW_URL", DEFAULT_PREVIEW_URL).strip().rstrip("/")
    if not base_url:
        return None
    if timeout is None:
        try:
            timeout = float(os.environ.get("AI_VIDEO_VAULT_NEURAL_HTTP_TIMEOUT", str(DEFAULT_HTTP_TIMEOUT)))
        except ValueError:
            timeout = DEFAULT_HTTP_TIMEOUT

    params: dict[str, str] = {
        "q": query,
        "limit": str(limit),
        "include_people": "0" if no_people else "1",
        "include_vocals": "0" if no_vocals else "1",
    }
    if category:
        params["category"] = str(category)
    if aspect:
        params["aspect"] = str(aspect)
    if asset_type:
        params["asset_type"] = str(asset_type)

    url = f"{base_url}/api/neural_search?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(url, headers={"Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            if resp.status != 200:
                return None
            data = json.loads(resp.read().decode("utf-8"))
            if isinstance(data, dict) and data.get("ok") is True and isinstance(data.get("items"), list):
                data.setdefault("source", "preview_hub_daemon")
                return data
    except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError, ValueError):
        return None
    return None


def run_stdio_worker(root: Path, model_name: str = MODEL_NAME) -> int:
    """Persistent JSON-lines stdin/stdout worker keeping MiniLM + Chroma warm."""
    proto_out = sys.stdout
    # Redirect library stdout noise (transformers/tqdm) to stderr
    sys.stdout = sys.stderr

    def _send(obj: dict[str, Any]) -> None:
        proto_out.write(json.dumps(obj, ensure_ascii=False, separators=(",", ":")) + "\n")
        proto_out.flush()

    try:
        searcher = WarmNeuralSearcher(root, model_name=model_name, warmup=True)
    except Exception as exc:
        _send({"ready": False, "ok": False, "error": str(exc)})
        return 1

    _send(
        {
            "ready": True,
            "ok": True,
            "indexed": searcher.n_indexed,
            "load_ms": searcher.load_ms,
            "model": model_name,
        }
    )

    for raw_line in sys.stdin:
        line = raw_line.strip()
        if not line:
            continue
        req_id = None
        try:
            req = json.loads(line)
            if not isinstance(req, dict):
                raise ValueError("Request must be a JSON object")
            req_id = req.get("id")
            cmd = str(req.get("cmd") or "search").lower()
            if cmd == "ping":
                resp = {"ok": True, "pong": True, "warm": True, "indexed": searcher.n_indexed}
            elif cmd in {"quit", "exit", "shutdown"}:
                resp = {"ok": True, "bye": True}
                if req_id is not None:
                    resp["id"] = req_id
                _send(resp)
                break
            else:
                include_people = bool(req.get("include_people", False))
                include_vocals = bool(req.get("include_vocals", False))
                no_people = bool(req.get("no_people", not include_people))
                no_vocals = bool(req.get("no_vocals", not include_vocals))
                resp = searcher.search(
                    str(req.get("query") or req.get("q") or ""),
                    limit=int(req.get("limit") or req.get("top_k") or 10),
                    no_people=no_people,
                    no_vocals=no_vocals,
                    category=req.get("category"),
                    aspect=req.get("aspect"),
                    asset_type=req.get("asset_type"),
                )
                resp["warm"] = True
                resp["source"] = "chroma_stdio_worker"
        except Exception as exc:
            resp = {"ok": False, "error": str(exc)}
        if req_id is not None:
            resp["id"] = req_id
        _send(resp)
    return 0


def _emit_error(msg: str, *, as_json: bool) -> int:
    if as_json:
        print(json.dumps({"ok": False, "error": msg}, ensure_ascii=False))
    else:
        print(f"Error: {msg}", file=sys.stderr)
    return 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query", nargs="?", default=None, help="Free-text ZH/EN semantic query")
    parser.add_argument("--limit", "--top-k", dest="limit", type=int, default=10, help="Max results (alias: --top-k)")
    parser.add_argument("--category", default=None, help="Filter category prefix/name (CSV, e.g. '08' or '02,41')")
    parser.add_argument("--aspect", default=None, help="Filter aspect ratio (e.g. '9:16', '16:9', '3:4', '1:1')")
    parser.add_argument("--asset-type", default=None, help="Filter asset_type (CSV)")
    parser.add_argument("--no-people", action="store_true", default=True, help="Exclude contains_people=true (default)")
    parser.add_argument("--include-people", action="store_true", help="Include assets with people")
    parser.add_argument("--no-vocals", action="store_true", default=True, help="Exclude contains_vocals=true (default)")
    parser.add_argument("--include-vocals", action="store_true", help="Include assets with vocals")
    parser.add_argument("--direct", action="store_true", help="Bypass warm 18920 daemon and query local ChromaDB directly")
    parser.add_argument("--stdio-worker", "--daemon-stdio", dest="stdio_worker", action="store_true",
                        help="Run persistent JSON-lines stdin/stdout worker keeping MiniLM warm")
    parser.add_argument("--root", default=str(ROOT))
    parser.add_argument("--model", default=MODEL_NAME)
    parser.add_argument("--json", action="store_true", dest="as_json", help="Emit compact JSON")
    args = parser.parse_args(argv)

    root = Path(args.root).resolve()
    if args.stdio_worker:
        return run_stdio_worker(root, model_name=args.model)

    query = str(args.query or "").strip()
    if not query:
        return _emit_error("query cannot be empty", as_json=args.as_json)
    if args.limit < 1 or args.limit > MAX_LIMIT:
        return _emit_error(f"--limit/--top-k must be between 1 and {MAX_LIMIT}", as_json=args.as_json)

    no_people = not bool(args.include_people)
    no_vocals = not bool(args.include_vocals)

    payload: dict[str, Any] | None = None
    if not args.direct and root == ROOT.resolve() and args.model == MODEL_NAME:
        payload = try_warm_daemon_search(
            query,
            limit=args.limit,
            no_people=no_people,
            no_vocals=no_vocals,
            category=args.category,
            aspect=args.aspect,
            asset_type=args.asset_type,
        )

    if payload is None:
        if not (root / ".chroma").is_dir():
            return _emit_error(
                f"chroma index not built yet: {root / '.chroma'} "
                "(run .venv/bin/python -B scripts/build_chroma_index.py)",
                as_json=args.as_json,
            )
        try:
            payload = search(
                root,
                query,
                limit=args.limit,
                model_name=args.model,
                no_people=no_people,
                no_vocals=no_vocals,
                category=args.category,
                aspect=args.aspect,
                asset_type=args.asset_type,
            )
        except (FileNotFoundError, ValueError, RuntimeError, OSError) as exc:
            return _emit_error(str(exc), as_json=args.as_json)

    if args.as_json:
        print(json.dumps(payload, ensure_ascii=False))
    else:
        for i, it in enumerate(payload["items"], 1):
            print(f"{i:2d}. [{it['score']:.3f}] {it['relative_path']}")
            if it.get("summary_zh"):
                print(f"     {it['summary_zh'][:80]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

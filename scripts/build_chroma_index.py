#!/usr/bin/env python3
"""Build a ChromaDB neural semantic index over `ai_catalog_index.jsonl`.

Complements (does not replace) the deterministic 128-dim LSA index
(`ai_semantic_index.npz`): this one embeds ZH+EN summaries with a multilingual
sentence-transformers model for true cross-lingual vector search.

Run with the vault-local venv (chromadb + sentence-transformers):

    .venv/bin/python -B scripts/build_chroma_index.py --reset

Output: `<root>/.chroma/` (collection `ai_video_vault`, cosine space).
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path
from typing import Any

MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
COLLECTION_NAME = "ai_video_vault"
MAX_DOC_CHARS = 2000
DEFAULT_BATCH = 128

ROOT = Path(__file__).resolve().parents[1]


def load_records(catalog: Path) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    with catalog.open("r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            if rec.get("asset_id") and rec.get("relative_path"):
                records.append(rec)
    return records


def build_document(rec: dict[str, Any]) -> str:
    parts = [Path(str(rec["relative_path"])).name]
    for key in ("summary_zh", "summary_en"):
        val = str(rec.get(key) or "").strip()
        if val:
            parts.append(val)
    tags: list[str] = []
    for key in ("scene_tags", "mood_tags", "genre_fit", "narrative_role"):
        val = rec.get(key)
        if isinstance(val, list):
            tags.extend(str(t) for t in val if str(t).strip())
        elif val:
            tags.append(str(val))
    if tags:
        parts.append("tags: " + ", ".join(tags[:24]))
    return "\n".join(parts)[:MAX_DOC_CHARS]


def build_metadata(rec: dict[str, Any]) -> dict[str, Any]:
    meta: dict[str, Any] = {
        "asset_id": str(rec["asset_id"]),
        "file_name": Path(str(rec["relative_path"])).name,
        "relative_path": str(rec["relative_path"]),
        "category": str(rec.get("category") or ""),
        "subcategory": str(rec.get("subcategory") or ""),
        "asset_type": str(rec.get("asset_type") or ""),
        "license_tier": str(rec.get("license_tier") or ""),
        "aspect_ratio": str(rec.get("aspect_ratio") or ""),
        "summary_zh": str(rec.get("summary_zh") or "")[:500],
        "summary_en": str(rec.get("summary_en") or "")[:500],
    }
    for key in ("duration_sec", "mean_luma"):
        val = rec.get(key)
        if isinstance(val, (int, float)) and not isinstance(val, bool):
            meta[key] = float(val)
    for key in ("contains_people", "contains_vocals", "has_alpha", "loopable"):
        val = rec.get(key)
        if isinstance(val, bool):
            meta[key] = val
    return meta


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=str(ROOT))
    parser.add_argument("--catalog", default=None, help="Override ai_catalog_index.jsonl path")
    parser.add_argument("--batch", type=int, default=DEFAULT_BATCH)
    parser.add_argument("--limit", type=int, default=0, help="Index only the first N records (smoke test)")
    parser.add_argument("--reset", action="store_true", help="Delete and rebuild the collection")
    parser.add_argument("--model", default=MODEL_NAME)
    args = parser.parse_args(argv)

    root = Path(args.root).resolve()
    catalog = Path(args.catalog).resolve() if args.catalog else root / "ai_catalog_index.jsonl"
    if not catalog.is_file():
        print(f"catalog not found: {catalog}", file=sys.stderr)
        return 1

    import chromadb
    from sentence_transformers import SentenceTransformer

    records = load_records(catalog)
    if args.limit > 0:
        records = records[: args.limit]
    print(f"loading model {args.model} ...", flush=True)
    model = SentenceTransformer(args.model)

    client = chromadb.PersistentClient(path=str(root / ".chroma"))
    if args.reset:
        try:
            client.delete_collection(COLLECTION_NAME)
        except chromadb.errors.NotFoundError:
            pass
    collection = client.get_or_create_collection(
        COLLECTION_NAME, metadata={"hnsw:space": "cosine"}
    )

    t0 = time.time()
    done = 0
    batch = max(1, int(args.batch))
    for i in range(0, len(records), batch):
        chunk = records[i : i + batch]
        docs = [build_document(r) for r in chunk]
        vecs = model.encode(docs, convert_to_numpy=True, normalize_embeddings=True)
        collection.upsert(
            ids=[str(r["asset_id"]) for r in chunk],
            documents=docs,
            embeddings=[v.tolist() for v in vecs],
            metadatas=[build_metadata(r) for r in chunk],
        )
        done += len(chunk)
        print(f"  upserted {done}/{len(records)}", flush=True)

    print(
        json.dumps(
            {
                "ok": True,
                "indexed": done,
                "total_in_index": int(collection.count()),
                "index_dir": str(root / ".chroma"),
                "collection": COLLECTION_NAME,
                "model": args.model,
                "elapsed_sec": round(time.time() - t0, 1),
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

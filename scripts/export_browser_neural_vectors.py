#!/usr/bin/env python3
"""Export all 5,428 x 384-dim ChromaDB embeddings to a compact row-wise int8 binary
for zero-backend browser-local Transformers.js vector search on GitHub Pages.

Run with the vault-local ChromaDB venv:

    .venv/bin/python -B scripts/export_browser_neural_vectors.py

Output format (`site/data/neural_embeddings_q8.bin`, little-endian):
  - Header (16 bytes): magic b"AVVQ" (4B), uint32 count (5428), uint32 dim (384), uint32 reserved (0)
  - Scales: float32[count] (per-row max(abs(v)) / 127.0)
  - Quantized matrix: int8[count * dim] (row-major, aligned 1:1 with site/data/asset_catalog_slim.json)
"""

from __future__ import annotations

import argparse
import gzip
import json
import os
import struct
import sys
from pathlib import Path

import chromadb
import numpy as np

MAGIC = b"AVVQ"
COLLECTION_NAME = "ai_video_vault"
EXPECTED_DIM = 384


def load_ordered_ids(root: Path) -> list[str]:
    slim_path = root / "site" / "data" / "asset_catalog_slim.json"
    if not slim_path.is_file():
        raise FileNotFoundError(
            f"Missing {slim_path}. Run `python3 -B scripts/build_pages_site_data.py` first."
        )
    slim = json.loads(slim_path.read_text(encoding="utf-8"))
    slim_ids = [str(row[0]) for row in (slim.get("assets") or [])]

    catalog_path = root / "ai_catalog_index.jsonl"
    if catalog_path.is_file():
        cat_ids: list[str] = []
        with catalog_path.open("r", encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                rec = json.loads(line)
                if rec.get("asset_id") and rec.get("relative_path"):
                    cat_ids.append(str(rec["asset_id"]))
        if slim_ids != cat_ids:
            raise RuntimeError(
                f"asset_id order mismatch between asset_catalog_slim.json ({len(slim_ids)}) "
                f"and ai_catalog_index.jsonl ({len(cat_ids)})"
            )
    return slim_ids


def fetch_chroma_embeddings(root: Path, ordered_ids: list[str]) -> np.ndarray:
    chroma_dir = root / ".chroma"
    if not chroma_dir.is_dir():
        raise FileNotFoundError(f"ChromaDB directory not found: {chroma_dir}")

    client = chromadb.PersistentClient(path=str(chroma_dir))
    col = client.get_collection(COLLECTION_NAME)
    total = int(col.count())
    if total != len(ordered_ids):
        raise RuntimeError(
            f"ChromaDB count ({total}) != catalog asset count ({len(ordered_ids)})"
        )

    # Fetch in chunks to stay memory-friendly and preserve exact mapping by ID
    id_to_vec: dict[str, np.ndarray] = {}
    batch_size = 1000
    for offset in range(0, total, batch_size):
        chunk = col.get(limit=batch_size, offset=offset, include=["embeddings"])
        ids = chunk.get("ids") or []
        embs = chunk.get("embeddings")
        if embs is None:
            raise RuntimeError("ChromaDB returned no embeddings")
        for aid, vec in zip(ids, embs):
            id_to_vec[str(aid)] = np.asarray(vec, dtype=np.float32)

    missing = [aid for aid in ordered_ids if aid not in id_to_vec]
    if missing:
        raise RuntimeError(f"Missing {len(missing)} asset_ids in ChromaDB, e.g. {missing[:5]}")

    mat = np.stack([id_to_vec[aid] for aid in ordered_ids], axis=0).astype(np.float32)
    if mat.ndim != 2 or mat.shape[1] != EXPECTED_DIM:
        raise RuntimeError(f"Expected (N, {EXPECTED_DIM}) matrix, got {mat.shape}")

    # Ensure exact unit L2 normalization
    norms = np.linalg.norm(mat, axis=1, keepdims=True)
    norms = np.where(norms > 1e-12, norms, 1.0)
    mat = (mat / norms).astype(np.float32)
    return mat


def quantize_rowwise_int8(mat: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    max_abs = np.max(np.abs(mat), axis=1).astype(np.float32)
    scales = np.where(max_abs > 1e-12, max_abs / 127.0, 1.0).astype(np.float32)
    q = np.clip(np.rint(mat / scales[:, None]), -127, 127).astype(np.int8)
    return scales, q


def write_avvq(out_path: Path, scales: np.ndarray, q: np.ndarray) -> None:
    count, dim = q.shape
    header = struct.pack("<4sIII", MAGIC, count, dim, 0)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("wb") as fh:
        fh.write(header)
        fh.write(scales.astype("<f4", copy=False).tobytes(order="C"))
        fh.write(q.astype(np.int8, copy=False).tobytes(order="C"))


def verify_avvq(out_path: Path, ref_f32: np.ndarray) -> dict[str, float | int]:
    raw = out_path.read_bytes()
    magic, count, dim, reserved = struct.unpack_from("<4sIII", raw, 0)
    assert magic == MAGIC, f"Bad magic: {magic!r}"
    assert count == ref_f32.shape[0], f"Bad count: {count} != {ref_f32.shape[0]}"
    assert dim == ref_f32.shape[1], f"Bad dim: {dim} != {ref_f32.shape[1]}"
    assert reserved == 0, f"Bad reserved field: {reserved}"

    expected_bytes = 16 + count * 4 + count * dim
    assert len(raw) == expected_bytes, f"Unexpected byte length: {len(raw)} != {expected_bytes}"

    scales_end = 16 + count * 4
    scales = np.frombuffer(raw, dtype="<f4", count=count, offset=16)
    q = np.frombuffer(raw, dtype=np.int8, count=count * dim, offset=scales_end).reshape(count, dim)

    deq = q.astype(np.float32) * scales[:, None]
    deq_norms = np.linalg.norm(deq, axis=1)
    self_cos = np.sum(ref_f32 * deq, axis=1) / np.maximum(deq_norms, 1e-12)
    mean_self_cos = float(np.mean(self_cos))
    min_self_cos = float(np.min(self_cos))

    # Compare pairwise dot products across 2,000 deterministic random pairs
    rng = np.random.default_rng(42)
    idx_a = rng.integers(0, count, size=2000)
    idx_b = rng.integers(0, count, size=2000)
    sim_f32 = np.sum(ref_f32[idx_a] * ref_f32[idx_b], axis=1)
    sim_q8 = np.sum(deq[idx_a] * deq[idx_b], axis=1)
    pair_abs_err = np.abs(sim_f32 - sim_q8)
    pair_max_err = float(np.max(pair_abs_err))
    pair_mean_err = float(np.mean(pair_abs_err))
    pair_corr = float(np.corrcoef(sim_f32, sim_q8)[0, 1])

    assert min_self_cos > 0.999, f"Self cosine below 0.999: min={min_self_cos:.6f}"
    assert pair_corr > 0.999, f"Pairwise similarity correlation below 0.999: {pair_corr:.6f}"

    gz_bytes = len(gzip.compress(raw, compresslevel=6))
    return {
        "count": count,
        "dim": dim,
        "raw_bytes": len(raw),
        "gzip_bytes": gz_bytes,
        "mean_self_cosine": mean_self_cos,
        "min_self_cosine": min_self_cos,
        "pairwise_corr_2000": pair_corr,
        "pairwise_mean_abs_err": pair_mean_err,
        "pairwise_max_abs_err": pair_max_err,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--root",
        default=os.environ.get("AI_VIDEO_VAULT_ROOT") or str(Path(__file__).resolve().parent.parent),
    )
    parser.add_argument(
        "--out",
        default=None,
        help="Output path (defaults to <root>/site/data/neural_embeddings_q8.bin)",
    )
    args = parser.parse_args(argv)

    root = Path(args.root).resolve()
    out_path = Path(args.out).resolve() if args.out else root / "site" / "data" / "neural_embeddings_q8.bin"

    ordered_ids = load_ordered_ids(root)
    mat_f32 = fetch_chroma_embeddings(root, ordered_ids)
    scales, q = quantize_rowwise_int8(mat_f32)
    write_avvq(out_path, scales, q)
    stats = verify_avvq(out_path, mat_f32)

    raw_mb = stats["raw_bytes"] / (1024 * 1024)
    gz_mb = stats["gzip_bytes"] / (1024 * 1024)
    print(
        f"[OK] Wrote {out_path} ({raw_mb:.2f} MB raw / {gz_mb:.2f} MB gzip) — "
        f"{stats['count']}x{stats['dim']} int8 aligned 1:1 with asset_catalog_slim.json\n"
        f"     Self cosine vs float32: mean={stats['mean_self_cosine']:.6f}, min={stats['min_self_cosine']:.6f}\n"
        f"     Pairwise (2,000 pairs): corr={stats['pairwise_corr_2000']:.6f}, "
        f"mean_err={stats['pairwise_mean_abs_err']:.6f}, max_err={stats['pairwise_max_abs_err']:.6f}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Offline deterministic 128-dim float16 Truncated SVD / LSA semantic vector builder.

Pure NumPy + SciPy sparse implementation (zero sklearn dependency).
Reads `ai_catalog_index.jsonl`, enriches each asset document with equivalence clusters
from `26_.../ai_synonym_and_concept_lexicon.json`, builds a subword+word TF-IDF sparse
matrix (top ~9,500 terms), computes deterministic `svds(k=128)`, and saves L2-normalized
`doc_vecs` (N x 128, float16), `term_proj` (V x 128, float16), `idf` (V, float32),
and `vocab` into a compact compressed `.npz` (< 5 MB, builds in < 5s).
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import os
import re
import time
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

import numpy as np
from scipy import sparse
from scipy.sparse.linalg import svds

CAMEL_RE = re.compile(r"([a-z0-9])([A-Z])")
LATIN_SPLIT_RE = re.compile(r"[a-z0-9+#]+")
CJK_RUN_RE = re.compile(r"[\u4e00-\u9fff]+")

STOPWORDS = {
    "the",
    "and",
    "for",
    "with",
    "from",
    "into",
    "that",
    "this",
    "your",
    "are",
    "for",
    "not",
    "use",
    "via",
    "per",
    "all",
    "meta",
    "json",
    "mp4",
    "png",
    "jpg",
    "jpeg",
    "wav",
    "mp3",
    "webm",
    "svg",
    "glb",
    "obj",
    "mtl",
    "cube",
    "html",
    "py",
    "sh",
    "md",
    "1080",
    "1920",
    "1080p",
    "30fps",
    "60fps",
    "48khz",
    "yuv420p",
    "yuva420p",
    "h264",
    "rgba",
    "dbfs",
    "lufs",
    "rms",
    "px",
    "sec",
    "s",
}

LUMA_LABELS = {
    "dark": "dark 暗调 低明度 深夜 昏暗",
    "mid": "mid 中等明度 自然光",
    "bright": "bright 高亮 明亮 亮调",
}

COLOR_TEMP_LABELS = {
    "warm": "warm 偏暖 暖色调 暖光",
    "cool": "cool 偏冷 冷色调 冷光",
    "neutral": "neutral 中性色调 中性自然色调",
}


def default_vault_root() -> Path:
    return Path(os.environ.get("AI_VIDEO_VAULT_ROOT") or Path(__file__).resolve().parent.parent).resolve()


def tokenize_for_svd(text: str) -> list[str]:
    """Extract deterministic bilingual word + CamelCase + CJK 2/3-gram tokens."""
    if not text:
        return []
    expanded = CAMEL_RE.sub(r"\1 \2", text)
    low = expanded.lower()
    out: list[str] = []

    for tok in LATIN_SPLIT_RE.findall(low):
        if len(tok) < 2 or tok in STOPWORDS or tok.isdigit():
            continue
        out.append(tok)

    for run in CJK_RUN_RE.findall(low):
        n = len(run)
        if n == 1:
            continue
        if n <= 4:
            out.append(run)
        for i in range(n - 1):
            out.append(run[i : i + 2])
        if n >= 3:
            for i in range(n - 2):
                out.append(run[i : i + 3])
    return out


def load_lexicon(lexicon_path: Path) -> tuple[list[tuple[str, list[str]]], dict[str, list[int]]]:
    """Load clusters and build normalized term -> cluster index mapping."""
    if not lexicon_path.is_file():
        return [], {}
    data = json.loads(lexicon_path.read_text(encoding="utf-8"))
    clusters: list[tuple[str, list[str]]] = []
    term_to_clusters: dict[str, list[int]] = defaultdict(list)
    for item in data.get("clusters") or []:
        cid = str(item.get("id") or "").strip()
        raw_terms = [str(t).strip().lower() for t in (item.get("terms") or []) if str(t).strip()]
        if not cid or not raw_terms:
            continue
        idx = len(clusters)
        clusters.append((cid, raw_terms))
        for term in raw_terms:
            if idx not in term_to_clusters[term]:
                term_to_clusters[term].append(idx)
    return clusters, dict(term_to_clusters)


def build_doc_term_weights(
    rec: dict[str, Any],
    clusters: list[tuple[str, list[str]]],
    term_to_clusters: dict[str, list[int]],
) -> dict[str, float]:
    """Build weighted term dictionary for a single catalog record."""
    weights: dict[str, float] = defaultdict(float)

    hi_parts = [
        str(rec.get("narrative_role") or ""),
        str(rec.get("asset_type") or ""),
        " ".join(str(x) for x in (rec.get("mood_tags") or [])),
        " ".join(str(x) for x in (rec.get("scene_tags") or [])),
        " ".join(str(x) for x in (rec.get("genre_fit") or [])),
    ]
    mid_parts = [
        str(rec.get("asset_id") or ""),
        str(rec.get("relative_path") or "").replace("/", " "),
        str(rec.get("category") or ""),
        str(rec.get("subcategory") or ""),
    ]
    summ_parts = [
        str(rec.get("summary_zh") or ""),
        str(rec.get("summary_en") or ""),
    ]

    ct = str(rec.get("color_temp") or "").lower()
    if ct in COLOR_TEMP_LABELS:
        mid_parts.append(COLOR_TEMP_LABELS[ct])
    ml = rec.get("mean_luma")
    if isinstance(ml, (int, float)):
        bucket = "dark" if ml < 70.0 else ("mid" if ml <= 170.0 else "bright")
        mid_parts.append(LUMA_LABELS[bucket])

    hi_text = " ".join(hi_parts)
    mid_text = " ".join(mid_parts)
    summ_text = " ".join(summ_parts)

    for tok in tokenize_for_svd(hi_text):
        weights[tok] += 2.2
    for tok in tokenize_for_svd(mid_text):
        weights[tok] += 1.4
    for tok in tokenize_for_svd(summ_text):
        weights[tok] += 1.0

    # Match synonym clusters from raw tags + extracted tokens
    if term_to_clusters:
        probe_terms: set[str] = set(weights.keys())
        for raw_tag in (
            (rec.get("mood_tags") or [])
            + (rec.get("scene_tags") or [])
            + (rec.get("genre_fit") or [])
        ):
            t = str(raw_tag).strip().lower()
            if t:
                probe_terms.add(t)
        matched_cids: set[int] = set()
        for tok in probe_terms:
            cids = term_to_clusters.get(tok)
            if cids:
                matched_cids.update(cids)
        for cid_idx in sorted(matched_cids):
            cid_name, terms = clusters[cid_idx]
            weights[f"__clu_{cid_name}"] += 1.6
            for syn in terms:
                if len(syn) >= 2 and syn not in STOPWORDS:
                    weights[syn] += 0.30
    return weights


def build_semantic_index(
    index_path: Path,
    lexicon_path: Path,
    out_path: Path,
    dim: int = 128,
    max_vocab: int = 9500,
) -> dict[str, Any]:
    t0 = time.perf_counter()
    if not index_path.is_file():
        raise FileNotFoundError(f"Catalog JSONL not found: {index_path}")

    records: list[dict[str, Any]] = []
    with index_path.open("r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                records.append(json.loads(line))
    n_docs = len(records)
    if n_docs == 0:
        raise ValueError(f"Empty catalog JSONL: {index_path}")

    clusters, term_to_clusters = load_lexicon(lexicon_path)

    doc_bags: list[dict[str, float]] = []
    df_counter: Counter[str] = Counter()
    clu_docs: dict[str, list[int]] = defaultdict(list)
    for doc_i, rec in enumerate(records):
        bag = build_doc_term_weights(rec, clusters, term_to_clusters)
        doc_bags.append(bag)
        for term in bag:
            df_counter[term] += 1
            if term.startswith("__clu_"):
                clu_docs[term[6:]].append(doc_i)

    max_df = max(2, int(n_docs * 0.85))
    cluster_terms = sorted(t for t, df in df_counter.items() if t.startswith("__clu_") and df >= 1)
    regular_terms = [
        (t, df)
        for t, df in df_counter.items()
        if not t.startswith("__clu_") and 2 <= df <= max_df
    ]
    # Deterministic ranking: prioritize informative mid/high-DF terms, break ties lexicographically
    regular_terms.sort(key=lambda kv: (-kv[1], kv[0]))
    keep_regular = max(0, max_vocab - len(cluster_terms))
    vocab_list = cluster_terms + [t for t, _ in regular_terms[:keep_regular]]
    vocab_map = {t: i for i, t in enumerate(vocab_list)}
    vocab_size = len(vocab_list)

    df_arr = np.array([df_counter[t] for t in vocab_list], dtype=np.float64)
    idf = (np.log((1.0 + n_docs) / (1.0 + df_arr)) + 1.0).astype(np.float32)

    rows: list[int] = []
    cols: list[int] = []
    vals: list[float] = []
    for doc_i, bag in enumerate(doc_bags):
        row_items: list[tuple[int, float]] = []
        norm_sq = 0.0
        for term, w in bag.items():
            tid = vocab_map.get(term)
            if tid is None:
                continue
            v = math.log1p(w) * float(idf[tid])
            row_items.append((tid, v))
            norm_sq += v * v
        if norm_sq <= 0.0:
            continue
        inv_norm = 1.0 / math.sqrt(norm_sq)
        for tid, v in row_items:
            rows.append(doc_i)
            cols.append(tid)
            vals.append(v * inv_norm)

    X = sparse.csr_matrix(
        (np.asarray(vals, dtype=np.float32), (np.asarray(rows, dtype=np.int32), np.asarray(cols, dtype=np.int32))),
        shape=(n_docs, vocab_size),
        dtype=np.float32,
    )

    k = min(dim, max(2, min(n_docs, vocab_size) - 2))
    v0 = np.linspace(0.5, 1.5, min(X.shape), dtype=np.float32)
    u, s, vt = svds(X, k=k, v0=v0, tol=1e-4)

    # Sort singular components descending & fix sign ambiguity deterministically
    order = np.argsort(s)[::-1]
    u = u[:, order]
    s = s[order]
    vt = vt[order, :]

    for j in range(k):
        pivot = int(np.argmax(np.abs(u[:, j])))
        if u[pivot, j] < 0.0:
            u[:, j] *= -1.0
            vt[j, :] *= -1.0

    # Document vectors in LSA space (U * S), row-L2-normalized -> float16
    doc_emb = (u * s[None, :]).astype(np.float32)
    norms = np.linalg.norm(doc_emb, axis=1, keepdims=True)
    norms = np.where(norms > 1e-8, norms, 1.0)
    doc_vecs = (doc_emb / norms).astype(np.float16)

    # Query projection matrix V = Vt.T (V x k) -> float16
    term_proj = vt.T.astype(np.float16)

    asset_ids = np.asarray([str(r.get("asset_id") or "") for r in records], dtype=np.str_)
    vocab_arr = np.asarray(vocab_list, dtype=np.str_)

    clu_names_sorted = sorted(clu_docs.keys())
    clu_indptr = [0]
    clu_doc_flat: list[int] = []
    for cname in clu_names_sorted:
        dlist = clu_docs[cname]
        clu_doc_flat.extend(dlist)
        clu_indptr.append(len(clu_doc_flat))

    meta = {
        "schema_version": "1.0",
        "generated_at_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "dim": int(k),
        "n_docs": int(n_docs),
        "vocab_size": int(vocab_size),
        "cluster_count": int(len(clusters)),
        "source_index": index_path.name,
    }

    out_path.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(
        out_path,
        doc_vecs=doc_vecs,
        term_proj=term_proj,
        idf=idf,
        vocab=vocab_arr,
        asset_ids=asset_ids,
        singular_values=s.astype(np.float32),
        cluster_names=np.asarray(clu_names_sorted, dtype=np.str_),
        cluster_indptr=np.asarray(clu_indptr, dtype=np.int32),
        cluster_doc_ids=np.asarray(clu_doc_flat, dtype=np.int32),
        meta_json=np.asarray(json.dumps(meta, ensure_ascii=False)),
    )

    elapsed = round(time.perf_counter() - t0, 3)
    size_bytes = out_path.stat().st_size
    return {
        "status": "ok",
        "n_docs": n_docs,
        "vocab_size": vocab_size,
        "dim": k,
        "clusters_loaded": len(clusters),
        "nnz": int(X.nnz),
        "out_path": str(out_path),
        "size_bytes": size_bytes,
        "size_mb": round(size_bytes / (1024 * 1024), 3),
        "build_sec": elapsed,
    }


def main(argv: list[str] | None = None) -> int:
    root_default = default_vault_root()
    parser = argparse.ArgumentParser(description="Build deterministic 128-dim SVD semantic search index (.npz)")
    parser.add_argument("--root", default=str(root_default), help="Vault root directory")
    parser.add_argument("--index", default=None, help="Input ai_catalog_index.jsonl path")
    parser.add_argument("--lexicon", default=None, help="Path to ai_synonym_and_concept_lexicon.json")
    parser.add_argument("--out", default=None, help="Output .npz path (default: <root>/ai_semantic_index.npz)")
    parser.add_argument("--dim", type=int, default=128, help="SVD embedding dimension (default: 128)")
    parser.add_argument("--max-vocab", type=int, default=9500, help="Max vocabulary size (default: 9500)")
    args = parser.parse_args(argv)

    root = Path(args.root).resolve()
    index_path = Path(args.index).resolve() if args.index else (root / "ai_catalog_index.jsonl")
    lexicon_path = (
        Path(args.lexicon).resolve()
        if args.lexicon
        else (root / "26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库" / "ai_synonym_and_concept_lexicon.json")
    )
    out_path = Path(args.out).resolve() if args.out else (root / "ai_semantic_index.npz")

    report = build_semantic_index(
        index_path=index_path,
        lexicon_path=lexicon_path,
        out_path=out_path,
        dim=args.dim,
        max_vocab=args.max_vocab,
    )
    print(json.dumps(report, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

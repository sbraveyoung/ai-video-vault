#!/usr/bin/env python3
"""Hybrid fast AI Asset Retriever for ai_catalog_index.jsonl (+ optional 128-dim SVD .npz).

Supports both CLI invocation and Python module import (`AssetRetriever`, `search_assets`).
Scans the root catalog JSONL in <25ms, filters by category/role/aspect/mood/scene/genre/
duration/BPM/alpha/luma/color_temp/exclude_tags/people/vocals, fuses exact lexical,
bilingual synonym-graph expansion, and optional 128-dim SVD dense cosine similarity via
Reciprocal Rank Fusion (RRF), and optionally hydrates sibling `.meta.json` (`--with-meta`).
"""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import time
from collections import defaultdict
from pathlib import Path
from typing import Any

try:
    import numpy as np
except ImportError:  # pragma: no cover - graceful stdlib fallback
    np = None  # type: ignore[assignment]

TOKEN_RE = re.compile(r"[a-z0-9_+#.:/-]+|[\u4e00-\u9fff]+", re.IGNORECASE)
CJK_RE = re.compile(r"^[\u4e00-\u9fff]+$")
CAMEL_RE = re.compile(r"([a-z0-9])([A-Z])")
LATIN_SPLIT_RE = re.compile(r"[a-z0-9+#]+")
CJK_RUN_RE = re.compile(r"[\u4e00-\u9fff]+")
ASPECT_DIM_RE = re.compile(r"(\d+)\s*[x×]\s*(\d+)")
ROOM_ANGLE_NUM_RE = re.compile(r"(?:^|[^a-z0-9])(?:a|angle[_-]?)(\d+)(?:[^0-9]|$)", re.IGNORECASE)
ROOM_ANGLE_ROLE_ORDER: tuple[tuple[str, int], ...] = (
    ("establishing", 1),
    ("master", 1),
    ("wide", 1),
    ("medium", 2),
    ("mid", 2),
    ("side", 2),
    ("reverse", 3),
    ("counter", 3),
    ("ots", 3),
    ("detail", 4),
    ("close", 4),
    ("insert", 4),
    ("macro", 4),
)

SVD_STOPWORDS = {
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


def _default_repo_root() -> Path:
    env_root = os.environ.get("AI_VIDEO_VAULT_ROOT")
    if env_root:
        return Path(env_root).resolve()
    here = Path(__file__).resolve()
    if (here.parent / "ai_catalog_index.jsonl").exists():
        return here.parent
    return here.parent.parent


def _parse_bool(val: str | bool) -> bool:
    if isinstance(val, bool):
        return val
    low = str(val).strip().lower()
    if low in {"1", "true", "yes", "y", "on"}:
        return True
    if low in {"0", "false", "no", "n", "off"}:
        return False
    raise argparse.ArgumentTypeError(f"Invalid boolean value: {val}")


def _split_csv(values: list[str] | str | None) -> list[str]:
    if not values:
        return []
    if isinstance(values, str):
        values = [values]
    out: list[str] = []
    for item in values:
        for part in str(item).split(","):
            p = part.strip().lower()
            if p:
                out.append(p)
    return out


def _tokenize_query(text: str) -> list[str]:
    if not text:
        return []
    camel_expanded = CAMEL_RE.sub(r"\1 \2", text)
    tokens: list[str] = []
    for raw in TOKEN_RE.findall(camel_expanded.lower()):
        if CJK_RE.match(raw):
            tokens.append(raw)
            if len(raw) >= 2:
                for i in range(len(raw) - 1):
                    tokens.append(raw[i : i + 2])
            elif len(raw) == 1:
                tokens.append(raw)
        else:
            tokens.append(raw)
    seen: set[str] = set()
    uniq: list[str] = []
    for tok in tokens:
        if tok not in seen:
            seen.add(tok)
            uniq.append(tok)
    return uniq


def _tokenize_for_svd(text: str) -> list[str]:
    if not text:
        return []
    expanded = CAMEL_RE.sub(r"\1 \2", text)
    low = expanded.lower()
    out: list[str] = []
    for tok in LATIN_SPLIT_RE.findall(low):
        if len(tok) < 2 or tok in SVD_STOPWORDS or tok.isdigit():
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


def _parse_bpm_spec(bpm_spec: str | float | int | None, tolerance: float) -> tuple[float, float] | None:
    if bpm_spec is None or bpm_spec == "":
        return None
    if isinstance(bpm_spec, (int, float)):
        v = float(bpm_spec)
        return (v - tolerance, v + tolerance)
    s = str(bpm_spec).strip()
    if "-" in s and not s.startswith("-"):
        parts = s.split("-", 1)
        return (float(parts[0]), float(parts[1]))
    v = float(s)
    return (v - tolerance, v + tolerance)


def _norm_aspect(aspect: str | None) -> str | None:
    if not aspect:
        return None
    raw = aspect.strip().lower()
    mapping = {
        "9:16": "9:16",
        "9x16": "9:16",
        "vertical": "9:16",
        "portrait": "9:16",
        "1080:1920": "9:16",
        "1080x1920": "9:16",
        "16:9": "16:9",
        "16x9": "16:9",
        "horizontal": "16:9",
        "landscape": "16:9",
        "wide": "16:9",
        "1920:1080": "16:9",
        "1920x1080": "16:9",
        "1:1": "1:1",
        "1x1": "1:1",
        "square": "1:1",
        "3:4": "3:4",
        "3x4": "3:4",
        "1080:1440": "3:4",
        "1080x1440": "3:4",
        "xhs": "3:4",
        "xiaohongshu": "3:4",
        "4:5": "4:5",
        "4x5": "4:5",
        "1080:1350": "4:5",
        "1080x1350": "4:5",
    }
    if raw in mapping:
        return mapping[raw]
    s = ASPECT_DIM_RE.sub(r"\1:\2", raw)
    return mapping.get(s, s)


def _room_angle_order(rec: dict[str, Any]) -> int:
    """Return numeric angle sort key so room-pack shots sort cleanly a1 -> a2 -> a3 -> a4."""
    for field in (
        str(rec.get("camera_angle_role") or ""),
        Path(str(rec.get("relative_path") or "")).stem,
        str(rec.get("asset_id") or ""),
    ):
        if not field:
            continue
        m = ROOM_ANGLE_NUM_RE.search(field)
        if m:
            return int(m.group(1))
    role_l = str(rec.get("camera_angle_role") or "").lower()
    for kw, rank in ROOM_ANGLE_ROLE_ORDER:
        if kw in role_l:
            return rank
    return 999


def _norm_color_temps(color_temp: str | list[str] | None) -> set[str]:
    if not color_temp:
        return set()
    mapping = {
        "warm": "warm",
        "暖": "warm",
        "偏暖": "warm",
        "暖色": "warm",
        "暖调": "warm",
        "cool": "cool",
        "cold": "cool",
        "冷": "cool",
        "偏冷": "cool",
        "冷色": "cool",
        "冷调": "cool",
        "neutral": "neutral",
        "中性": "neutral",
        "中性色": "neutral",
    }
    out: set[str] = set()
    for part in _split_csv(color_temp):
        out.add(mapping.get(part, part))
    return out


class AssetRetriever:
    """In-memory hybrid lexical + synonym + 128-dim SVD retriever over ai_catalog_index.jsonl."""

    def __init__(
        self,
        index_path: str | Path | None = None,
        repo_root: str | Path | None = None,
        semantic_index_path: str | Path | None = None,
        lexicon_path: str | Path | None = None,
    ) -> None:
        self.repo_root = Path(repo_root).resolve() if repo_root else _default_repo_root()
        self.index_path = Path(index_path).resolve() if index_path else (self.repo_root / "ai_catalog_index.jsonl")
        self.semantic_index_path = (
            Path(semantic_index_path).resolve()
            if semantic_index_path
            else (self.repo_root / "ai_semantic_index.npz")
        )
        default_lex = Path(__file__).resolve().parent / "ai_synonym_and_concept_lexicon.json"
        if not default_lex.is_file():
            default_lex = (
                self.repo_root
                / "26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库"
                / "ai_synonym_and_concept_lexicon.json"
            )
        self.lexicon_path = Path(lexicon_path).resolve() if lexicon_path else default_lex

        self._records: list[dict[str, Any]] = []
        self._search_blobs: list[tuple[str, str, str]] = []
        self._full_blobs: list[str] = []
        self._exclude_blobs: list[str] = []
        self._avoid_tags_lower: list[list[str]] = []

        self._clusters: list[tuple[str, list[str]]] = []
        self._term_to_clusters: dict[str, list[int]] = {}

        self._sem_ready: bool = False
        self._doc_vecs: Any = None
        self._term_proj: Any = None
        self._idf: Any = None
        self._vocab_map: dict[str, int] = {}
        self._cluster_doc_map: dict[str, list[int]] = {}

        self._load()
        self._load_lexicon()
        self._load_semantic_index()

    def _load(self) -> None:
        if not self.index_path.exists():
            raise FileNotFoundError(f"Catalog index not found: {self.index_path}")
        records: list[dict[str, Any]] = []
        blobs: list[tuple[str, str, str]] = []
        full_blobs: list[str] = []
        excl_blobs: list[str] = []
        avoid_lists: list[list[str]] = []
        loads = json.loads
        with self.index_path.open("r", encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                rec = loads(line)
                records.append(rec)
                raw_hi = (
                    f"{rec.get('asset_id','')} {rec.get('relative_path','')} "
                    f"{rec.get('narrative_role','')} {rec.get('asset_type','')} "
                    f"{rec.get('room_pack_id','')} {rec.get('camera_angle_role','')}"
                )
                camel_hi = CAMEL_RE.sub(r"\1 \2", raw_hi)
                hi = f"{raw_hi} {camel_hi}".lower()
                mood_l = rec.get("mood_tags") or []
                scene_l = rec.get("scene_tags") or []
                genre_l = rec.get("genre_fit") or []
                tags = " ".join(str(x) for x in (mood_l + scene_l + genre_l)).lower()
                summ_zh = str(rec.get("summary_zh") or "")
                summ_en = str(rec.get("summary_en") or "")
                summ = f"{summ_zh} {summ_en} {rec.get('subcategory','')}".lower()
                blobs.append((hi, tags, summ))
                full_blobs.append(f"{hi}\n{tags}\n{summ}")

                av_tags = [str(x).strip().lower() for x in (rec.get("avoid_tags") or []) if str(x).strip()]
                avoid_lists.append(av_tags)
                av_zh = str(rec.get("avoid_when_zh") or "")
                excl_str = (
                    f"{' '.join(av_tags)} {av_zh} "
                    f"{' '.join(str(x) for x in mood_l)} "
                    f"{' '.join(str(x) for x in scene_l)} {summ_zh}"
                ).lower()
                excl_blobs.append(excl_str)
        self._records = records
        self._search_blobs = blobs
        self._full_blobs = full_blobs
        self._exclude_blobs = excl_blobs
        self._avoid_tags_lower = avoid_lists

    def _load_lexicon(self) -> None:
        if not self.lexicon_path.is_file():
            return
        try:
            data = json.loads(self.lexicon_path.read_text(encoding="utf-8"))
        except Exception:
            return
        clusters: list[tuple[str, list[str]]] = []
        t2c: dict[str, list[int]] = defaultdict(list)
        for item in data.get("clusters") or []:
            cid = str(item.get("id") or "").strip()
            terms = [str(t).strip().lower() for t in (item.get("terms") or []) if str(t).strip()]
            if not cid or not terms:
                continue
            idx = len(clusters)
            clusters.append((cid, terms))
            for t in terms:
                if idx not in t2c[t]:
                    t2c[t].append(idx)
        self._clusters = clusters
        self._term_to_clusters = dict(t2c)

    def _load_semantic_index(self) -> None:
        if np is None or not self.semantic_index_path.is_file() or not self._records:
            return
        try:
            with np.load(self.semantic_index_path, allow_pickle=False) as npz:
                raw_doc_vecs = np.asarray(npz["doc_vecs"], dtype=np.float32)
                term_proj = np.asarray(npz["term_proj"], dtype=np.float32)
                idf = np.asarray(npz["idf"], dtype=np.float32)
                vocab = [str(x) for x in npz["vocab"].tolist()]
                sem_ids = [str(x) for x in npz["asset_ids"].tolist()] if "asset_ids" in npz.files else None
                raw_clu_names = (
                    [str(x) for x in npz["cluster_names"].tolist()]
                    if "cluster_names" in npz.files
                    else None
                )
                raw_clu_indptr = np.asarray(npz["cluster_indptr"], dtype=np.int32) if "cluster_indptr" in npz.files else None
                raw_clu_docs = np.asarray(npz["cluster_doc_ids"], dtype=np.int32) if "cluster_doc_ids" in npz.files else None
        except Exception:
            return

        n_rec = len(self._records)
        if raw_doc_vecs.ndim != 2 or term_proj.ndim != 2 or raw_doc_vecs.shape[1] != term_proj.shape[1]:
            return

        row_remap: dict[int, int] | None = None
        if raw_doc_vecs.shape[0] == n_rec and (
            sem_ids is None
            or (
                len(sem_ids) == n_rec
                and sem_ids[0] == str(self._records[0].get("asset_id") or "")
                and sem_ids[-1] == str(self._records[-1].get("asset_id") or "")
            )
        ):
            doc_vecs = raw_doc_vecs
        elif sem_ids is not None and len(sem_ids) == raw_doc_vecs.shape[0]:
            id_to_row = {aid: i for i, aid in enumerate(sem_ids)}
            aligned = np.zeros((n_rec, raw_doc_vecs.shape[1]), dtype=np.float32)
            row_remap = {}
            matched = 0
            for idx, rec in enumerate(self._records):
                row = id_to_row.get(str(rec.get("asset_id") or ""))
                if row is not None:
                    aligned[idx] = raw_doc_vecs[row]
                    row_remap[row] = idx
                    matched += 1
            if matched == 0:
                return
            doc_vecs = aligned
        else:
            return

        clu_map: dict[str, list[int]] = {}
        if raw_clu_names is not None and raw_clu_indptr is not None and raw_clu_docs is not None:
            for ci, cname in enumerate(raw_clu_names):
                s0 = int(raw_clu_indptr[ci])
                s1 = int(raw_clu_indptr[ci + 1])
                raw_slice = raw_clu_docs[s0:s1].tolist()
                if row_remap is None:
                    clu_map[cname] = raw_slice
                else:
                    remapped = [row_remap[r] for r in raw_slice if r in row_remap]
                    if remapped:
                        clu_map[cname] = remapped

        self._doc_vecs = doc_vecs
        self._term_proj = term_proj
        self._idf = idf
        self._vocab_map = {t: i for i, t in enumerate(vocab)}
        self._cluster_doc_map = clu_map
        self._sem_ready = True

    @property
    def total_assets(self) -> int:
        return len(self._records)

    @property
    def semantic_ready(self) -> bool:
        return self._sem_ready

    def load_full_meta(self, record: dict[str, Any]) -> dict[str, Any] | None:
        meta_rel = record.get("meta_path") or f"{record.get('relative_path', '')}.meta.json"
        meta_abs = self.repo_root / meta_rel
        if not meta_abs.exists():
            return None
        with meta_abs.open("r", encoding="utf-8") as fh:
            return json.load(fh)

    def _expand_query_synonyms(
        self,
        q_raw: str,
        q_tokens: list[str],
    ) -> tuple[list[str], list[str]]:
        if not self._term_to_clusters:
            return [], []
        probes: list[str] = []
        if q_raw:
            probes.append(q_raw)
        probes.extend(q_tokens)
        for run in CJK_RUN_RE.findall(q_raw):
            n = len(run)
            if 2 <= n <= 4:
                probes.append(run)
            if n >= 3:
                for i in range(n - 2):
                    probes.append(run[i : i + 3])
            if n >= 4:
                for i in range(n - 3):
                    probes.append(run[i : i + 4])

        matched_cids: list[int] = []
        seen_cids: set[int] = set()
        for p in probes:
            for cid in self._term_to_clusters.get(p, ()):
                if cid not in seen_cids:
                    seen_cids.add(cid)
                    matched_cids.append(cid)

        q_tok_set = set(q_tokens)
        if q_raw:
            q_tok_set.add(q_raw)
        syn_terms: list[str] = []
        seen_syn: set[str] = set()
        cluster_names: list[str] = []
        for cid in matched_cids:
            cname, terms = self._clusters[cid]
            cluster_names.append(cname)
            for t in terms:
                if len(t) < 2 or t in q_tok_set or t in seen_syn:
                    continue
                seen_syn.add(t)
                syn_terms.append(t)
        return syn_terms, cluster_names

    def _project_query_vec(
        self,
        q_raw: str,
        cluster_names: list[str],
        syn_terms: list[str],
    ) -> Any:
        if not self._sem_ready or np is None:
            return None
        weights: dict[str, float] = defaultdict(float)
        for tok in _tokenize_for_svd(q_raw):
            weights[tok] += 2.2
        for cname in cluster_names:
            weights[f"__clu_{cname}"] += 1.6
        for st in syn_terms:
            weights[st] += 0.35

        tids: list[int] = []
        tvals: list[float] = []
        vmap = self._vocab_map
        idf = self._idf
        for tok, w in weights.items():
            tid = vmap.get(tok)
            if tid is not None:
                tids.append(tid)
                tvals.append(math.log1p(w) * float(idf[tid]))
        if not tids:
            return None
        w_arr = np.asarray(tvals, dtype=np.float32)
        q_vec = w_arr @ self._term_proj[np.asarray(tids, dtype=np.int32)]
        norm = float(np.linalg.norm(q_vec))
        if norm <= 1e-8:
            return None
        return q_vec / norm

    def search(
        self,
        *,
        category: str | None = None,
        role: str | None = None,
        aspect: str | None = None,
        mood: list[str] | str | None = None,
        scene: list[str] | str | None = None,
        genre: list[str] | str | None = None,
        compositing_mode: str | None = None,
        min_dur: float | None = None,
        max_dur: float | None = None,
        bpm: str | float | int | None = None,
        bpm_tolerance: float = 12.0,
        has_alpha: bool | None = None,
        no_people: bool = True,
        no_vocals: bool = True,
        exclude_tags: list[str] | str | None = None,
        luma_min: float | None = None,
        luma_max: float | None = None,
        match_luma: float | None = None,
        luma_tolerance: float = 35.0,
        color_temp: str | list[str] | None = None,
        room_pack: str | None = None,
        semantic: bool = True,
        query: str | None = None,
        top_k: int = 10,
        with_meta: bool = False,
    ) -> dict[str, Any]:
        t0 = time.perf_counter()

        cats = _split_csv(category)
        roles = _split_csv(role)
        want_aspect = _norm_aspect(aspect)
        moods = _split_csv(mood)
        scenes = _split_csv(scene)
        genres = _split_csv(genre)
        modes = _split_csv(compositing_mode)
        excl_terms = _split_csv(exclude_tags)
        want_ctemps = _norm_color_temps(color_temp)
        room_packs = _split_csv(room_pack)
        bpm_range = _parse_bpm_spec(bpm, bpm_tolerance)
        q_raw = (query or "").strip().lower()
        q_tokens = _tokenize_query(query or "")

        cand_indices: list[int] = []
        base_scores: list[float] = []
        room_match_tier: dict[int, int] = {}

        for idx, rec in enumerate(self._records):
            if no_people and rec.get("contains_people"):
                continue
            if no_vocals and rec.get("contains_vocals"):
                continue

            if cats:
                cat_l = str(rec.get("category") or "").lower()
                rel_l = str(rec.get("relative_path") or "").lower()
                if not any(cat_l.startswith(c) or rel_l.startswith(c) or c in cat_l for c in cats):
                    continue

            if roles:
                role_l = str(rec.get("narrative_role") or "").lower()
                if not any(r == role_l or r in role_l for r in roles):
                    continue

            if want_aspect:
                rec_ar = _norm_aspect(rec.get("aspect_ratio"))
                if rec_ar != want_aspect:
                    continue

            if room_packs:
                rp_id = str(rec.get("room_pack_id") or "").strip().lower()
                if not rp_id:
                    continue
                if any(p == rp_id for p in room_packs):
                    room_match_tier[idx] = 0
                elif any(rp_id.startswith(p) for p in room_packs):
                    room_match_tier[idx] = 1
                elif any(f"_{p}" in rp_id for p in room_packs):
                    room_match_tier[idx] = 2
                else:
                    continue

            if modes:
                m_l = str(rec.get("compositing_mode") or "").lower()
                if not any(m == m_l or m in m_l for m in modes):
                    continue

            if has_alpha is not None and bool(rec.get("has_alpha")) != has_alpha:
                continue

            if excl_terms:
                eb = self._exclude_blobs[idx]
                if any(ex in eb for ex in excl_terms):
                    continue

            if want_ctemps:
                rec_ct = str(rec.get("color_temp") or "").lower()
                if rec_ct not in want_ctemps:
                    continue

            rec_luma = rec.get("mean_luma")
            luma_bonus = 0.0
            if luma_min is not None:
                if rec_luma is None or float(rec_luma) < luma_min:
                    continue
            if luma_max is not None:
                if rec_luma is None or float(rec_luma) > luma_max:
                    continue
            if match_luma is not None:
                if rec_luma is None:
                    continue
                diff = abs(float(rec_luma) - float(match_luma))
                if diff > luma_tolerance:
                    continue
                luma_bonus = max(0.0, 2.5 * (1.0 - diff / max(float(luma_tolerance), 1.0)))

            dur = rec.get("duration_sec")
            if min_dur is not None:
                if dur is None or float(dur) < min_dur:
                    continue
            if max_dur is not None:
                if dur is None or float(dur) > max_dur:
                    continue

            rec_bpm = rec.get("bpm")
            bpm_bonus = 0.0
            if bpm_range is not None:
                if rec_bpm is None:
                    continue
                bval = float(rec_bpm)
                if not (bpm_range[0] <= bval <= bpm_range[1]):
                    continue
                mid = 0.5 * (bpm_range[0] + bpm_range[1])
                bpm_bonus = max(0.0, 2.0 - abs(bval - mid) * 0.1)

            score = 1.0 + bpm_bonus + luma_bonus

            if moods:
                rm = [str(x).lower() for x in (rec.get("mood_tags") or [])]
                hits = sum(1 for m in moods if any(m in x for x in rm))
                if hits == 0:
                    continue
                score += hits * 4.0

            if scenes:
                rs = [str(x).lower() for x in (rec.get("scene_tags") or [])]
                hits = sum(1 for s in scenes if any(s in x for x in rs))
                if hits == 0:
                    continue
                score += hits * 4.0

            if genres:
                rg = [str(x).lower() for x in (rec.get("genre_fit") or [])]
                hits = sum(1 for g in genres if any(g in x for x in rg))
                if hits == 0:
                    continue
                score += hits * 3.5

            cand_indices.append(idx)
            base_scores.append(score)

        scored: list[tuple[float, int]] = []
        if not q_tokens:
            for idx, bscore in zip(cand_indices, base_scores):
                rec = self._records[idx]
                s = bscore
                if rec.get("visual_cut_peak_sec") is not None:
                    s += 0.15
                if rec.get("sync_peak_sec") is not None:
                    s += 0.10
                if rec.get("loopable"):
                    s += 0.05
                scored.append((s, idx))
        elif cand_indices:
            syn_terms: list[str] = []
            cluster_names: list[str] = []
            if semantic:
                syn_terms, cluster_names = self._expand_query_synonyms(q_raw, q_tokens)

            dense_sims: Any = None
            if semantic and self._sem_ready and np is not None:
                q_vec = self._project_query_vec(q_raw, cluster_names, syn_terms)
                if q_vec is not None:
                    cand_arr = np.asarray(cand_indices, dtype=np.int32)
                    dense_sims = self._doc_vecs[cand_arr] @ q_vec

            # O(1) synonym-cluster posting lookup when cluster CSR table is loaded
            clu_hit_counts: dict[int, int] = {}
            if semantic and cluster_names and self._cluster_doc_map:
                for cname in cluster_names:
                    for did in self._cluster_doc_map.get(cname, ()):
                        clu_hit_counts[did] = clu_hit_counts.get(did, 0) + 1

            syn_fallback_rx: re.Pattern[str] | None = None
            if semantic and syn_terms and not self._cluster_doc_map and len(cand_indices) > 400:
                syn_fallback_rx = re.compile("|".join(re.escape(s) for s in syn_terms[:28]))

            # Stage 1: fast pass collecting exact lexical, cluster-hit, and dense-hit survivors
            # Tuple: (idx, bscore, lex_score, clu_hits, dcos)
            stage1: list[tuple[int, float, float, int, float]] = []
            full_blobs = self._full_blobs
            search_blobs = self._search_blobs
            avoid_tags_all = self._avoid_tags_lower
            has_clu_index = bool(self._cluster_doc_map)
            # Minimal gate tokens: omit long CJK runs already covered by their 2-char bigrams
            gate_tokens = [
                t for t in q_tokens
                if not (CJK_RE.match(t) and len(t) > 2)
            ] or q_tokens

            for pos, (idx, bscore) in enumerate(zip(cand_indices, base_scores)):
                fb = full_blobs[idx]
                has_lex = False
                for tok in gate_tokens:
                    if tok in fb:
                        has_lex = True
                        break

                clu_hits = clu_hit_counts.get(idx, 0) if has_clu_index else 0
                dcos = float(dense_sims[pos]) if dense_sims is not None else 0.0

                if has_clu_index:
                    if not has_lex and clu_hits == 0 and not (semantic and dense_sims is not None and dcos >= 0.24):
                        continue
                elif syn_fallback_rx is not None:
                    if not has_lex and (syn_fallback_rx.search(fb) is None) and not (semantic and dense_sims is not None and dcos >= 0.24):
                        continue

                lex_score = 0.0
                if has_lex:
                    hi, tags, summ = search_blobs[idx]
                    if q_raw and len(q_raw) >= 2 and q_raw in fb:
                        if q_raw in hi:
                            lex_score += 8.0
                        if q_raw in tags:
                            lex_score += 6.0
                        if q_raw in summ:
                            lex_score += 5.0
                    for tok in q_tokens:
                        if tok not in fb:
                            continue
                        if tok in hi:
                            lex_score += 3.0
                        if tok in tags:
                            lex_score += 2.5
                        if tok in summ:
                            lex_score += 1.5

                stage1.append((idx, bscore, lex_score, clu_hits, dcos))

            # Stage 2: fine-grained synonym scoring on top candidates for <15ms latency
            detail_limit = max(80, min(300, top_k * 8))
            detail_syn_ids: set[int] = set()
            if semantic and syn_terms and stage1:
                if len(stage1) <= detail_limit:
                    detail_syn_ids = {row[0] for row in stage1}
                else:
                    ranked_s1 = sorted(
                        stage1,
                        key=lambda r: (-(r[2] + r[3] * 2.5 + max(0.0, r[4]) * 4.5), r[0]),
                    )
                    detail_syn_ids = {row[0] for row in ranked_s1[:detail_limit]}

            # Tuple: (idx, bscore, lex_syn_score, dense_cos, avoid_penalty)
            q_cands: list[tuple[int, float, float, float, float]] = []
            q_avoid_probes = [t for t in gate_tokens if len(t) >= 2]
            syn_terms_capped = syn_terms[:30]

            for idx, bscore, lex_score, clu_hits, dcos in stage1:
                syn_score = 0.0
                if semantic and syn_terms_capped:
                    if idx in detail_syn_ids:
                        fb = full_blobs[idx]
                        hi, tags, summ = search_blobs[idx]
                        for st in syn_terms_capped:
                            if st not in fb:
                                continue
                            if st in hi:
                                syn_score += 1.1
                            if st in tags:
                                syn_score += 0.95
                            if st in summ:
                                syn_score += 0.55
                            if syn_score >= 6.5:
                                syn_score = 6.5
                                break
                    elif clu_hits > 0:
                        syn_score = min(4.0, clu_hits * 2.0)

                lex_syn = lex_score + syn_score
                if lex_syn <= 0.0 and not (semantic and dense_sims is not None and dcos >= 0.24):
                    continue

                avoid_pen = 0.0
                av_list = avoid_tags_all[idx]
                if av_list:
                    av_hits = 0
                    for atag in av_list:
                        if (q_raw and atag in q_raw) or any(pt in atag or atag in pt for pt in q_avoid_probes):
                            av_hits += 1
                    if av_hits:
                        avoid_pen = min(7.0, av_hits * 3.5)

                q_cands.append((idx, bscore, lex_syn, dcos, avoid_pen))

            # Reciprocal Rank Fusion over lexical+synonym rank and dense semantic rank
            lex_rank_map: dict[int, int] = {}
            sem_rank_map: dict[int, int] = {}
            if q_cands:
                lex_sorted = sorted(
                    (c for c in q_cands if c[2] > 0.0),
                    key=lambda c: (-c[2], c[0]),
                )
                for rank_i, c in enumerate(lex_sorted, start=1):
                    lex_rank_map[c[0]] = rank_i
                if dense_sims is not None:
                    sem_sorted = sorted(
                        (c for c in q_cands if c[3] >= 0.18),
                        key=lambda c: (-c[3], c[0]),
                    )
                    for rank_i, c in enumerate(sem_sorted, start=1):
                        sem_rank_map[c[0]] = rank_i

            for idx, bscore, lex_syn, dcos, avoid_pen in q_cands:
                rec = self._records[idx]
                rrf = 0.0
                rl = lex_rank_map.get(idx)
                if rl is not None:
                    rrf += 16.0 / (25.0 + rl)
                rs = sem_rank_map.get(idx)
                if rs is not None:
                    rrf += 12.0 / (25.0 + rs)
                dense_bonus = max(0.0, dcos) * 4.5 if (semantic and dense_sims is not None) else 0.0
                s = bscore + lex_syn + dense_bonus + rrf - avoid_pen
                if rec.get("visual_cut_peak_sec") is not None:
                    s += 0.15
                if rec.get("sync_peak_sec") is not None:
                    s += 0.10
                if rec.get("loopable"):
                    s += 0.05
                scored.append((s, idx))

        if room_packs:
            scored.sort(
                key=lambda item: (
                    room_match_tier.get(item[1], 2),
                    str(self._records[item[1]].get("room_pack_id") or "").lower(),
                    _room_angle_order(self._records[item[1]]),
                    -item[0],
                    self._records[item[1]].get("relative_path", ""),
                )
            )
        else:
            scored.sort(key=lambda item: (-item[0], self._records[item[1]].get("relative_path", "")))
        total_matches = len(scored)
        chosen = scored[: max(0, top_k)]

        results: list[dict[str, Any]] = []
        for score, idx in chosen:
            item = dict(self._records[idx])
            item["match_score"] = round(score, 3)
            if with_meta:
                full_meta = self.load_full_meta(item)
                if full_meta is not None:
                    item["full_meta"] = full_meta
            results.append(item)

        elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        return {
            "query_ms": elapsed_ms,
            "catalog_size": len(self._records),
            "total_matches": total_matches,
            "returned": len(results),
            "results": results,
        }


_DEFAULT_RETRIEVER: AssetRetriever | None = None


def search_assets(**kwargs: Any) -> dict[str, Any]:
    """Convenience module-level search function with cached index."""
    global _DEFAULT_RETRIEVER
    index_path = kwargs.pop("index_path", None)
    repo_root = kwargs.pop("repo_root", None)
    semantic_index_path = kwargs.pop("semantic_index_path", None)
    lexicon_path = kwargs.pop("lexicon_path", None)
    if index_path or repo_root or semantic_index_path or lexicon_path:
        return AssetRetriever(
            index_path=index_path,
            repo_root=repo_root,
            semantic_index_path=semantic_index_path,
            lexicon_path=lexicon_path,
        ).search(**kwargs)
    if _DEFAULT_RETRIEVER is None:
        _DEFAULT_RETRIEVER = AssetRetriever()
    return _DEFAULT_RETRIEVER.search(**kwargs)


def build_arg_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Fast hybrid CLI retriever over ai_catalog_index.jsonl")
    p.add_argument("--index", default=None, help="Path to ai_catalog_index.jsonl")
    p.add_argument("--semantic-index", default=None, help="Optional path to ai_semantic_index.npz")
    p.add_argument("--lexicon", default=None, help="Optional path to ai_synonym_and_concept_lexicon.json")
    p.add_argument("--category", default=None, help="Category prefix/number/substring (comma-separated)")
    p.add_argument("--role", default=None, help="Narrative role filter (comma-separated)")
    p.add_argument("--aspect", default=None, help="Aspect ratio filter (9:16, 16:9, 3:4, 4:5, 1:1, xhs)")
    p.add_argument(
        "--room-pack",
        default=None,
        help="Multi-angle room_pack_id filter (exact/prefix/substring; sorts a1 -> a2 -> a3 -> a4)",
    )
    p.add_argument("--mood", action="append", default=None, help="Mood tag filter (repeatable or CSV)")
    p.add_argument("--scene", action="append", default=None, help="Scene tag filter (repeatable or CSV)")
    p.add_argument("--genre", action="append", default=None, help="Genre fit filter (repeatable or CSV)")
    p.add_argument("--compositing-mode", default=None, help="Compositing mode filter")
    p.add_argument("--min-dur", type=float, default=None, help="Minimum duration in seconds")
    p.add_argument("--max-dur", type=float, default=None, help="Maximum duration in seconds")
    p.add_argument("--bpm", default=None, help="Target BPM (e.g. 120) or range (e.g. 110-130)")
    p.add_argument("--bpm-tol", type=float, default=12.0, help="BPM tolerance when single BPM given")
    p.add_argument("--has-alpha", nargs="?", const=True, default=None, type=_parse_bool, help="Filter alpha channel")
    p.add_argument("--no-people", nargs="?", const=True, default=True, type=_parse_bool, help="Exclude people (default: True)")
    p.add_argument("--no-vocals", nargs="?", const=True, default=True, type=_parse_bool, help="Exclude vocals (default: True)")
    p.add_argument("--allow-people", action="store_true", help="Shorthand for --no-people false")
    p.add_argument("--allow-vocals", action="store_true", help="Shorthand for --no-vocals false")
    p.add_argument("--exclude-tag", action="append", default=None, help="Hard-exclude assets matching tag (repeatable/CSV)")
    p.add_argument("--luma-min", type=float, default=None, help="Minimum mean_luma (0..255)")
    p.add_argument("--luma-max", type=float, default=None, help="Maximum mean_luma (0..255)")
    p.add_argument("--match-luma", type=float, default=None, help="Target mean_luma (0..255) within tolerance")
    p.add_argument("--luma-tol", type=float, default=35.0, help="Luma match tolerance around --match-luma (default: 35.0)")
    p.add_argument("--color-temp", default=None, help="Filter by color temperature: warm|cool|neutral (CSV allowed)")
    p.add_argument("--no-semantic", action="store_true", help="Disable synonym expansion and 128-dim SVD semantic fusion")
    p.add_argument("--query", default=None, help="Free-text Chinese/English search query")
    p.add_argument("--top-k", type=int, default=10, help="Maximum ranked results to return (default: 10)")
    p.add_argument("--with-meta", action="store_true", help="Hydrate full sibling .meta.json per result")
    p.add_argument("--compact", action="store_true", help="Print compact single-line JSON")
    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser()
    args = parser.parse_args(argv)
    no_people = False if args.allow_people else bool(args.no_people)
    no_vocals = False if args.allow_vocals else bool(args.no_vocals)

    retriever = AssetRetriever(
        index_path=args.index,
        semantic_index_path=args.semantic_index,
        lexicon_path=args.lexicon,
    )
    payload = retriever.search(
        category=args.category,
        role=args.role,
        aspect=args.aspect,
        mood=args.mood,
        scene=args.scene,
        genre=args.genre,
        compositing_mode=args.compositing_mode,
        min_dur=args.min_dur,
        max_dur=args.max_dur,
        bpm=args.bpm,
        bpm_tolerance=args.bpm_tol,
        has_alpha=args.has_alpha,
        no_people=no_people,
        no_vocals=no_vocals,
        exclude_tags=args.exclude_tag,
        luma_min=args.luma_min,
        luma_max=args.luma_max,
        match_luma=args.match_luma,
        luma_tolerance=args.luma_tol,
        color_temp=args.color_temp,
        room_pack=args.room_pack,
        semantic=not args.no_semantic,
        query=args.query,
        top_k=args.top_k,
        with_meta=args.with_meta,
    )
    if args.compact:
        print(json.dumps(payload, ensure_ascii=False, separators=(",", ":")))
    else:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

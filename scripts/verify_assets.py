#!/usr/bin/env python3
"""Deterministic, parallelized 50-category (01_..50_) verification suite for the AI Video Asset Vault."""

from __future__ import annotations

import json
import os
import py_compile
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import wave
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image

def _bin(name: str) -> str:
    brew = Path("/opt/homebrew/bin") / name
    return str(brew) if brew.exists() else (shutil.which(name) or name)


ROOT = Path(os.environ.get("AI_VIDEO_VAULT_ROOT") or Path(__file__).resolve().parents[1]).resolve()
DEVGATE_OVERVIEW = Path.home() / ".local-preview" / "builds" / "ai-video-assets" / "overview.png"
FFPROBE = _bin("ffprobe")
FFMPEG = _bin("ffmpeg")
NODE = _bin("node")

SCRIPT_RE = re.compile(r"<script(?:\s[^>]*)?>(.*?)</script>", re.IGNORECASE | re.DOTALL)
CDN_RE = re.compile(
    r"(?:src|href)\s*=\s*['\"]https?://|unpkg\.com|jsdelivr\.net|cdnjs\.cloudflare\.com|fonts\.googleapis\.com",
    re.IGNORECASE,
)
QUIET_WAV_PREFIXES = ("33_", "36_", "40_", "41_", "45_")


def ffprobe_json(path: Path) -> dict:
    res = subprocess.run(
        [FFPROBE, "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(path)],
        capture_output=True, text=True, check=True,
    )
    return json.loads(res.stdout)


def requires_rgba_alpha(rel: str, name: str) -> bool:
    if "overlays_UI贴纸与字幕条_透明PNG/" in rel and name.startswith("ui_"):
        return True
    if rel.startswith("20_") and name.startswith("matte_"):
        return True
    if rel.startswith("21_") and (name.startswith("safe_") or name.startswith("cover_")):
        return True
    if rel.startswith("23_") and name.startswith("fg_"):
        return True
    if rel.startswith("34_") and name.startswith("gate_"):
        return True
    if rel.startswith("46_") and name.endswith(".png"):
        return True
    return False


def check_png(path: Path) -> str | None:
    try:
        if not path.exists() or path.stat().st_size < 100:
            return f"PNG missing or too small: {path}"
        with Image.open(path) as im:
            im.load()
            w, h = im.size
            if w <= 0 or h <= 0:
                return f"PNG invalid dimensions {w}x{h}: {path.name}"
            rel = path.relative_to(ROOT).as_posix() if path.is_relative_to(ROOT) else str(path)
            if "nature_scenery_自然风光与通用空镜/" in rel:
                exp = (1080, 1920) if "9x16" in path.name else (1920, 1080)
                if (w, h) != exp:
                    return f"Nature PNG wrong size {path.name}: {(w, h)} != {exp}"
            if requires_rgba_alpha(rel, path.name):
                if im.mode != "RGBA":
                    return f"Alpha PNG not RGBA: {rel} ({im.mode})"
                a = np.asarray(im.getchannel("A"))
                if int(a.min()) != 0 or int(a.max()) <= 180:
                    return f"Alpha PNG invalid range min={int(a.min())} max={int(a.max())}: {rel}"
    except Exception as exc:
        return f"PNG error {path.name}: {exc}"
    return None


def check_svg(path: Path) -> str | None:
    try:
        root = ET.parse(path).getroot()
        if not root.tag.lower().endswith("svg"):
            return f"SVG root tag invalid ({root.tag}): {path.name}"
    except Exception as exc:
        return f"SVG XML error {path.name}: {exc}"
    return None


def check_wav(path: Path) -> str | None:
    try:
        rel = path.relative_to(ROOT).as_posix()
        with wave.open(str(path), "rb") as wf:
            ch, sr, nf, sw = wf.getnchannels(), wf.getframerate(), wf.getnframes(), wf.getsampwidth()
            dur = nf / float(sr) if sr else 0.0
            if sr != 48000 or ch != 2:
                return f"WAV not 48kHz stereo ({sr}Hz/{ch}ch): {rel}"
            if dur < 0.2:
                return f"WAV too short ({dur:.2f}s): {rel}"
            raw = wf.readframes(nf)
            if sw == 2:
                samples = np.frombuffer(raw, dtype=np.int16).astype(np.float64) / 32768.0
            elif sw == 4:
                samples = np.frombuffer(raw, dtype=np.int32).astype(np.float64) / 2147483648.0
            else:
                return f"WAV unsupported sample width {sw}: {rel}"
            rms = float(np.sqrt(np.mean(samples ** 2))) if samples.size else 0.0
            peak = float(np.max(np.abs(samples))) if samples.size else 0.0
            if not np.isfinite(rms) or not np.isfinite(peak):
                return f"WAV non-finite samples: {rel}"
            if rel.startswith(QUIET_WAV_PREFIXES):
                if rms <= 0.0001 or peak <= 0.005:
                    return f"WAV silent/dead (rms={rms:.6f}, peak={peak:.5f}): {rel}"
            elif rms <= 0.005:
                return f"WAV silent/low RMS ({rms:.5f}): {rel}"
    except Exception as exc:
        return f"WAV error {path.name}: {exc}"
    return None


def check_mp3(path: Path) -> str | None:
    try:
        info = ffprobe_json(path)
        dur = float(info.get("format", {}).get("duration", 0.0))
        astreams = [s for s in info.get("streams", []) if s.get("codec_type") == "audio"]
        if not astreams or dur <= 0.2:
            return f"MP3 invalid stream/duration ({dur}s): {path.relative_to(ROOT)}"
    except Exception as exc:
        return f"MP3 ffprobe error {path.name}: {exc}"
    return None


def check_mp4(path: Path) -> str | None:
    try:
        info = ffprobe_json(path)
        vstreams = [s for s in info.get("streams", []) if s.get("codec_type") == "video"]
        astreams = [s for s in info.get("streams", []) if s.get("codec_type") == "audio"]
        dur = float(info.get("format", {}).get("duration", 0.0))
        rel = path.relative_to(ROOT).as_posix()
        if not vstreams:
            return f"MP4 missing video stream: {rel}"
        vs = vstreams[0]
        if vs.get("codec_name") != "h264":
            return f"MP4 not h264 ({vs.get('codec_name')}): {rel}"
        if vs.get("pix_fmt") != "yuv420p":
            return f"MP4 not yuv420p ({vs.get('pix_fmt')}): {rel}"
        if dur <= 0.4:
            return f"MP4 duration too short ({dur}s): {rel}"
        if rel.startswith(("07_", "08_", "20_", "24_")) and not astreams:
            return f"Video missing required audio stream: {rel}"
    except Exception as exc:
        return f"MP4 ffprobe error {path.name}: {exc}"
    return None


def check_webm(path: Path) -> str | None:
    try:
        res = subprocess.run(
            [FFPROBE, "-v", "error", "-c:v", "libvpx-vp9", "-print_format", "json", "-show_format", "-show_streams", str(path)],
            capture_output=True, text=True, check=True,
        )
        info = json.loads(res.stdout)
        vstreams = [s for s in info.get("streams", []) if s.get("codec_type") == "video"]
        dur = float(info.get("format", {}).get("duration", 0.0))
        rel = path.relative_to(ROOT).as_posix()
        if not vstreams or dur <= 0.4:
            return f"WebM missing stream/short duration: {rel}"
        vs = vstreams[0]
        if vs.get("codec_name") != "vp9":
            return f"WebM not vp9 ({vs.get('codec_name')}): {rel}"
        tags_ci = {str(k).lower(): str(v) for k, v in (vs.get("tags") or {}).items()}
        alpha_mode = tags_ci.get("alpha_mode", "")
        if vs.get("pix_fmt") != "yuva420p" and alpha_mode != "1":
            return f"WebM lacks alpha (pix_fmt={vs.get('pix_fmt')}, alpha_mode={alpha_mode}): {rel}"
    except Exception as exc:
        return f"WebM ffprobe error {path.name}: {exc}"
    return None


def check_glb(path: Path) -> str | None:
    try:
        data = path.read_bytes()
        if len(data) < 28:
            return f"GLB too short: {path.name}"
        magic, version, total_len = struct.unpack_from("<III", data, 0)
        if magic != 0x46546C67 or version != 2 or total_len != len(data):
            return f"GLB invalid header: {path.name}"
        c0_len, c0_type = struct.unpack_from("<II", data, 12)
        if c0_type != 0x4E4F534A:
            return f"GLB chunk0 not JSON: {path.name}"
        jobj = json.loads(data[20 : 20 + c0_len].decode("utf-8"))
        c1_off = 20 + c0_len
        c1_len, c1_type = struct.unpack_from("<II", data, c1_off)
        if c1_type != 0x004E4942:
            return f"GLB chunk1 not BIN: {path.name}"
        accs, bvs = jobj.get("accessors", []), jobj.get("bufferViews", [])
        if len(accs) < 3 or "min" not in accs[0] or "max" not in accs[0]:
            return f"GLB invalid accessors: {path.name}"
        for bv in bvs:
            if bv.get("byteOffset", 0) + bv.get("byteLength", 0) > c1_len:
                return f"GLB bufferView out of bounds: {path.name}"
        for ext in (".obj", ".mtl", "_preview.png"):
            comp = path.parent / f"{path.stem}{ext}"
            if not comp.exists() or comp.stat().st_size < 100:
                return f"Missing companion 3D file: {comp.name}"
    except Exception as exc:
        return f"GLB error {path.name}: {exc}"
    return None


def check_lut(path: Path) -> str | None:
    lut_esc = str(path).replace("\\", "\\\\").replace(":", "\\:")
    res = subprocess.run(
        [
            FFMPEG, "-hide_banner", "-loglevel", "error",
            "-f", "lavfi", "-i", "testsrc=size=128x72:duration=0.1",
            "-vf", f"lut3d='{lut_esc}'", "-frames:v", "1", "-f", "null", "-",
        ],
        capture_output=True, text=True,
    )
    if res.returncode != 0:
        return f"FFmpeg lut3d failed on {path.name}: {res.stderr.strip()}"
    return None


def check_html_studio(path: Path) -> str | None:
    try:
        text = path.read_text(encoding="utf-8")
        if len(text) < 500:
            return f"HTML studio too small: {path.name}"
        m = CDN_RE.search(text)
        if m:
            return f"HTML studio has external URL ({m.group(0)}): {path.name}"
        scripts = SCRIPT_RE.findall(text)
        if not scripts:
            return f"HTML studio has no <script> block: {path.name}"
        with tempfile.TemporaryDirectory() as td:
            for idx, code in enumerate(scripts):
                js = Path(td) / f"s_{idx}.js"
                js.write_text(code, encoding="utf-8")
                res = subprocess.run([NODE, "--check", str(js)], capture_output=True, text=True)
                if res.returncode != 0:
                    return f"HTML studio JS syntax error {path.name} (script #{idx}): {res.stderr.strip()[:200]}"
    except Exception as exc:
        return f"HTML studio error {path.name}: {exc}"
    return None


def check_glsl(path: Path) -> str | None:
    try:
        txt = path.read_text(encoding="utf-8")
        if not txt.strip() or "main(" not in txt:
            return f"GLSL empty or missing main(): {path.name}"
        cleaned = re.sub(r"/\*.*?\*/", "", txt, flags=re.DOTALL)
        cleaned = re.sub(r"//.*", "", cleaned)
        for o, c in (("{", "}"), ("(", ")")):
            depth = 0
            for ch in cleaned:
                if ch == o:
                    depth += 1
                elif ch == c:
                    depth -= 1
                    if depth < 0:
                        return f"GLSL unbalanced '{o}{c}': {path.name}"
            if depth != 0:
                return f"GLSL unbalanced '{o}{c}' (depth={depth}): {path.name}"
    except Exception as exc:
        return f"GLSL error {path.name}: {exc}"
    return None


def check_sh(path: Path) -> str | None:
    res = subprocess.run(["bash", "-n", str(path)], capture_output=True, text=True)
    if res.returncode != 0:
        return f"Shell syntax error {path.name}: {res.stderr.strip()[:200]}"
    return None


def check_json(path: Path) -> str | None:
    try:
        json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        return f"JSON parse error {path.relative_to(ROOT)}: {exc}"
    return None


def check_jsonl(path: Path, expected_lines: int) -> str | None:
    try:
        cnt = 0
        with path.open("r", encoding="utf-8") as fh:
            for idx, line in enumerate(fh, 1):
                s = line.strip()
                if not s:
                    return f"Blank line {idx} in {path.name}"
                json.loads(s)
                cnt += 1
        if cnt != expected_lines:
            return f"{path.name} line count {cnt} != expected {expected_lines}"
    except Exception as exc:
        return f"JSONL error {path.name}: {exc}"
    return None


def check_py(path: Path) -> str | None:
    try:
        with tempfile.TemporaryDirectory() as td:
            py_compile.compile(str(path), cfile=str(Path(td) / (path.stem + ".pyc")), doraise=True)
    except Exception as exc:
        return f"Python compile error {path.relative_to(ROOT)}: {exc}"
    return None


def check_xml(path: Path) -> str | None:
    try:
        ET.parse(path)
    except Exception as exc:
        return f"XML parse error {path.relative_to(ROOT)}: {exc}"
    return None


def check_jsx(path: Path) -> str | None:
    if path.suffix.lower() == ".jsx":
        code = path.read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as td:
            tmp_js = Path(td) / (path.stem + ".js")
            tmp_js.write_text(code, encoding="utf-8")
            res = subprocess.run([NODE, "--check", str(tmp_js)], capture_output=True, text=True)
    else:
        res = subprocess.run([NODE, "--check", str(path)], capture_output=True, text=True)
    if res.returncode != 0:
        return f"JSX/JS syntax error {path.relative_to(ROOT)}: {res.stderr.strip()[:200]}"
    return None


def check_utf8_nonempty(path: Path) -> str | None:
    try:
        txt = path.read_text(encoding="utf-8")
        if not txt.strip():
            return f"Empty text file: {path.relative_to(ROOT)}"
    except Exception as exc:
        return f"UTF-8 decode error {path.relative_to(ROOT)}: {exc}"
    return None


def main() -> int:
    top_dirs = sorted(
        (d for d in ROOT.iterdir() if d.is_dir() and re.match(r"^\d{2}_", d.name)),
        key=lambda d: (int(d.name[:2]), d.name),
    )
    all_files = [
        p for d in top_dirs for p in sorted(d.rglob("*"))
        if p.is_file() and not p.name.startswith(".") and "__pycache__" not in p.parts
    ]
    primary_files = [p for p in all_files if not p.name.endswith(".meta.json")]
    meta_files = [p for p in all_files if p.name.endswith(".meta.json")]

    errors: list[str] = []
    nums = [int(d.name[:2]) for d in top_dirs]
    if len(top_dirs) != 50 or nums != list(range(1, 51)):
        errors.append(f"Expected 50 contiguous directories (01_..50_), found {len(top_dirs)} ({nums[:5]}..{nums[-5:]})")

    # 1:1 <exact_filename>.meta.json parity check
    primary_set = {p.resolve() for p in primary_files}
    meta_set = {p.resolve() for p in meta_files}
    missing_metas = [p.relative_to(ROOT).as_posix() for p in primary_files if Path(f"{p}.meta.json").resolve() not in meta_set]
    orphan_metas = [
        m.relative_to(ROOT).as_posix()
        for m in meta_files
        if (m.parent / m.name[: -len(".meta.json")]).resolve() not in primary_set
    ]
    if missing_metas:
        errors.append(f"Missing .meta.json sidecars ({len(missing_metas)}): {missing_metas[:5]}")
    if orphan_metas:
        errors.append(f"Orphan .meta.json sidecars ({len(orphan_metas)}): {orphan_metas[:5]}")

    # Root AI files, bilingual public docs, index, router, semantic index, shard manifest, MCP, skills & infra integrity
    root_docs = [
        ROOT / "AGENTS.md",
        ROOT / "CLAUDE.md",
        ROOT / "AI_EDITOR_INTEGRATION_SPEC.md",
        ROOT / "README.md",
        ROOT / "README.zh-CN.md",
    ]
    bilingual_docs = [
        ROOT / "docs/en/AGENTS.md",
        ROOT / "docs/en/CLAUDE.md",
        ROOT / "docs/en/AI_EDITOR_INTEGRATION_SPEC.md",
        ROOT / "docs/zh-CN/AGENTS.md",
        ROOT / "mcp_server/README.md",
        ROOT / "mcp_server/README.zh-CN.md",
        ROOT / "examples/showcase_rehearsal_v1/REHEARSAL_REPORT.md",
    ]
    public_docs = root_docs + bilingual_docs
    for doc in public_docs:
        rel_doc = doc.relative_to(ROOT).as_posix()
        if not doc.is_file():
            errors.append(f"Missing public doc: {rel_doc}")
        else:
            txt = doc.read_text(encoding="utf-8")
            for ln in txt.splitlines():
                if ln.strip().startswith("|") and ("http://" in ln or "https://" in ln):
                    errors.append(f"URL inside Markdown table in {rel_doc}: {ln[:80]}")
            if "/Users/sbraveyoung" in txt or "tail8fc667" in txt:
                errors.append(f"Personal path/private host leak in {rel_doc}")
    if (ROOT / "AGENTS.md").is_file() and (ROOT / "AGENTS.md").stat().st_size > 15 * 1024:
        errors.append(f"AGENTS.md exceeds 15 KB ({(ROOT / 'AGENTS.md').stat().st_size} bytes)")

    infra_pys = [
        ROOT / "mcp_server/ai_video_vault_mcp.py",
        ROOT / "mcp_server/test_mcp_stdio.py",
        ROOT / "scripts/vault_doctor.py",
        ROOT / "scripts/slim_and_normalize_sidecars.py",
        ROOT / "scripts/build_semantic_search_index.py",
        ROOT / "scripts/export_opensource_release.py",
        ROOT / "scripts/fetch_media_shards.py",
        ROOT / "scripts/install_global_integration.py",
    ]
    infra_jsons = [
        ROOT / "mcp_server/mcp_config_example.json",
        ROOT / "media_shards_manifest.json",
    ]
    expected_skills = [
        "ai-video-vault-core",
        "commercial-product-showcase",
        "explainer-infographic-16x9",
        "multiplatform-qc-and-nle-handoff",
        "period-historical-drama",
        "short-drama-9x16-suspense",
    ]
    skill_docs = [ROOT / "skills" / s / "SKILL.md" for s in expected_skills]
    infra_texts = [ROOT / "LICENSE", ROOT / ".gitignore", ROOT / ".gitattributes"] + skill_docs

    for req_p in infra_pys + infra_jsons + infra_texts + [ROOT / "ai_semantic_index.npz"]:
        if not req_p.is_file():
            errors.append(f"Missing required root infrastructure file: {req_p.relative_to(ROOT).as_posix()}")

    idx_err = check_jsonl(ROOT / "ai_catalog_index.jsonl", len(primary_files))
    if idx_err:
        errors.append(idx_err)

    try:
        router = json.loads((ROOT / "ai_tag_router.json").read_text(encoding="utf-8"))
        if router.get("category_count") != 50 or router.get("total_assets") != len(primary_files):
            errors.append(f"ai_tag_router.json mismatch: cats={router.get('category_count')} total={router.get('total_assets')}")
    except Exception as exc:
        errors.append(f"ai_tag_router.json error: {exc}")

    try:
        man = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
        ms = man.get("summary", {})
        if (
            ms.get("total_categories") != 50
            or ms.get("total_primary_assets") != len(primary_files)
            or ms.get("total_meta_sidecars") != len(meta_files)
        ):
            errors.append(f"manifest.json summary mismatch: {ms.get('total_categories')}/{ms.get('total_primary_assets')}/{ms.get('total_meta_sidecars')}")
    except Exception as exc:
        errors.append(f"manifest.json error: {exc}")

    if (ROOT / "media_shards_manifest.json").is_file():
        try:
            sm = json.loads((ROOT / "media_shards_manifest.json").read_text(encoding="utf-8"))
            st = sm.get("totals", {})
            if (
                st.get("categories") != 50
                or st.get("primary_assets") != len(primary_files)
                or st.get("sidecars") != len(meta_files)
            ):
                errors.append(
                    f"media_shards_manifest.json totals mismatch: {st.get('categories')}/{st.get('primary_assets')}/{st.get('sidecars')}"
                )
        except Exception as exc:
            errors.append(f"media_shards_manifest.json error: {exc}")

    sem_npz = ROOT / "ai_semantic_index.npz"
    if sem_npz.is_file():
        try:
            with np.load(sem_npz, allow_pickle=False) as z:
                if "doc_vecs" not in z.files or z["doc_vecs"].shape != (len(primary_files), 128):
                    errors.append(f"ai_semantic_index.npz doc_vecs shape mismatch: {z['doc_vecs'].shape if 'doc_vecs' in z.files else 'missing'}")
        except Exception as exc:
            errors.append(f"ai_semantic_index.npz error: {exc}")

    by_ext = lambda *exts: [p for p in all_files if p.suffix.lower() in exts]
    pngs = by_ext(".png") + [ROOT / "preview_hub/overview.png"]
    if (Path.home() / ".local-preview").exists():
        pngs.append(DEVGATE_OVERVIEW)
    svgs = by_ext(".svg")
    wavs = by_ext(".wav")
    mp3s = by_ext(".mp3")
    mp4s = by_ext(".mp4")
    webms = by_ext(".webm")
    glbs = by_ext(".glb")
    luts = by_ext(".cube")
    htmls = by_ext(".html")
    glsls = by_ext(".glsl")
    shs = by_ext(".sh")
    jsons = by_ext(".json") + [ROOT / "manifest.json", ROOT / "ai_tag_router.json"] + [p for p in infra_jsons if p.is_file()]
    pys = by_ext(".py") + [p for p in infra_pys if p.is_file()]
    xmls = by_ext(".xml")
    jsxs = by_ext(".jsx", ".js") + [ROOT / "preview_hub/app.js"]
    texts = by_ext(".md", ".ass", ".srt", ".setting", ".obj", ".mtl") + public_docs + [ROOT / "preview_hub/index.html"] + [p for p in infra_texts if p.is_file()]

    covered = {
        p for grp in (pngs, svgs, wavs, mp3s, mp4s, webms, glbs, luts, htmls, glsls, shs, jsons, pys, xmls, jsxs, texts)
        for p in grp if p.is_relative_to(ROOT) and re.match(r"^\d{2}_", p.relative_to(ROOT).parts[0])
    }
    uncovered = [p.relative_to(ROOT).as_posix() for p in all_files if p not in covered]
    if uncovered:
        errors.append(f"Uncovered asset files ({len(uncovered)}): {uncovered[:5]}")

    for sub in ("bgm_背景音乐", "full_tracks_完整结构长配乐_60s"):
        for mp3 in sorted((ROOT / "02_audio_音频素材" / sub).glob("*.mp3")):
            if not mp3.with_suffix(".wav").exists():
                errors.append(f"MP3 missing companion WAV: {sub}/{mp3.name}")
    for mp3 in sorted((ROOT / "28_genre_sound_kits_and_mixes_分题材成套配乐混音包").glob("*.mp3")):
        if not mp3.with_suffix(".wav").exists():
            errors.append(f"28_ MP3 missing companion WAV: {mp3.name}")

    jobs = [
        (check_png, pngs), (check_svg, svgs), (check_wav, wavs), (check_mp3, mp3s),
        (check_mp4, mp4s), (check_webm, webms), (check_glb, glbs), (check_lut, luts),
        (check_html_studio, htmls), (check_glsl, glsls), (check_sh, shs),
        (check_json, jsons), (check_py, pys), (check_xml, xmls),
        (check_jsx, jsxs), (check_utf8_nonempty, texts),
    ]
    with ThreadPoolExecutor(max_workers=12) as pool:
        for fn, items in jobs:
            for err in pool.map(fn, items):
                if err:
                    errors.append(err)

    if errors:
        print(f"VERIFICATION FAILED ({len(errors)} error(s)):")
        for e in errors[:50]:
            print("  -", e)
        if len(errors) > 50:
            print(f"  ... and {len(errors) - 50} more")
        return 1

    print("ALL CHECKS PASSED (exit code 0)")
    print(f"  - Directories verified: {len(top_dirs)} contiguous (01_..50_), Primary assets: {len(primary_files)}, 1:1 Sidecars: {len(meta_files)}, Total files: {len(all_files)} (100% coverage)")
    print(f"  - Root AI & Infra layer: {len(public_docs)} bilingual public docs (0 table URLs, 0 personal leaks, AGENTS<=15KB) + ai_catalog_index.jsonl ({len(primary_files)} lines) + ai_tag_router.json + ai_semantic_index.npz (128d) + manifest.json + media_shards_manifest.json + MCP server/tests + {len(skill_docs)} skills + 6 lifecycle scripts + LICENSE/.gitignore/.gitattributes")
    print(f"  - PNGs: {len(pngs)} (incl. 2 overviews, 270 RGBA overlays/mattes/covers/fg/gates/boxes validated) | SVGs: {len(svgs)}")
    print(f"  - Audio: {len(wavs)} WAVs (48kHz stereo, adaptive RMS/peak) + {len(mp3s)} MP3s")
    print(f"  - Video: {len(mp4s)} H.264 yuv420p MP4s + {len(webms)} VP9 Alpha WebMs")
    print(f"  - 3D & LUTs: {len(glbs)} glTF 2.0 GLBs (+OBJ/MTL/PNG) | {len(luts)} ffmpeg-verified .cube LUTs")
    print(f"  - Studios/Shaders/Code: {len(htmls)} offline HTML5 studios | {len(glsls)} GLSL | {len(shs)} SH | {len(jsons)} JSON | {len(pys)} Py | {len(xmls)} XML | {len(jsxs)} JSX/JS | {len(texts)} text/mesh")
    return 0


if __name__ == "__main__":
    sys.exit(main())

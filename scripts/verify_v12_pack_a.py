#!/usr/bin/env python3
"""Independent Verification Suite for Phase 3 Complementary Pack A (@shader-pack):
1) 25_glsl_shaders_and_ffmpeg_filters_着色器与FFmpeg特效预设库/:
   - 30 GLSL ES 3.00 fragment shaders (shader_01..shader_30.glsl) + SHADER_USAGE_GUIDE.md
   - 20 executable macOS FFmpeg filtergraph recipes (ffmpeg_01..ffmpeg_20.sh) via bash -n + ffmpeg_recipes_catalog.json via json.loads
2) 17_html5_webgl_motion_templates_交互式动态视觉模板/:
   - 24 new zero-CDN interactive studios (studio_49..studio_72.html -> 72 total) via UTF-8, zero-CDN regex, /opt/homebrew/bin/node --check
3) 14_vector_svg_and_icons_矢量装饰与图标组件/:
   - 60 new SVGs (svg_141..svg_200.svg -> Milestone 200 SVGs) via xml.etree.ElementTree.parse
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
NODE = "/opt/homebrew/bin/node"
DIR_25 = ROOT / "25_glsl_shaders_and_ffmpeg_filters_着色器与FFmpeg特效预设库"
DIR_17 = ROOT / "17_html5_webgl_motion_templates_交互式动态视觉模板"
DIR_14 = ROOT / "14_vector_svg_and_icons_矢量装饰与图标组件"


def verify_glsl() -> tuple[int, list[str]]:
    errs: list[str] = []
    shaders = sorted(DIR_25.glob("shader_*.glsl"))
    if len(shaders) != 30:
        errs.append(f"25_ GLSL: expected 30 shaders, found {len(shaders)}")
    for idx in range(1, 31):
        matches = sorted(DIR_25.glob(f"shader_{idx:02d}_*.glsl"))
        if len(matches) != 1:
            errs.append(f"25_ GLSL: expected 1 file for shader_{idx:02d}, found {len(matches)}")
            continue
        p = matches[0]
        src = p.read_text(encoding="utf-8")
        for req in ("#version 300 es", "precision highp float;", "uniform float u_time;", "uniform vec2  u_resolution;", "uniform sampler2D u_tex0;", "uniform float u_intensity;", "out vec4 fragColor;", "void main()"):
            if req not in src:
                errs.append(f"{p.name}: missing `{req}`")
        for bad in ("gl_FragColor", "texture2D(", "varying "):
            if bad in src:
                errs.append(f"{p.name}: deprecated GLSL 1.00 token `{bad}`")
        if src.count("{") != src.count("}") or src.count("(") != src.count(")"):
            errs.append(f"{p.name}: unbalanced braces or parens")
    guide = DIR_25 / "SHADER_USAGE_GUIDE.md"
    if not guide.exists():
        errs.append("25_: missing SHADER_USAGE_GUIDE.md")
    else:
        gtxt = guide.read_text(encoding="utf-8")
        for p in shaders:
            if p.name not in gtxt:
                errs.append(f"SHADER_USAGE_GUIDE.md missing reference to {p.name}")
    return len(shaders), errs


def verify_ffmpeg() -> tuple[int, list[str]]:
    errs: list[str] = []
    scripts = sorted(DIR_25.glob("ffmpeg_*.sh"))
    if len(scripts) != 20:
        errs.append(f"25_ FFmpeg: expected 20 scripts, found {len(scripts)}")
    for idx in range(1, 21):
        matches = sorted(DIR_25.glob(f"ffmpeg_{idx:02d}_*.sh"))
        if len(matches) != 1:
            errs.append(f"25_ FFmpeg: expected 1 file for ffmpeg_{idx:02d}, found {len(matches)}")
            continue
        p = matches[0]
        raw = p.read_text(encoding="utf-8")
        if "/opt/homebrew/bin/ffmpeg" not in raw:
            errs.append(f"{p.name}: missing /opt/homebrew/bin/ffmpeg path")
        if not os.access(p, os.X_OK):
            errs.append(f"{p.name}: not executable")
        res = subprocess.run(["bash", "-n", str(p)], capture_output=True, text=True)
        if res.returncode != 0:
            errs.append(f"{p.name}: bash -n failed: {res.stderr.strip()}")
    cat_p = DIR_25 / "ffmpeg_recipes_catalog.json"
    if not cat_p.exists():
        errs.append("25_: missing ffmpeg_recipes_catalog.json")
    else:
        data = json.loads(cat_p.read_text(encoding="utf-8"))
        if data.get("total_recipes") != 20 or len(data.get("recipes", [])) != 20:
            errs.append(f"ffmpeg_recipes_catalog.json: bad count {data.get('total_recipes')}")
        for rec in data.get("recipes", []):
            if not (DIR_25 / rec["script_file"]).exists():
                errs.append(f"catalog broken script_file: {rec['script_file']}")
    return len(scripts), errs


def verify_studios() -> tuple[int, int, list[str]]:
    errs: list[str] = []
    all_html = sorted(DIR_17.glob("*.html"))
    if len(all_html) != 72:
        errs.append(f"17_: expected 72 total HTML studios, found {len(all_html)}")
    ok_new = 0
    for idx in range(49, 73):
        matches = sorted(DIR_17.glob(f"studio_{idx}_*.html"))
        if len(matches) != 1:
            errs.append(f"17_: expected 1 file for studio_{idx}, found {len(matches)}")
            continue
        p = matches[0]
        raw = p.read_text(encoding="utf-8")
        if len(raw.encode("utf-8")) < 10000:
            errs.append(f"{p.name}: unexpectedly small ({len(raw.encode('utf-8'))} B)")
        cleaned = raw.replace("http://www.w3.org/2000/svg", "")
        if re.search(r"https?://", cleaned, flags=re.I):
            errs.append(f"{p.name}: contains external URL")
        blocks = re.findall(r"<script\b[^>]*>(.*?)</script>", raw, flags=re.S | re.I)
        if not blocks:
            errs.append(f"{p.name}: no <script> block")
        for bi, js in enumerate(blocks):
            with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8", delete=True) as tf:
                tf.write(js)
                tf.flush()
                proc = subprocess.run([NODE, "--check", tf.name], capture_output=True, text=True)
                if proc.returncode != 0:
                    errs.append(f"{p.name} script#{bi}: node --check failed: {proc.stderr.strip()[:260]}")
        ok_new += 1
    return ok_new, len(all_html), errs


def verify_svgs() -> tuple[int, int, list[str]]:
    errs: list[str] = []
    all_svgs = sorted(DIR_14.glob("*.svg"))
    if len(all_svgs) != 200:
        errs.append(f"14_: expected 200 total SVGs, found {len(all_svgs)}")
    ok_new = 0
    for idx in range(141, 201):
        matches = sorted(DIR_14.glob(f"svg_{idx}_*.svg"))
        if len(matches) != 1:
            errs.append(f"14_: expected 1 file for svg_{idx}, found {len(matches)}")
            continue
        p = matches[0]
        try:
            tree = ET.parse(p)
            root = tree.getroot()
            if not root.tag.endswith("svg") or not root.attrib.get("viewBox"):
                errs.append(f"{p.name}: invalid root tag or missing viewBox")
        except Exception as exc:
            errs.append(f"{p.name}: XML parse error: {exc}")
        ok_new += 1
    return ok_new, len(all_svgs), errs


def main() -> None:
    g_cnt, g_errs = verify_glsl()
    f_cnt, f_errs = verify_ffmpeg()
    s_new, s_tot, s_errs = verify_studios()
    v_new, v_tot, v_errs = verify_svgs()
    all_errs = g_errs + f_errs + s_errs + v_errs
    print(f"[1] 25_ GLSL shaders: {g_cnt}/30 (errors: {len(g_errs)})")
    print(f"[2] 25_ FFmpeg recipes: {f_cnt}/20 + catalog JSON (errors: {len(f_errs)})")
    print(f"[3] 17_ New Studios 49..72: {s_new}/24 | Total in 17_: {s_tot}/72 (errors: {len(s_errs)})")
    print(f"[4] 14_ New SVGs 141..200: {v_new}/60 | Total in 14_: {v_tot}/200 (errors: {len(v_errs)})")
    if all_errs:
        print("ERRORS:")
        for e in all_errs:
            print(" -", e)
        sys.exit(1)
    print("ALL PHASE 3 COMPLEMENTARY PACK A VERIFICATIONS PASSED 100%!")


if __name__ == "__main__":
    main()

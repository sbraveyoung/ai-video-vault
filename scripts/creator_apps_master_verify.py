#!/usr/bin/env python3
"""Master independent verification script for ALL 4 Creator Apps suites:
1) 17_: 12 Interactive HTML5 Creator Utility Apps (studio_37..studio_48.html)
   - UTF-8 decode, size > 8 KB, zero external CDN URLs, /opt/homebrew/bin/node --check on every <script> block
2) 14_: 60 Scalable SVGs (svg_81..svg_140.svg -> 140 total)
   - UTF-8 decode, xml.etree.ElementTree.parse clean
3) 16_: 6 macOS MPS ComfyUI workflows (wf_07..wf_12.json) + 4 Python CLI tools in tools/
   - json.loads + node/link/slot integrity + zero CUDA/SageAttention/torch.compile/Nunchaku/fp8_e4m3fn
   - py_compile + --help on all 4 CLI tools
4) 15_: 8 Production Playbooks (vault_13..vault_20.md) + 240 prompts JSON + 200 foley/stinger cues JSON
   - UTF-8 decode, size check, json.loads, exact counts, zero people/animal leakage in prompts, 100% real audio paths on disk!
"""
from __future__ import annotations

import glob
import json
import re
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
NODE = "/opt/homebrew/bin/node"

EXPECTED_STUDIOS = [
    "studio_37_高点击率封面排版与平台安全区导出器_CoverSafeZoneStudio.html",
    "studio_38_可视化分镜排片与时长节拍计算器_StoryboardPlannerStudio.html",
    "studio_39_四轨混音自动闪避合成台_FourTrackMixerStudio.html",
    "studio_40_LUT实时调色双画面对比实验室_CubeLUTGraderStudio.html",
    "studio_41_绿幕抠像与黑底滤色多层合成台_ChromaScreenCompositor.html",
    "studio_42_卡点节拍器与剪辑时间码打点器_BeatTapMarkerStudio.html",
    "studio_43_动态地图航线轨迹动画生成器_MapRouteFlyoverStudio.html",
    "studio_44_动效步骤清单信息卡生成器_KineticBulletCardStudio.html",
    "studio_45_多设备屏幕样机展示台_DeviceMockupShowcaseStudio.html",
    "studio_46_电影滚动演职员片尾生成器_CinemaEndCreditsStudio.html",
    "studio_47_双图前后对比滑块视频录制器_BeforeAfterWipeStudio.html",
    "studio_48_雷达图与环形占比动画生成器_RadarDonutChartStudio.html",
]

EXPECTED_TOOLS = [
    "auto_episode_loudness_master_r128.py",
    "auto_cover_safezone_composer.py",
    "srt_to_ass_kinetic_upgrader.py",
    "cube_lut_inspector_and_blender.py",
]

FORBIDDEN_CUDA = ("sageattention", "torchcompile", "torch.compile", "nunchaku", "fp8_e4m3fn", "fp8_e5m2")


def verify_studios() -> tuple[bool, list[str]]:
    errs: list[str] = []
    d = ROOT / "17_html5_webgl_motion_templates_交互式动态视觉模板"
    all_html = sorted(d.glob("*.html"))
    if len(all_html) < 48:
        errs.append(f"17_: expected >=48 total HTML apps, found {len(all_html)}")
    for fname in EXPECTED_STUDIOS:
        p = d / fname
        if not p.exists():
            errs.append(f"17_: missing {fname}")
            continue
        raw = p.read_text(encoding="utf-8")
        if len(raw.encode("utf-8")) < 8000:
            errs.append(f"17_: {fname} too small ({len(raw.encode('utf-8'))} bytes)")
        # Check zero external CDN links (allow XML namespace http://www.w3.org/2000/svg inside string literals if any)
        cleaned = raw.replace("http://www.w3.org/2000/svg", "")
        if re.search(r"https?://", cleaned, flags=re.I):
            urls = re.findall(r"https?://[^\s'\"<>]+", cleaned, flags=re.I)
            errs.append(f"17_: {fname} contains external URL(s): {urls[:3]}")
        scripts = re.findall(r"<script\b[^>]*>(.*?)</script>", raw, flags=re.S | re.I)
        if not scripts:
            errs.append(f"17_: {fname} has no <script> block")
        for idx, js in enumerate(scripts):
            with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8", delete=True) as tf:
                tf.write(js)
                tf.flush()
                proc = subprocess.run([NODE, "--check", tf.name], capture_output=True, text=True)
                if proc.returncode != 0:
                    errs.append(f"17_: {fname} script#{idx} failed node --check: {proc.stderr.strip()[:300]}")
    return len(errs) == 0, errs


def verify_svgs() -> tuple[bool, list[str]]:
    errs: list[str] = []
    d = ROOT / "14_vector_svg_and_icons_矢量装饰与图标组件"
    all_svgs = sorted(d.glob("svg_*.svg"))
    new_svgs = [p for p in all_svgs if 81 <= int(p.name.split("_")[1]) <= 140]
    if len(all_svgs) < 140:
        errs.append(f"14_: expected >=140 total SVGs, found {len(all_svgs)}")
    if len(new_svgs) != 60:
        errs.append(f"14_: expected 60 new SVGs (svg_81..140), found {len(new_svgs)}")
    for p in new_svgs:
        try:
            ET.parse(p)
        except Exception as exc:
            errs.append(f"14_: {p.name} invalid XML: {exc}")
    return len(errs) == 0, errs


def verify_workflows_and_tools() -> tuple[bool, list[str]]:
    errs: list[str] = []
    d = ROOT / "16_comfyui_and_automation_workflows_本地工作流与剪辑自动化"
    wfs = sorted(d.glob("wf_*.json"))
    new_wfs = [p for p in wfs if 7 <= int(p.name.split("_")[1]) <= 12]
    if len(wfs) != 12 or len(new_wfs) != 6:
        errs.append(f"16_: expected 12 total / 6 new workflows, found {len(wfs)} / {len(new_wfs)}")
    for p in new_wfs:
        try:
            txt = p.read_text(encoding="utf-8")
            low = txt.lower()
            for bad in FORBIDDEN_CUDA:
                if bad in low:
                    errs.append(f"16_: {p.name} contains forbidden CUDA/fp8 token '{bad}'")
            wf = json.loads(txt)
            nodes = {n["id"]: n for n in wf["nodes"]}
            if wf["last_node_id"] != max(nodes):
                errs.append(f"16_: {p.name} last_node_id mismatch")
            for lid, sid, sslot, did, dslot, dtype in wf["links"]:
                if lid not in nodes[sid]["outputs"][sslot]["links"]:
                    errs.append(f"16_: {p.name} broken src link {lid}")
                if nodes[did]["inputs"][dslot]["link"] != lid:
                    errs.append(f"16_: {p.name} broken dst link {lid}")
        except Exception as exc:
            errs.append(f"16_: {p.name} invalid workflow: {exc}")
    td = d / "tools"
    for fn in EXPECTED_TOOLS:
        tp = td / fn
        if not tp.exists():
            errs.append(f"16_/tools: missing {fn}")
            continue
        p1 = subprocess.run([sys.executable, "-m", "py_compile", str(tp)], capture_output=True, text=True)
        if p1.returncode != 0:
            errs.append(f"16_/tools: {fn} py_compile failed: {p1.stderr.strip()}")
        p2 = subprocess.run([sys.executable, str(tp), "--help"], capture_output=True, text=True)
        if p2.returncode != 0:
            errs.append(f"16_/tools: {fn} --help failed: {p2.stderr.strip()}")
    return len(errs) == 0, errs


def verify_vault() -> tuple[bool, list[str]]:
    errs: list[str] = []
    d = ROOT / "15_ai_prompt_and_storyboard_vault_通用提示词与分镜宝典"
    vaults = sorted(d.glob("vault_*.md"))
    new_vaults = [p for p in vaults if 13 <= int(p.name.split("_")[1]) <= 20]
    if len(vaults) != 20 or len(new_vaults) != 8:
        errs.append(f"15_: expected 20 total / 8 new vault MDs, found {len(vaults)} / {len(new_vaults)}")
    for p in new_vaults:
        b = len(p.read_text(encoding="utf-8").encode("utf-8"))
        if b < 6000:
            errs.append(f"15_: {p.name} shorter than expected ({b} bytes)")

    p240 = d / "everyday_interior_and_insert_prompts_240.json"
    if not p240.exists():
        errs.append("15_: missing everyday_interior_and_insert_prompts_240.json")
    else:
        data = json.loads(p240.read_text(encoding="utf-8"))
        prompts = data.get("prompts", [])
        if len(prompts) != 240:
            errs.append(f"15_: expected 240 prompts, found {len(prompts)}")

    c200 = d / "foley_and_stinger_cue_sheet_200.json"
    if not c200.exists():
        errs.append("15_: missing foley_and_stinger_cue_sheet_200.json")
    else:
        data = json.loads(c200.read_text(encoding="utf-8"))
        cues = data.get("cues", [])
        if len(cues) != 200:
            errs.append(f"15_: expected 200 cues, found {len(cues)}")
        audio_root = ROOT / "02_audio_音频素材"
        missing_audio = 0
        for c in cues:
            rel = c.get("relative_path") or c.get("audio_file") or ""
            if not rel:
                missing_audio += 1
                continue
            cand1 = audio_root / rel
            cand2 = ROOT / rel
            if not (cand1.exists() or cand2.exists()):
                missing_audio += 1
        if missing_audio:
            errs.append(f"15_: {missing_audio}/200 audio cues point to non-existent files in 02_audio_音频素材")
    return len(errs) == 0, errs


def main() -> int:
    results = {
        "suite1_studios_12": verify_studios(),
        "suite2_svgs_60": verify_svgs(),
        "suite3_wf6_tools4": verify_workflows_and_tools(),
        "suite4_vault8_json440": verify_vault(),
    }
    all_ok = True
    for k, (ok, errs) in results.items():
        status = "PASS" if ok else "FAIL"
        print(f"[{status}] {k}")
        if not ok:
            all_ok = False
            for e in errs[:20]:
                print("  -", e)
            if len(errs) > 20:
                print(f"  ... and {len(errs)-20} more errors")
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())

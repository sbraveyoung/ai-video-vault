#!/usr/bin/env python3
"""Static file-structure parsers for 12_, 15_, 16_, 17_, 25_ tech/template assets."""
import ast
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, Dict, List


def parse_markdown_info(path: Path) -> Dict[str, Any]:
    text = path.read_text(encoding="utf-8", errors="ignore")
    lines = text.splitlines()
    headings = [re.sub(r"^#+\s*", "", l).strip() for l in lines if l.startswith("#")]
    return {
        "file_size_bytes": path.stat().st_size,
        "line_count": len(lines),
        "char_count": len(text),
        "heading_count": len(headings),
        "title": headings[0] if headings else path.stem,
        "top_headings": headings[:8],
        "table_rows": sum(1 for l in lines if l.strip().startswith("|")),
        "code_blocks": text.count("```") // 2,
    }


def parse_ass_info(path: Path) -> Dict[str, Any]:
    text = path.read_text(encoding="utf-8", errors="ignore")
    lines = text.splitlines()
    res_x, res_y = 0, 0
    comment_title = ""
    styles: List[Dict[str, Any]] = []
    dialogue_count = 0
    for l in lines:
        s = l.strip()
        if s.startswith(";") and not comment_title:
            comment_title = s.lstrip("; ").strip()
        elif s.startswith("PlayResX:"):
            res_x = int(re.findall(r"\d+", s)[0])
        elif s.startswith("PlayResY:"):
            res_y = int(re.findall(r"\d+", s)[0])
        elif s.startswith("Style:"):
            parts = [x.strip() for x in s[6:].split(",")]
            if len(parts) >= 19:
                styles.append({
                    "name": parts[0],
                    "font": parts[1],
                    "fontsize": parts[2],
                    "primary_colour": parts[3],
                    "outline_colour": parts[5],
                    "alignment": parts[18],
                })
        elif s.startswith("Dialogue:"):
            dialogue_count += 1
    return {
        "file_size_bytes": path.stat().st_size,
        "comment_title": comment_title,
        "play_res_x": res_x,
        "play_res_y": res_y,
        "style_count": len(styles),
        "styles": styles[:6],
        "dialogue_line_count": dialogue_count,
    }


def parse_srt_info(path: Path) -> Dict[str, Any]:
    text = path.read_text(encoding="utf-8", errors="ignore")
    times = re.findall(r"(\d{2}:\d{2}:\d{2},\d{3})\s*-->\s*(\d{2}:\d{2}:\d{2},\d{3})", text)
    blocks = [b.strip() for b in re.split(r"\n\s*\n", text.strip()) if b.strip()]
    sample_lines: List[str] = []
    for b in blocks[:2]:
        bl = [x.strip() for x in b.splitlines() if x.strip()]
        if len(bl) >= 3:
            sample_lines.append(" ".join(bl[2:]))
    return {
        "file_size_bytes": path.stat().st_size,
        "cue_count": len(times),
        "first_timecode": times[0][0] if times else "",
        "last_end_timecode": times[-1][1] if times else "",
        "sample_text": sample_lines[:2],
    }


def parse_json_db_info(path: Path) -> Dict[str, Any]:
    data = json.loads(path.read_text(encoding="utf-8"))
    info: Dict[str, Any] = {"file_size_bytes": path.stat().st_size}
    if isinstance(data, dict):
        info["top_level_keys"] = list(data.keys())[:12]
        for k in ("schema_version", "title", "pack_name", "preset_id", "platform",
                  "total_episodes", "total_genres", "total_shots", "total_prompts",
                  "total_cues", "total_pairs", "total_recipes", "resolution", "typography", "colors"):
            if k in data:
                info[k] = data[k]
        for k, v in data.items():
            if isinstance(v, list):
                info["record_list_key"] = k
                info["record_count"] = len(v)
                if v and isinstance(v[0], dict):
                    info["record_sample_keys"] = list(v[0].keys())[:10]
                break
        for k in ("engine_breakdown", "domain_breakdown", "category_breakdown", "mechanism_breakdown"):
            if k in data and isinstance(data[k], dict):
                info[k] = data[k]
    elif isinstance(data, list):
        info["record_count"] = len(data)
        if data and isinstance(data[0], dict):
            info["record_sample_keys"] = list(data[0].keys())[:10]
    return info


def parse_comfy_wf_info(path: Path) -> Dict[str, Any]:
    w = json.loads(path.read_text(encoding="utf-8"))
    nodes = w.get("nodes", []) if isinstance(w.get("nodes"), list) else []
    links = w.get("links", []) if isinstance(w.get("links"), list) else []
    node_types = list(dict.fromkeys(str(n.get("type", "")) for n in nodes if n.get("type")))
    models: List[str] = []
    for n in nodes:
        for wv in (n.get("widgets_values") or []):
            if isinstance(wv, str) and any(wv.lower().endswith(ext) for ext in
                                           (".safetensors", ".gguf", ".ckpt", ".pth", ".pt", ".bin")):
                models.append(wv)
    return {
        "file_size_bytes": path.stat().st_size,
        "format": "comfyui_ui_workflow_json",
        "node_count": len(nodes),
        "link_count": len(links),
        "node_types": node_types[:16],
        "referenced_models": list(dict.fromkeys(models))[:8],
    }


def parse_py_cli_info(path: Path) -> Dict[str, Any]:
    src = path.read_text(encoding="utf-8", errors="ignore")
    tree = ast.parse(src)
    doc = (ast.get_docstring(tree) or "").strip()
    doc_first = doc.splitlines()[0].strip() if doc else path.stem
    funcs = [n.name for n in tree.body if isinstance(n, ast.FunctionDef)][:12]
    flags: List[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "add_argument":
            arg_names = [a.value for a in node.args if isinstance(a, ast.Constant) and isinstance(a.value, str)]
            if arg_names:
                flags.append("/".join(arg_names))
    return {
        "file_size_bytes": path.stat().st_size,
        "line_count": len(src.splitlines()),
        "docstring_summary": doc_first[:220],
        "cli_flags": flags[:20],
        "top_functions": funcs,
    }


def parse_jsx_info(path: Path) -> Dict[str, Any]:
    src = path.read_text(encoding="utf-8", errors="ignore")
    m = re.search(r"/\*(.*?)\*/", src, re.S)
    header = " ".join(l.strip(" *") for l in (m.group(1).splitlines() if m else []) if l.strip(" *"))[:260]
    funcs = re.findall(r"function\s+([A-Za-z_]\w*)\s*\(", src)[:10]
    return {
        "file_size_bytes": path.stat().st_size,
        "line_count": len(src.splitlines()),
        "host_app": "Adobe After Effects (ExtendScript ES3/ES5)",
        "header_description": header or path.stem,
        "functions": funcs,
    }


def parse_fusion_info(path: Path) -> Dict[str, Any]:
    src = path.read_text(encoding="utf-8", errors="ignore")
    m_op = re.search(r"(\w+)\s*=\s*(MacroOperator|GroupOperator)", src)
    macro_name = m_op.group(1) if m_op else path.stem
    inputs = re.findall(r'Name\s*=\s*"([^"]+)"', src)
    ops = list(dict.fromkeys(re.findall(r'SourceOp\s*=\s*"([^"]+)"', src)))
    return {
        "file_size_bytes": path.stat().st_size,
        "line_count": len(src.splitlines()),
        "host_app": "DaVinci Resolve Fusion",
        "macro_name": macro_name,
        "exposed_parameters": list(dict.fromkeys(inputs))[:12],
        "internal_nodes": ops[:12],
    }


def parse_nle_xml_info(path: Path) -> Dict[str, Any]:
    root = ET.parse(path).getroot()
    seq = root.find(".//sequence")
    seq_name = (seq.findtext("name") if seq is not None else "") or path.stem
    dur_frames = int(seq.findtext("duration") or 0) if seq is not None else 0
    tb = int(seq.findtext(".//rate/timebase") or 30) if seq is not None else 30
    w_el = root.find(".//samplecharacteristics/width")
    h_el = root.find(".//samplecharacteristics/height")
    w = int(w_el.text) if (w_el is not None and w_el.text) else 0
    h = int(h_el.text) if (h_el is not None and h_el.text) else 0
    v_tracks = len(root.findall(".//media/video/track"))
    a_tracks = len(root.findall(".//media/audio/track"))
    clips = len(root.findall(".//clipitem"))
    return {
        "file_size_bytes": path.stat().st_size,
        "xml_schema": f"{root.tag} v{root.attrib.get('version', '5')}",
        "sequence_name": seq_name,
        "width": w,
        "height": h,
        "timebase_fps": tb,
        "duration_frames": dur_frames,
        "duration_sec": round(dur_frames / max(1, tb), 2),
        "video_tracks": v_tracks,
        "audio_tracks": a_tracks,
        "clip_items": clips,
    }


def parse_html_studio_info(path: Path) -> Dict[str, Any]:
    html = path.read_text(encoding="utf-8", errors="ignore")
    m_t = re.search(r"<title>(.*?)</title>", html, re.S | re.I)
    title = re.sub(r"\s+", " ", m_t.group(1)).strip() if m_t else path.stem
    low = html.lower()
    if "webgl2" in low:
        engine = "WebGL2"
    elif "webgl" in low or "experimental-webgl" in low:
        engine = "WebGL"
    else:
        engine = "Canvas 2D"
    inputs = len(re.findall(r"<(?:input|select|textarea)\b", low))
    buttons = len(re.findall(r"<button\b", low))
    btn_labels = [re.sub(r"<[^>]+>", "", b).strip() for b in re.findall(r"<button[^>]*>(.*?)</button>", html, re.S | re.I)]
    btn_labels = [x for x in btn_labels if x and len(x) <= 28][:10]
    exports: List[str] = []
    if "mediarecorder" in low or "video/webm" in low:
        exports.append("WebM Video (MediaRecorder)")
    if "todataurl" in low or "image/png" in low:
        exports.append("PNG Snapshot")
    if "alpha" in low or "transparent" in low or "透明" in html:
        exports.append("Alpha / Transparent Background")
    return {
        "file_size_bytes": path.stat().st_size,
        "line_count": len(html.splitlines()),
        "html_title": title,
        "render_engine": engine,
        "zero_cdn_offline": not bool(re.search(r'https?://(?:cdn|unpkg|cdnjs|fonts\.googleapis)', low)),
        "control_input_count": inputs,
        "button_count": buttons,
        "sample_buttons": btn_labels,
        "export_capabilities": exports or ["Live Canvas/WebGL Preview"],
    }


def parse_glsl_info(path: Path) -> Dict[str, Any]:
    src = path.read_text(encoding="utf-8", errors="ignore")
    ver_m = re.search(r"#version\s+([^\n]+)", src)
    ver = ver_m.group(1).strip() if ver_m else "300 es"
    comments = [l.strip("/ =").strip() for l in src.splitlines()[:15] if l.strip().startswith("//") and not set(l.strip("/ ")).issubset({"=", "-"})]
    uniforms = [f"{t} {n}" for t, n in re.findall(r"\buniform\s+([A-Za-z0-9_]+)\s+([A-Za-z0-9_]+)\s*;", src)]
    return {
        "file_size_bytes": path.stat().st_size,
        "line_count": len(src.splitlines()),
        "glsl_version": ver,
        "header_description": " | ".join(comments[:3]) or path.stem,
        "uniforms": uniforms,
        "uniform_count": len(uniforms),
    }


def parse_shell_recipe_info(path: Path) -> Dict[str, Any]:
    src = path.read_text(encoding="utf-8", errors="ignore")
    lines = src.splitlines()
    desc = ""
    usage = ""
    for l in lines[:18]:
        s = l.strip()
        if s.startswith("#") and not s.startswith("#!"):
            body = s.lstrip("# ").strip()
            if body.lower().startswith("usage:"):
                usage = body[6:].strip()
            elif not desc and body:
                desc = body
    filters = re.findall(r"-(?:vf|af|filter_complex)\s+\"([^\"]+)\"", src)
    env_vars = list(dict.fromkeys(re.findall(r"\$\{([A-Z0-9_]+):-", src)))
    return {
        "file_size_bytes": path.stat().st_size,
        "line_count": len(lines),
        "description": desc or path.stem,
        "cli_usage": usage or f"bash '{path.name}' <input> <output>",
        "env_overrides": env_vars[:8],
        "ffmpeg_filter_snippets": [f[:180] for f in filters[:3]],
    }

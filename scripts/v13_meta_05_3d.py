#!/usr/bin/env python3
"""Generate per-asset AI-editing sidecar metadata (.meta.json) for:
- 05_3d_models_3D模型/ (320 files = 80 GLB + 80 OBJ + 80 MTL + 80 _preview.png)
Parses every glTF 2.0 binary header, OBJ/MTL text stats, preview PNG colors, and
cross-links exact 13_3d_turntables companion videos.
"""
from __future__ import annotations

import json
import re
import struct
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

from v13_meta_03_04_vfx import (
    FFMPEG,
    ROOT,
    aspect_str,
    classify_semantics,
    dominant_colors_from_rgb,
    split_tokens,
    temp_feel,
    temp_zh,
    write_meta,
)

D05 = ROOT / "05_3d_models_3D模型"
D13 = ROOT / "13_3d_turntables_3D模型动态旋转视频"

# Exact source-of-truth mapping: model_XX -> turn_YY
MODEL_TO_TURN: dict[str, str] = {
    "model_33": "turn_01", "model_23": "turn_02", "model_25": "turn_03", "model_24": "turn_04",
    "model_30": "turn_05", "model_41": "turn_06", "model_27": "turn_07", "model_37": "turn_08",
    "model_43": "turn_09", "model_26": "turn_10", "model_28": "turn_11", "model_32": "turn_12",
    "model_34": "turn_13", "model_35": "turn_14", "model_36": "turn_15", "model_38": "turn_16",
    "model_39": "turn_17", "model_40": "turn_18", "model_42": "turn_19", "model_44": "turn_20",
    "model_45": "turn_21", "model_47": "turn_22", "model_48": "turn_23", "model_52": "turn_24",
    "model_57": "turn_25", "model_58": "turn_26", "model_59": "turn_27", "model_60": "turn_28",
    "model_61": "turn_29", "model_62": "turn_30", "model_63": "turn_31", "model_64": "turn_32",
    "model_65": "turn_33", "model_66": "turn_34", "model_67": "turn_35", "model_68": "turn_36",
}


def build_turn_index() -> dict[str, dict[str, str]]:
    idx: dict[str, dict[str, str]] = {}
    for p in sorted(D13.iterdir()):
        if not p.is_file() or p.suffix.lower() not in (".mp4", ".webm"):
            continue
        m = re.match(r"^(turn_\d+)_", p.name)
        if m:
            idx.setdefault(m.group(1), {})[p.suffix.lower().lstrip(".")] = p.relative_to(ROOT).as_posix()
    return idx


def parse_glb_header(path: Path) -> dict[str, Any]:
    with open(path, "rb") as f:
        magic, version, total_len = struct.unpack("<4sII", f.read(12))
        if magic != b"glTF":
            raise ValueError(f"Invalid GLB magic in {path.name}")
        chunk_len, chunk_type = struct.unpack("<II", f.read(8))
        gltf = json.loads(f.read(chunk_len).decode("utf-8"))
    accessors = gltf.get("accessors", [])
    meshes = gltf.get("meshes", [])
    materials = gltf.get("materials", [])
    nodes = gltf.get("nodes", [])
    v_count = 0
    tri_count = 0
    prim_count = 0
    has_normals = False
    has_colors = False
    has_uvs = False
    mins: list[list[float]] = []
    maxs: list[list[float]] = []
    for mesh in meshes:
        for prim in mesh.get("primitives", []):
            prim_count += 1
            attrs = prim.get("attributes", {})
            if "NORMAL" in attrs:
                has_normals = True
            if "COLOR_0" in attrs:
                has_colors = True
            if "TEXCOORD_0" in attrs:
                has_uvs = True
            if "POSITION" in attrs:
                pos_acc = accessors[attrs["POSITION"]]
                v_count += int(pos_acc.get("count", 0))
                if "min" in pos_acc and "max" in pos_acc:
                    mins.append([float(x) for x in pos_acc["min"][:3]])
                    maxs.append([float(x) for x in pos_acc["max"][:3]])
            if "indices" in prim:
                tri_count += int(accessors[prim["indices"]].get("count", 0)) // 3
            elif "POSITION" in attrs:
                tri_count += int(accessors[attrs["POSITION"]].get("count", 0)) // 3
    if mins:
        bmin = [round(min(m[i] for m in mins), 4) for i in range(3)]
        bmax = [round(max(m[i] for m in maxs), 4) for i in range(3)]
        bsize = [round(bmax[i] - bmin[i], 4) for i in range(3)]
    else:
        bmin, bmax, bsize = [0.0, 0.0, 0.0], [0.0, 0.0, 0.0], [0.0, 0.0, 0.0]
    pbr_colors: list[str] = []
    for mat in materials:
        pbr = mat.get("pbrMetallicRoughness", {})
        bcf = pbr.get("baseColorFactor")
        if bcf and len(bcf) >= 3:
            rgb = [max(0, min(255, int(round(float(c) * 255)))) for c in bcf[:3]]
            hx = f"#{rgb[0]:02X}{rgb[1]:02X}{rgb[2]:02X}"
            if hx not in pbr_colors:
                pbr_colors.append(hx)
    return {
        "gltf_version": f"{version}.0",
        "glb_total_bytes": total_len,
        "vertex_count": v_count,
        "triangle_count": tri_count,
        "mesh_count": len(meshes),
        "primitive_count": prim_count,
        "material_count": len(materials),
        "node_count": len(nodes),
        "bbox_min": bmin,
        "bbox_max": bmax,
        "bbox_size": bsize,
        "has_normals": has_normals,
        "has_vertex_colors": has_colors,
        "has_uvs": has_uvs,
        "pbr_base_colors": pbr_colors,
    }


def parse_obj_stats(path: Path) -> dict[str, Any]:
    v = vn = vt = f_cnt = 0
    mtllib = None
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            if line.startswith("v "):
                v += 1
            elif line.startswith("vn "):
                vn += 1
            elif line.startswith("vt "):
                vt += 1
            elif line.startswith("f "):
                f_cnt += 1
            elif line.startswith("mtllib ") and mtllib is None:
                mtllib = line.split(None, 1)[1].strip()
    return {
        "obj_vertex_count": v,
        "obj_normal_count": vn,
        "obj_uv_count": vt,
        "obj_face_count": f_cnt,
        "mtllib_ref": mtllib,
    }


def parse_mtl_stats(path: Path) -> dict[str, Any]:
    names: list[str] = []
    colors: list[str] = []
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            s = line.strip()
            if s.startswith("newmtl "):
                names.append(s.split(None, 1)[1].strip())
            elif s.startswith("Kd "):
                parts = s.split()[1:4]
                if len(parts) == 3:
                    rgb = [max(0, min(255, int(round(float(x) * 255)))) for x in parts]
                    hx = f"#{rgb[0]:02X}{rgb[1]:02X}{rgb[2]:02X}"
                    if hx not in colors:
                        colors.append(hx)
    return {
        "mtl_material_count": len(names),
        "mtl_material_names": names[:12],
        "mtl_diffuse_hex_colors": colors[:6],
    }


def analyze_preview_png(path: Path) -> dict[str, Any]:
    with Image.open(path) as im:
        w, h = im.size
        cmode = im.mode
        rgb_im = im.convert("RGB").resize((160, 160), Image.Resampling.BILINEAR)
        arr = np.asarray(rgb_im, dtype=np.uint8).reshape(-1, 3)
    luma = 0.299 * arr[:, 0] + 0.587 * arr[:, 1] + 0.114 * arr[:, 2]
    lit = arr.max(axis=1) > 28
    fg = arr[lit] if int(lit.sum()) >= 40 else arr
    return {
        "width": w,
        "height": h,
        "aspect_ratio": aspect_str(w, h),
        "color_mode": cmode,
        "mean_luma": round(float(luma.mean()), 2),
        "dominant_hex_colors": dominant_colors_from_rgb(fg, 4),
        "color_temp_feel": temp_feel(fg.mean(axis=0)),
    }


def process_bundle(glb_path: Path, turn_index: dict[str, dict[str, str]]) -> int:
    stem = glb_path.stem
    prefix, zh, en = split_tokens(stem)
    obj_path = D05 / f"{stem}.obj"
    mtl_path = D05 / f"{stem}.mtl"
    png_path = D05 / f"{stem}_preview.png"

    glb_rel = glb_path.relative_to(ROOT).as_posix()
    obj_rel = obj_path.relative_to(ROOT).as_posix()
    mtl_rel = mtl_path.relative_to(ROOT).as_posix()
    png_rel = png_path.relative_to(ROOT).as_posix()

    companions: dict[str, str] = {
        "glb": glb_rel,
        "obj": obj_rel,
        "mtl": mtl_rel,
        "preview_png": png_rel,
    }
    turn_id = MODEL_TO_TURN.get(prefix)
    if turn_id and turn_id in turn_index:
        if "mp4" in turn_index[turn_id]:
            companions["turntable_mp4"] = turn_index[turn_id]["mp4"]
        if "webm" in turn_index[turn_id]:
            companions["turntable_webm"] = turn_index[turn_id]["webm"]

    glb_stats = parse_glb_header(glb_path)
    obj_stats = parse_obj_stats(obj_path)
    mtl_stats = parse_mtl_stats(mtl_path)
    png_stats = analyze_preview_png(png_path)
    moods, scenes, genres, style_zh = classify_semantics(stem, "1:1")

    v_cnt, t_cnt = glb_stats["vertex_count"], glb_stats["triangle_count"]
    bsize = glb_stats["bbox_size"]
    dim_str = f"{bsize[0]:.2f}×{bsize[1]:.2f}×{bsize[2]:.2f}"
    colors = "、".join(png_stats["dominant_hex_colors"][:3])
    has_turn = "turntable_mp4" in companions
    turn_note = f"；已配对 360° 成品旋转视频 {companions.get('turntable_webm') or companions.get('turntable_mp4')}" if has_turn else "；如需免三维渲染直剪，可用配套预览图做推拉展示"

    if "turntable_webm" in companions:
        video_snip = (
            f'{FFMPEG} -i base.mp4 -c:v libvpx-vp9 -i "{companions["turntable_webm"]}" '
            f'-filter_complex "[1:v]scale=540:540[p];[0:v][p]overlay=(W-w)/2:(H-h)/2:shortest=1:format=auto[v]" '
            f'-map "[v]" -c:v libx264 -pix_fmt yuv420p out_3d_prop.mp4'
        )
    elif "turntable_mp4" in companions:
        video_snip = (
            f'{FFMPEG} -i base.mp4 -stream_loop -1 -i "{companions["turntable_mp4"]}" '
            f'-filter_complex "[1:v]scale=540:540,pad=1920:1080:(ow-iw)/2:(oh-ih)/2:black[p];[0:v][p]blend=all_mode=screen:shortest=1[v]" '
            f'-map "[v]" -c:v libx264 -pix_fmt yuv420p out_3d_prop.mp4'
        )
    else:
        video_snip = (
            f'{FFMPEG} -loop 1 -t 4 -i "{png_rel}" '
            f'-vf "scale=1080:1080,zoompan=z=\'min(zoom+0.0012,1.15)\':d=120:s=1080x1080:fps=30,format=yuv420p" '
            f'-c:v libx264 out_3d_showcase.mp4'
        )

    # 1. GLB primary sidecar
    glb_tech = {"file_size_bytes": glb_path.stat().st_size, **glb_stats, "preview_dominant_hex_colors": png_stats["dominant_hex_colors"], "companion_files": companions}
    write_meta(glb_path, {
        "schema_version": "1.0",
        "asset_id": f"{prefix}_glb",
        "file_name": glb_path.name,
        "relative_path": glb_rel,
        "category": "05_3d_models_3D模型",
        "subcategory": "gltf2_binary_model",
        "asset_type": "model_3d_glb",
        "summary_zh": f"glTF 2.0 二进制三维道具/置景模型「{zh}」（{style_zh}），实测 {v_cnt:,} 顶点、{t_cnt:,} 三角面、{glb_stats['mesh_count']} 网格 / {glb_stats['material_count']} 材质，包围盒尺寸 {dim_str}，主视觉色 {colors}{turn_note}。",
        "summary_en": f"glTF 2.0 3D asset '{en}' ({v_cnt} verts, {t_cnt} tris, {glb_stats['mesh_count']} mesh, {glb_stats['material_count']} mat, bbox {dim_str}); bundled with OBJ/MTL/preview PNG.",
        "ai_director_notes_zh": f"可直接载入 Blender、Cinema 4D、After Effects (Element 3D/C4D)、Unreal 或 Three.js 实时渲染；若自动化剪辑流程无需启动三维引擎，优先直接调用其配套{'透明/旋转视频' if has_turn else '高清预览图'}完成快速合成。",
        "when_to_use_zh": f"适合「{style_zh}」三维开场道具展示、空间置景、电商展台陈列、科普解说 3D 实物特写或 WebGL 交互渲染。",
        "avoid_when_zh": "避免在纯 FFmpeg 无渲染管线中直接将 .glb 当作视频输入（需先经 Blender/Three.js 渲染或改用配套 turntable/preview 资产）。",
        "narrative_role": "3d_prop_or_set_asset",
        "mood_tags": moods,
        "scene_tags": scenes,
        "genre_fit": genres,
        "contains_people": False,
        "contains_vocals": False,
        "compositing": {
            "mode": "3d_scene_import",
            "has_alpha": False,
            "loopable": has_turn,
            "recommended_gain_db": None,
            "ffmpeg_snippet": video_snip,
        },
        "measured_tech": glb_tech,
    })

    # 2. OBJ sidecar
    obj_tech = {
        "file_size_bytes": obj_path.stat().st_size,
        "primary_bundle_glb": glb_rel,
        **obj_stats,
        "vertex_count": v_cnt,
        "triangle_count": t_cnt,
        "mesh_count": glb_stats["mesh_count"],
        "material_count": glb_stats["material_count"],
        "bbox_min": glb_stats["bbox_min"],
        "bbox_max": glb_stats["bbox_max"],
        "companion_files": companions,
    }
    write_meta(obj_path, {
        "schema_version": "1.0",
        "asset_id": f"{prefix}_obj",
        "file_name": obj_path.name,
        "relative_path": obj_rel,
        "category": "05_3d_models_3D模型",
        "subcategory": "wavefront_obj_mesh",
        "asset_type": "model_3d_obj",
        "summary_zh": f"Wavefront OBJ 网格文件「{zh}」（隶属主包 {glb_path.name}），实测 {obj_stats['obj_vertex_count']:,} 顶点、{obj_stats['obj_face_count']:,} 面片，关联材质库 {obj_stats['mtllib_ref']}，包围盒 {dim_str}。",
        "summary_en": f"Wavefront OBJ geometry companion for '{en}' ({obj_stats['obj_vertex_count']} verts, {obj_stats['obj_face_count']} faces, mtllib={obj_stats['mtllib_ref']}; primary GLB: {glb_rel}).",
        "ai_director_notes_zh": f"面向传统 DCC 软件（Maya/3ds Max/C4D/AE Element 3D）的通用 OBJ 网格，导入时须保持同目录 {mtl_path.name} 完整；Web/现代 PBR 流程优先使用主包 {glb_rel}。",
        "when_to_use_zh": f"适合需要编辑拓扑或导入旧版三维插件渲染「{zh}」模型的场景。",
        "avoid_when_zh": "勿脱离同目录 .mtl 文件单独移动，否则材质漫反射颜色将丢失；切勿直接作为 FFmpeg 视频输入。",
        "narrative_role": "3d_prop_mesh_companion",
        "mood_tags": moods,
        "scene_tags": scenes,
        "genre_fit": genres,
        "contains_people": False,
        "contains_vocals": False,
        "compositing": {
            "mode": "3d_scene_import",
            "has_alpha": False,
            "loopable": has_turn,
            "recommended_gain_db": None,
            "ffmpeg_snippet": video_snip,
        },
        "measured_tech": obj_tech,
    })

    # 3. MTL sidecar
    mtl_tech = {
        "file_size_bytes": mtl_path.stat().st_size,
        "primary_bundle_glb": glb_rel,
        **mtl_stats,
        "vertex_count": v_cnt,
        "triangle_count": t_cnt,
        "mesh_count": glb_stats["mesh_count"],
        "material_count": glb_stats["material_count"],
        "bbox_min": glb_stats["bbox_min"],
        "bbox_max": glb_stats["bbox_max"],
        "companion_files": companions,
    }
    write_meta(mtl_path, {
        "schema_version": "1.0",
        "asset_id": f"{prefix}_mtl",
        "file_name": mtl_path.name,
        "relative_path": mtl_rel,
        "category": "05_3d_models_3D模型",
        "subcategory": "wavefront_mtl_material",
        "asset_type": "model_3d_mtl",
        "summary_zh": f"Wavefront MTL 材质定义文件「{zh}」（隶属主包 {glb_path.name}），内含 {mtl_stats['mtl_material_count']} 个材质槽（漫反射主色 {', '.join(mtl_stats['mtl_diffuse_hex_colors'][:3]) or colors}），供同目录 OBJ 网格加载。",
        "summary_en": f"Wavefront MTL material library for '{en}' ({mtl_stats['mtl_material_count']} materials; paired with {obj_path.name} and primary GLB {glb_rel}).",
        "ai_director_notes_zh": f"作为 {obj_path.name} 的配套材质说明文件，须与 OBJ 保持同级相对路径；若只需单文件即插即用请直接使用 {glb_rel}。",
        "when_to_use_zh": f"导入 {obj_path.name} 到 Blender/C4D/Maya 时自动随同加载以还原「{zh}」表面配色与高光参数。",
        "avoid_when_zh": "不可独立渲染，也不应重命名（需与 OBJ 内 mtllib 字段严格一致）。",
        "narrative_role": "3d_material_companion",
        "mood_tags": moods,
        "scene_tags": scenes,
        "genre_fit": genres,
        "contains_people": False,
        "contains_vocals": False,
        "compositing": {
            "mode": "3d_scene_import",
            "has_alpha": False,
            "loopable": has_turn,
            "recommended_gain_db": None,
            "ffmpeg_snippet": video_snip,
        },
        "measured_tech": mtl_tech,
    })

    # 4. Preview PNG sidecar
    png_snip = (
        f'{FFMPEG} -i base.mp4 -loop 1 -t 4 -i "{png_rel}" '
        f'-filter_complex "[1:v]scale=480:480[card];[0:v][card]overlay=W-w-48:48:shortest=1[v]" '
        f'-map "[v]" -c:v libx264 -pix_fmt yuv420p out_prop_card.mp4'
    )
    png_tech = {
        "file_size_bytes": png_path.stat().st_size,
        "primary_bundle_glb": glb_rel,
        **png_stats,
        "vertex_count": v_cnt,
        "triangle_count": t_cnt,
        "mesh_count": glb_stats["mesh_count"],
        "material_count": glb_stats["material_count"],
        "bbox_min": glb_stats["bbox_min"],
        "bbox_max": glb_stats["bbox_max"],
        "companion_files": companions,
    }
    write_meta(png_path, {
        "schema_version": "1.0",
        "asset_id": f"{prefix}_preview_png",
        "file_name": png_path.name,
        "relative_path": png_rel,
        "category": "05_3d_models_3D模型",
        "subcategory": "model_3d_preview_render",
        "asset_type": "model_3d_preview_png",
        "summary_zh": f"{png_stats['width']}×{png_stats['height']} 三维模型静帧棚拍预览图「{zh}」（隶属主包 {glb_path.name}，{t_cnt:,} 面），主色 {colors}（平均亮度 {png_stats['mean_luma']}，{temp_zh(png_stats['color_temp_feel'])}），便于选型与快速画中画展示。",
        "summary_en": f"{png_stats['width']}x{png_stats['height']} studio preview render of 3D asset '{en}' ({t_cnt} tris; dominant colors {', '.join(png_stats['dominant_hex_colors'][:3])}; primary GLB: {glb_rel}).",
        "ai_director_notes_zh": f"可用于 AI 选品缩略图、信息卡片插画或 FFmpeg Ken Burns 推拉镜头；若需要真实 360° 动态旋转请调用{'配套转盘视频 ' + (companions.get('turntable_webm') or companions.get('turntable_mp4', '')) if has_turn else '主包 ' + glb_rel + ' 离线渲染'}。",
        "when_to_use_zh": f"适合科普画中画插图、电商道具展示卡片、分镜板参考或作为「{zh}」三维包的可视化封面。",
        "avoid_when_zh": "本预览图为不透明方形底图（非 RGBA 透明抠图），直接叠于亮色视频上方需加圆角边框或改用透明 WebM 旋转版。",
        "narrative_role": "3d_preview_reference",
        "mood_tags": moods,
        "scene_tags": scenes,
        "genre_fit": genres,
        "contains_people": False,
        "contains_vocals": False,
        "compositing": {
            "mode": "direct_track",
            "has_alpha": False,
            "loopable": False,
            "recommended_gain_db": None,
            "ffmpeg_snippet": png_snip,
        },
        "measured_tech": png_tech,
    })
    return 4


def main() -> None:
    turn_index = build_turn_index()
    glbs = sorted(p for p in D05.iterdir() if p.is_file() and p.suffix.lower() == ".glb")
    with ThreadPoolExecutor(max_workers=8) as ex:
        counts = list(ex.map(lambda g: process_bundle(g, turn_index), glbs))
    print(f"[v13_meta_05_3d] Generated {sum(counts)} sidecars across {len(glbs)} 3D model bundles.")


if __name__ == "__main__":
    main()

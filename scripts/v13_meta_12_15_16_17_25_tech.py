#!/usr/bin/env python3
"""Generate per-asset .meta.json sidecars for 12_ (53), 15_ (37), 16_ (68), 17_ (72), 25_ (52) = 282 assets."""
from pathlib import Path
from typing import Any, Dict, List

from v13_meta_common import (
    ROOT,
    extract_zh_en_label,
    infer_tags,
    make_asset_id,
    write_sidecar,
)
from v13_meta_tech_parsers import (
    parse_ass_info,
    parse_comfy_wf_info,
    parse_fusion_info,
    parse_glsl_info,
    parse_html_studio_info,
    parse_json_db_info,
    parse_jsx_info,
    parse_markdown_info,
    parse_nle_xml_info,
    parse_py_cli_info,
    parse_shell_recipe_info,
    parse_srt_info,
)


def _base(
    p: Path,
    category: str,
    subcategory: str,
    asset_type: str,
    summary_zh: str,
    summary_en: str,
    director_zh: str,
    when_zh: str,
    avoid_zh: str,
    narrative_role: str,
    moods: List[str],
    scenes: List[str],
    genres: List[str],
    comp_mode: str,
    ff_snippet: str,
    tech: Dict[str, Any],
    has_alpha: bool = False,
    loopable: bool = False,
) -> Dict[str, Any]:
    rel = str(p.relative_to(ROOT))
    return {
        "schema_version": "1.0",
        "asset_id": make_asset_id(rel),
        "file_name": p.name,
        "relative_path": rel,
        "category": category,
        "subcategory": subcategory,
        "asset_type": asset_type,
        "summary_zh": summary_zh,
        "summary_en": summary_en,
        "ai_director_notes_zh": director_zh,
        "when_to_use_zh": when_zh,
        "avoid_when_zh": avoid_zh,
        "narrative_role": narrative_role,
        "mood_tags": moods,
        "scene_tags": scenes,
        "genre_fit": genres,
        "contains_people": False,
        "contains_vocals": False,
        "compositing": {
            "mode": comp_mode,
            "has_alpha": has_alpha,
            "loopable": loopable,
            "recommended_gain_db": None,
            "ffmpeg_snippet": ff_snippet,
        },
        "measured_tech": tech,
    }


def process_12() -> int:
    cat_dir = ROOT / "12_subtitle_styles_and_presets_字幕样式与剪辑预设"
    count = 0
    for p in sorted(cat_dir.iterdir()):
        if p.name.endswith(".meta.json") or p.name.startswith(".") or not p.is_file():
            continue
        rel = str(p.relative_to(ROOT))
        zh, en = extract_zh_en_label(p.name)
        ext = p.suffix.lower()
        moods, scenes, genres = infer_tags(p.name, extra_mood=["字幕排版", "视觉强调"])
        if ext == ".ass":
            tech = parse_ass_info(p)
            st0 = tech["styles"][0] if tech["styles"] else {}
            font_s = f"{st0.get('font', 'PingFang SC')} {st0.get('fontsize', '')}px"
            ff = f"ffmpeg -i input.mp4 -vf \"ass='{rel}'\" -c:v libx264 -pix_fmt yuv420p -c:a copy sub_burned.mp4"
            payload = _base(
                p, "12_subtitle_styles_and_presets", "ass_subtitle_preset", "subtitle_ass",
                f"ASS 动态字幕样式预设「{zh}」，画布 {tech['play_res_x']}x{tech['play_res_y']}，含 {tech['style_count']} 套样式（主字体 {font_s}）与 {tech['dialogue_line_count']} 条示例对白。",
                f"ASS kinetic subtitle preset ({en}), PlayRes {tech['play_res_x']}x{tech['play_res_y']}, {tech['style_count']} styles ({font_s}), {tech['dialogue_line_count']} sample lines.",
                f"标题说明：{tech['comment_title'] or zh}。支持直接替换 [Events] 对白或用 16_/tools/srt_to_ass_kinetic_upgrader.py 批量升级任意 SRT。",
                f"需要用 FFmpeg 硬件/软件烧录「{zh}」高辨识度描边或动态字效时直接调用。",
                "烧录前确保目标视频分辨率与 PlayRes 比例一致（9:16 或 16:9），且本机已安装对应中文字体。",
                "subtitle_styling", moods, scenes, genres, "subtitle_burn_in", ff, tech, has_alpha=True
            )
        elif ext == ".srt":
            tech = parse_srt_info(p)
            ff = f"ffmpeg -i input.mp4 -vf \"subtitles='{rel}':force_style='FontName=PingFang SC,FontSize=24'\" -c:v libx264 -pix_fmt yuv420p -c:a copy srt_burned.mp4"
            payload = _base(
                p, "12_subtitle_styles_and_presets", "srt_subtitle_sample", "subtitle_srt",
                f"SRT 配套标准时间轴字幕样本「{zh}」，含 {tech['cue_count']} 条时间码条目（{tech['first_timecode']} 至 {tech['last_end_timecode']}）。",
                f"Companion SRT timed subtitle template ({en}) with {tech['cue_count']} cues ({tech['first_timecode']} -> {tech['last_end_timecode']}).",
                f"示例首句：{'; '.join(tech['sample_text']) or '标准字幕条'}。可直接导入剪映/PR/达芬奇或与同前缀 .ass/.json 样式联用。",
                f"作为「{zh}」时间轴字幕测试样本或批量替换为实际台词的 SRT 模板。",
                "纯 SRT 不保留复杂 ASS 卡拉OK动效与双层描边，精细动画请优先使用同名前缀 `.ass` 文件。",
                "subtitle_styling", moods, scenes, genres, "subtitle_burn_in", ff, tech, has_alpha=True
            )
        elif ext == ".json":
            tech = parse_json_db_info(p)
            title = tech.get("title") or zh
            ff = f"python3 16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/tools/srt_to_ass_kinetic_upgrader.py --srt input.srt --preset '{rel}' --output styled.ass"
            payload = _base(
                p, "12_subtitle_styles_and_presets", "subtitle_spec_json", "preset_json",
                f"JSON 结构化字幕/烧录样式规范「{title}」，键集 {', '.join(tech.get('top_level_keys', [])[:6])}，供自动化脚本与程序化排版直接解析。",
                f"Structured JSON subtitle/burn-in style spec ({en}, keys: {', '.join(tech.get('top_level_keys', [])[:6])}).",
                "完整定义字号、色值、描边、安全边距或 FFmpeg 一键合成配方，供 AI Agent 与 Python CLI 零手工配置读取。",
                f"程序化生成 ASS/Remotion 字幕样式或批量读取「{title}」设计 Token 时加载。",
                "JSON 为参数规范文件，不可直接作为字幕流输入 FFmpeg，需通过脚本转译为 ASS 或滤镜参数。",
                "subtitle_styling", moods, scenes, genres, "subtitle_preset_spec", ff, tech
            )
        else:
            tech = parse_markdown_info(p)
            ff = f"# Inspect FFmpeg ASS+LUT+Audio burn-in recipes in '{rel}' before batch mastering"
            payload = _base(
                p, "12_subtitle_styles_and_presets", "subtitle_recipe_md", "markdown_template",
                f"FFmpeg 字幕烧录+LUT调色+音频混流一站式配方手册《{tech['title']}》，共 {tech['line_count']} 行、{tech['code_blocks']} 段可直接执行命令。",
                f"FFmpeg one-shot ASS burn-in, LUT grading, and audio muxing recipe guide ({tech['title']}), {tech['code_blocks']} runnable command blocks.",
                f"涵盖章节：{' / '.join(tech['top_headings'][:6])}。AI 剪辑 Agent 可直接复用其中的滤镜链顺序避免字幕被 LUT 偏色。",
                "当需要一步将字幕、调色 LUT 与混音音频合成交付成片时查阅本配方。",
                "注意遵循先 LUT 调色后烧录 ASS 字幕的滤镜顺序，防止 LUT 污染字幕纯色。",
                "editorial_blueprint", moods, scenes, genres, "reference_only", ff, tech
            )
        write_sidecar(p, payload)
        count += 1
    return count


def process_15() -> int:
    cat_dir = ROOT / "15_ai_prompt_and_storyboard_vault_通用提示词与分镜宝典"
    count = 0
    for p in sorted(cat_dir.iterdir()):
        if p.name.endswith(".meta.json") or p.name.startswith(".") or not p.is_file():
            continue
        rel = str(p.relative_to(ROOT))
        zh, en = extract_zh_en_label(p.name)
        if p.suffix.lower() == ".json":
            tech = parse_json_db_info(p)
            rec_n = tech.get("record_count", 0)
            title = tech.get("title") or tech.get("pack_name") or p.stem
            moods, scenes, genres = infer_tags(f"{p.name} {title}", extra_mood=["结构化知识库", "批量检索"])
            ff = f"python3 -c \"import json; d=json.load(open('{rel}')); print(len(d['{tech.get('record_list_key', 'items')}']))\""
            payload = _base(
                p, "15_ai_prompt_and_storyboard_vault", "prompt_bank_json", "structured_json_db",
                f"结构化 AI 分镜/提示词数据库「{title}」，共收录 {rec_n} 条可检索记录（列表键 `{tech.get('record_list_key')}`，单条字段 {', '.join(tech.get('record_sample_keys', [])[:5])}）。",
                f"Structured JSON AI prompt/storyboard database ({title}) containing {rec_n} queryable records under '{tech.get('record_list_key')}'.",
                f"AI 编导 Agent 可直接按题材/引擎/镜头类型检索本库 {rec_n} 条结构化记录，驱动生图/生视频/拟音批量生产，全程严禁硬编码虚构字段。",
                f"需要自动化批量抽取「{title}」分镜蓝图、提示词或拟音 Cue 表时直接程序读取。",
                "大体积 JSON 建议按索引或条件过滤读取，避免一次性全文塞入上下文窗口。",
                "editorial_blueprint", moods, scenes, genres, "reference_only", ff, tech
            )
        else:
            tech = parse_markdown_info(p)
            moods, scenes, genres = infer_tags(f"{p.name} {tech['title']} {' '.join(tech['top_headings'][:5])}")
            ff = f"# Prompt & storyboard vault ({rel}); read outline via: grep '^#' '{rel}'"
            payload = _base(
                p, "15_ai_prompt_and_storyboard_vault", "prompt_vault_md", "prompt_vault_md",
                f"AI 分镜与提示词宝典《{tech['title']}》，包含 {tech['heading_count']} 个章节、{tech['line_count']} 行空镜/运镜/节奏实战模板。",
                f"AI prompt & storyboard vault markdown ({en}: {tech['title']}), {tech['heading_count']} sections, {tech['line_count']} lines.",
                f"核心章节：{' / '.join(tech['top_headings'][:6])}。可直接抽取空镜提示词、首尾帧运镜描述与三幕式剪辑节奏表。",
                f"策划与编写「{zh}」题材的 AI 视频生成提示词、分镜脚本与镜头语言时直接参考。",
                "本文件为提示词/分镜文档宝典，不包含人物设定，引用时请按实际画面比例补充分辨率参数。",
                "editorial_blueprint", moods, scenes, genres, "reference_only", ff, tech
            )
        write_sidecar(p, payload)
        count += 1
    return count


def process_16() -> int:
    cat_dir = ROOT / "16_comfyui_and_automation_workflows_本地工作流与剪辑自动化"
    count = 0
    for p in sorted(cat_dir.rglob("*")):
        if not p.is_file() or "__pycache__" in p.parts:
            continue
        if p.name.endswith(".meta.json") or p.name.startswith(".") or p.suffix.lower() == ".pyc":
            continue
        rel = str(p.relative_to(ROOT))
        zh, en = extract_zh_en_label(p.name)
        ext = p.suffix.lower()
        moods, scenes, genres = infer_tags(p.name, extra_mood=["自动化流水线", "工程提效"])
        if ext == ".json":
            tech = parse_comfy_wf_info(p)
            ff = f"# Load '{rel}' in local ComfyUI (http://127.0.0.1:8188) on Apple Silicon MPS"
            payload = _base(
                p, "16_comfyui_and_automation_workflows", "comfyui_workflow_json", "comfyui_workflow",
                f"Apple Silicon (Mac MPS) ComfyUI 工作流「{p.stem}」，共 {tech['node_count']} 个节点、{tech['link_count']} 条连线，核心节点 {', '.join(tech['node_types'][:5])}。",
                f"Mac MPS ComfyUI workflow JSON ({p.stem}) with {tech['node_count']} nodes and {tech['link_count']} links ({', '.join(tech['node_types'][:4])}).",
                f"引用模型权重：{', '.join(tech['referenced_models']) or '按本机模型目录选择'}；已适配 macOS MPS（无 CUDA 专属 SageAttention/triton 依赖）。",
                f"在本机 ComfyUI 执行「{p.stem}」对应的文生图、图生视频、重打光、去物或超分批量流程时导入。",
                "运行前请先核对本机 ComfyUI `models/` 目录中模型文件名是否与工作流权重名一致，防止 Missing Model 报错。",
                "automation_workflow", moods, scenes, genres, "pipeline_tool", ff, tech
            )
        elif ext == ".py":
            tech = parse_py_cli_info(p)
            flag_str = " ".join(tech["cli_flags"][:6])
            ff = f"python3 '{rel}' --help  # Key flags: {flag_str}"
            payload = _base(
                p, "16_comfyui_and_automation_workflows", "python_cli_tool", "cli_script_python",
                f"Python 剪辑自动化 CLI 工具 `{p.name}`：{tech['docstring_summary']}；支持参数 {flag_str or '--help'}。",
                f"Python editing automation CLI ({p.name}): {tech['docstring_summary']}; CLI flags: {flag_str}.",
                f"核心函数：{', '.join(tech['top_functions'][:6])}；全部解析 CLI 参数：{', '.join(tech['cli_flags'])}。AI Agent 可直接命令行调度实现零手工批量后期。",
                f"需要命令行批量自动化执行 `{p.stem}` 对应后期工序（Ken Burns、安全区封面、响度标准化、自动闪避、剪映草稿等）时调用。",
                "调用前务必先运行 `--help` 确认必填输入输出路径，避免覆盖原始母带文件。",
                "automation_workflow", moods, scenes, genres, "pipeline_tool", ff, tech
            )
        elif ext == ".jsx":
            tech = parse_jsx_info(p)
            ff = f"# Run in Adobe After Effects: File -> Scripts -> Run Script File -> '{rel}'"
            payload = _base(
                p, "16_comfyui_and_automation_workflows", "after_effects_jsx", "nle_script_jsx",
                f"After Effects ExtendScript 自动化脚本 `{p.name}`（ES3/ES5 严格兼容）：{tech['header_description'][:100]}。",
                f"Adobe After Effects ExtendScript ({p.name}, ES3/ES5): {tech['header_description'][:140]}.",
                f"包含脚本函数：{', '.join(tech['functions'][:6]) or 'IIFE 主入口'}。在 AE 中一键执行批量导包、构图重构、卡点闪切或字幕条搭建。",
                f"在 Adobe After Effects 工程中需要一键批量完成 `{p.stem}` 重复搭建工序时运行。",
                "严禁改写为 ES6 let/const/箭头函数语法，否则旧版 ExtendScript 引擎会报语法错；不可用 FFmpeg 执行。",
                "automation_workflow", moods, scenes, genres, "pipeline_tool", ff, tech
            )
        elif ext == ".setting":
            tech = parse_fusion_info(p)
            params = ", ".join(tech["exposed_parameters"][:6])
            ff = f"# Copy '{rel}' into DaVinci Resolve Fusion Templates/Edit/Effects/ and apply macro '{tech['macro_name']}'"
            payload = _base(
                p, "16_comfyui_and_automation_workflows", "davinci_fusion_macro", "fusion_macro",
                f"DaVinci Resolve Fusion 节点宏 `{tech['macro_name']}`（「{zh}」），开放 {len(tech['exposed_parameters'])} 个可调参数：{params or '默认控件'}。",
                f"DaVinci Resolve Fusion MacroOperator '{tech['macro_name']}' ({en}) exposing parameters: {params}.",
                f"内部节点拓扑包含：{', '.join(tech['internal_nodes'][:6])}。拖拽至 Fusion 节点图或放入 Edit/Effects 模板目录即可在剪辑页直接调参。",
                f"在达芬奇（DaVinci Resolve）后期调色或包装流程中快速套用「{zh}」效果时加载。",
                "本文件为 DaVinci Resolve Fusion 专用 Lua 表格宏，不适用于 Premiere/FFmpeg 直接解析。",
                "automation_workflow", moods, scenes, genres, "pipeline_tool", ff, tech
            )
        elif ext == ".xml":
            tech = parse_nle_xml_info(p)
            ff = f"# Import FCP7/XMEML timeline '{rel}' into Premiere Pro / DaVinci Resolve ({tech['width']}x{tech['height']} @ {tech['timebase_fps']}fps, {tech['duration_sec']}s)"
            payload = _base(
                p, "16_comfyui_and_automation_workflows", "nle_xml_timeline", "nle_timeline_xml",
                f"跨软件 NLE 时间线模板（{tech['xml_schema']}）「{tech['sequence_name']}」，{tech['width']}x{tech['height']} @ {tech['timebase_fps']}fps，总长 {tech['duration_sec']}s，含 {tech['video_tracks']} 视频轨/{tech['audio_tracks']} 音频轨/{tech['clip_items']} 片段占位。",
                f"Cross-NLE {tech['xml_schema']} timeline template '{tech['sequence_name']}' ({tech['width']}x{tech['height']} @ {tech['timebase_fps']}fps, {tech['duration_sec']}s, {tech['video_tracks']}V/{tech['audio_tracks']}A tracks).",
                "标准 XMEML v5 时间线骨架，可直接导入 Premiere Pro / DaVinci Resolve / Final Cut，替换占位素材即可复用整套节奏与轨道结构。",
                f"需要快速搭建「{zh}」标准多轨剪辑工程、卡点蒙太奇或四轨母带总线时导入。",
                "导入后需在 NLE 中重新链接实际媒体文件（Relink Media），切勿直接导出未替换的离线占位轨。",
                "automation_workflow", moods, scenes, genres, "pipeline_tool", ff, tech
            )
        else:
            tech = parse_markdown_info(p)
            ff = f"# Workflow documentation ({rel}); inspect via: head -n 80 '{rel}'"
            payload = _base(
                p, "16_comfyui_and_automation_workflows", "documentation_md", "documentation",
                f"本地工作流与 NLE 自动化使用手册《{tech['title']}》，包含 {tech['heading_count']} 章节与 {tech['code_blocks']} 个操作示例。",
                f"Local workflow & NLE automation guide ({tech['title']}), {tech['heading_count']} sections, {tech['code_blocks']} code examples.",
                f"覆盖主题：{' / '.join(tech['top_headings'][:6])}。首次部署 ComfyUI MPS 或批量调用 NLE 脚本前优先查阅。",
                "排查 Apple Silicon ComfyUI 节点依赖或查阅 AE/Fusion/XML/Python 工具集成步骤时阅读。",
                "参考说明文档，不直接进入媒体渲染轨道。",
                "editorial_blueprint", moods, scenes, genres, "reference_only", ff, tech
            )
        write_sidecar(p, payload)
        count += 1
    return count


def process_17() -> int:
    cat_dir = ROOT / "17_html5_webgl_motion_templates_交互式动态视觉模板"
    count = 0
    for p in sorted(cat_dir.glob("*.html")):
        rel = str(p.relative_to(ROOT))
        zh, en = extract_zh_en_label(p.name)
        tech = parse_html_studio_info(p)
        eng = tech["render_engine"]
        exps = ", ".join(tech["export_capabilities"])
        subcat = "html5_webgl_studio" if "WebGL" in eng else "html5_canvas_studio"
        moods, scenes, genres = infer_tags(f"{p.name} {tech['html_title']}", extra_mood=["交互实时渲染", "零CDN离线"])
        ff = (
            f"# Open '{rel}' in Chrome/Safari to configure & export WebM/PNG, then transcode/overlay:\n"
            f"ffmpeg -i main.mp4 -c:v libvpx-vp9 -i exported_studio.webm "
            f"-filter_complex \"[0:v][1:v]overlay=0:0\" -c:v libx264 -pix_fmt yuv420p final_out.mp4"
        )
        payload = _base(
            p, "17_html5_webgl_motion_templates", subcat, "interactive_html5_studio",
            f"零 CDN 离线 {eng} 交互式视觉工作室《{tech['html_title']}》，内置 {tech['control_input_count']} 个调参控件与 {tech['button_count']} 个操作按钮，支持 {exps}。",
            f"Zero-CDN offline {eng} interactive motion studio ({en}: {tech['html_title']}), {tech['control_input_count']} parameter controls, {tech['button_count']} buttons, exports: {exps}.",
            f"按钮交互包括：{', '.join(tech['sample_buttons'][:6]) or '参数预设与录制导出'}。可直接通过预览网关或本地浏览器打开实时修改文案/配色/速度并录制 WebM/PNG 资产回流剪辑时间线。",
            f"需要在线自定义文字、颜色、节奏并即时生成「{zh}」专属动态包装或转场视频时打开使用。",
            "HTML5 交互模板需在浏览器（或无头 Playwright）渲染录制后导出视频/图片，不可将 .html 文件直接传入 FFmpeg。",
            "interactive_generator", moods, scenes, genres, "browser_render_export", ff, tech,
            has_alpha=("Alpha" in exps), loopable=True
        )
        write_sidecar(p, payload)
        count += 1
    return count


def process_25() -> int:
    cat_dir = ROOT / "25_glsl_shaders_and_ffmpeg_filters_着色器与FFmpeg特效预设库"
    count = 0
    for p in sorted(cat_dir.iterdir()):
        if p.name.endswith(".meta.json") or p.name.startswith(".") or not p.is_file():
            continue
        rel = str(p.relative_to(ROOT))
        zh, en = extract_zh_en_label(p.name)
        ext = p.suffix.lower()
        moods, scenes, genres = infer_tags(p.name, extra_mood=["GPU着色器" if ext == ".glsl" else "命令行滤镜"])
        if ext == ".glsl":
            tech = parse_glsl_info(p)
            unifs = ", ".join(tech["uniforms"][:8])
            ff = (
                f"# Render GLSL ({tech['glsl_version']}) '{rel}' via WebGL2 host or ffmpeg gltransition/shader harness; "
                f"Uniforms: {unifs}"
            )
            payload = _base(
                p, "25_glsl_shaders_and_ffmpeg_filters", "glsl_fragment_shader", "glsl_shader",
                f"GLSL ({tech['glsl_version']}) 片元后处理着色器「{tech['header_description'][:90]}」，暴露 {tech['uniform_count']} 个标准 Uniform：{unifs}。",
                f"GLSL ({tech['glsl_version']}) fragment post-processing shader ({p.stem}) exposing {tech['uniform_count']} uniforms: {unifs}.",
                f"标准 Uniform 接口 `{unifs}`，可直接挂载进 17_ WebGL2 工作室、ShaderToy/OBS ShaderFilter 或自研 WebGL 视频渲染管线实时调参。",
                f"为视频画面施加实时 GPU 级「{p.stem}」光学/风格化/畸变后处理特效时加载。",
                "严格使用 GLSL ES 3.00 (`#version 300 es`) 语法；导入旧版 WebGL1 或 GLSL 120 宿主前需转换 `in/out` 与 `texture()` 声明。",
                "gpu_post_effect_shader", moods, scenes, genres, "shader_post_fx", ff, tech, loopable=True
            )
        elif ext == ".sh":
            tech = parse_shell_recipe_info(p)
            ff = f"bash '{rel}' input.mp4 output.mp4  # {tech['cli_usage']}"
            payload = _base(
                p, "25_glsl_shaders_and_ffmpeg_filters", "ffmpeg_filter_recipe_sh", "shell_recipe",
                f"可执行 FFmpeg 特效/母带处理 Bash 脚本 `{p.name}`：{tech['description'][:100]}；用法：`{tech['cli_usage']}`。",
                f"Executable FFmpeg Bash filter recipe ({p.name}): {tech['description'][:140]}; usage: {tech['cli_usage']}.",
                f"支持环境变量覆写：{', '.join(tech['env_overrides']) or 'FFMPEG_BIN'}；内置核心滤镜链：`{tech['ffmpeg_filter_snippets'][0] if tech['ffmpeg_filter_snippets'] else 'ffmpeg filtergraph'}`。",
                f"在命令行/CI/AI Agent 流水线中一键复现 `{p.stem}` 广播级视音频后期处理时直接调用。",
                "执行前确保已安装 `/opt/homebrew/bin/ffmpeg`（或通过 `FFMPEG_BIN` 环境变量指向自定义 FFmpeg），并指定独立输出路径防止原地覆盖。",
                "cli_finishing_pipeline", moods, scenes, genres, "cli_filter_chain", ff, tech
            )
        elif ext == ".json":
            tech = parse_json_db_info(p)
            ff = f"python3 -c \"import json; d=json.load(open('{rel}')); print('recipes:', d.get('total_recipes'))\""
            payload = _base(
                p, "25_glsl_shaders_and_ffmpeg_filters", "shader_catalog_json", "structured_json_db",
                f"FFmpeg 特效与母带配方结构化目录 JSON（共 {tech.get('total_recipes', tech.get('record_count', 0))} 条可执行脚本索引），便于 AI Agent 按场景自动选型。",
                f"Structured catalog JSON indexing {tech.get('total_recipes', tech.get('record_count', 0))} FFmpeg filter recipes in category 25_.",
                f"平台适配：{tech.get('platform', 'macOS')}；包含全部 20 条 `.sh` 滤镜配方的输入参数、场景标签与输出规格。",
                "AI 剪辑 Agent 自动检索适合当前镜头的 FFmpeg 滤镜脚本配方时优先查询本索引。",
                "本文件为索引元数据，实际音视频处理请调用其中指向的具体 `ffmpeg_*.sh` 脚本。",
                "editorial_blueprint", moods, scenes, genres, "reference_only", ff, tech
            )
        else:
            tech = parse_markdown_info(p)
            ff = f"# Shader & FFmpeg recipe manual ({rel}); inspect via: head -n 80 '{rel}'"
            payload = _base(
                p, "25_glsl_shaders_and_ffmpeg_filters", "documentation_md", "documentation",
                f"GLSL 着色器与 FFmpeg 滤镜库使用指南《{tech['title']}》，涵盖 {tech['heading_count']} 个章节与完整集成范例。",
                f"GLSL shader & FFmpeg filter preset usage guide ({tech['title']}), {tech['heading_count']} sections.",
                f"核心章节：{' / '.join(tech['top_headings'][:6])}。详细说明标准 Uniform 约定、OBS/WebGL2 加载方式及 macOS FFmpeg 参数调优。",
                "首次接入 25_ 目录下的 `.glsl` 着色器或批量编排 `.sh` 滤镜链时查阅。",
                "纯文档说明文件，不可直接作为着色器或脚本执行。",
                "editorial_blueprint", moods, scenes, genres, "reference_only", ff, tech
            )
        write_sidecar(p, payload)
        count += 1
    return count


def main() -> None:
    c12 = process_12()
    c15 = process_15()
    c16 = process_16()
    c17 = process_17()
    c25 = process_25()
    print(
        f"[v13_meta_12_15_16_17_25_tech] DONE: 12_={c12}, 15_={c15}, 16_={c16}, "
        f"17_={c17}, 25_={c25}, subtotal={c12+c15+c16+c17+c25}"
    )


if __name__ == "__main__":
    main()

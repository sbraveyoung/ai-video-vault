# Vault 85 — SSML 韵律语法与 `48_` 口播气口微停顿节奏工程手册
# SSML Prosody Syntax & Category 48 Voiceover Micro-Pause Rhythm Engineering

> **适用域与合规红线 / Scope & Guardrails**：AI 剪辑成片之所以听起来“像机器念稿”，90% 并非合成器音色缺陷，而是缺少**微停顿气口（Micro-Pause Budget）、语速梯度（CPM/WPM Slope）与声画节拍锚定**。本手册系统拆解 `48_ai_voiceover_pacing_and_narration_templates_AI配音口播气口与台词节奏模板库`（72 项资产：48 份导演口播模板 + 24 份机器可执行 `vo_prosody_*.json`），严格恪守零人声素材库红线（`contains_people: false`、`contains_vocals: false`）：库内仅提供精确的时间窗、SSML 标注与 `[VO_SLOT]` 避让参数，由外部 TTS 或真人录音在最终混音阶段接入。

---

## 一、口播气口微停顿量化预算模型（Micro-Pause Budget Matrix）

不同题材对标点停顿、呼吸吸气与悬念真空的毫秒容差截然不同。调用外部 TTS（支持 W3C SSML `<break>` / `<prosody>` / `<emphasis>`）前，必须先从 `48_` 对应 `vo_prosody_*.json` 提取以下五档微停顿参数：

| 题材风格 | 逗号停顿 (`comma`) | 句号停顿 (`period`) | 换段气口 (`paragraph`) | 反转真空 (`twist_silence`) | 中文语速 (`cpm_zh`) | 实盘参数包与蓝图 (`48_`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **都市悬疑反转 (`9:16`)** | `140 ms` | `350 ms` | `600 ms` | `1200 ms` | `255–285` (`+8%`) | `48_ai_voiceover_pacing_and_narration_templates_AI配音口播气口与台词节奏模板库/vo_prosody_01_urban_suspense_twist_9x16.json` · `48_ai_voiceover_pacing_and_narration_templates_AI配音口播气口与台词节奏模板库/vo_template_01_suspense_golden_3s_twist_hook.md` |
| **古风权谋冷峻 (`9:16`)** | `220 ms` | `480 ms` | `850 ms` | `1100 ms` | `200–225` (`-6%`) | `48_ai_voiceover_pacing_and_narration_templates_AI配音口播气口与台词节奏模板库/vo_prosody_02_palace_intrigue_cold_9x16.json` · `48_ai_voiceover_pacing_and_narration_templates_AI配音口播气口与台词节奏模板库/vo_template_02_palace_intrigue_cold_narration.md` |
| **刑侦证物细读 (`9:16`)** | `180 ms` | `420 ms` | `720 ms` | `1000 ms` | `225–250` (`+0%`) | `48_ai_voiceover_pacing_and_narration_templates_AI配音口播气口与台词节奏模板库/vo_prosody_07_forensic_case_file_9x16.json` · `48_ai_voiceover_pacing_and_narration_templates_AI配音口播气口与台词节奏模板库/vo_template_37_forensic_clue_micro_pause_grid.md` |
| **高奢材质制表 (`9:16`)** | `260 ms` | `560 ms` | `950 ms` | `900 ms` | `175–205` (`-10%`) | `48_ai_voiceover_pacing_and_narration_templates_AI配音口播气口与台词节奏模板库/vo_prosody_19_luxury_horology_craft_9x16.json` · `48_ai_voiceover_pacing_and_narration_templates_AI配音口播气口与台词节奏模板库/vo_template_34_luxury_watch_craft_macro_calm_narration.md` |
| **硬核光学与财经 (`16:9`)** | `160 ms` | `380 ms` | `680 ms` | `750 ms` | `245–270` (`+4%`) | `48_ai_voiceover_pacing_and_narration_templates_AI配音口播气口与台词节奏模板库/vo_prosody_23_optics_course_module_16x9.json` · `48_ai_voiceover_pacing_and_narration_templates_AI配音口播气口与台词节奏模板库/vo_template_41_optics_physics_analogy_rhythm.md` |
| **治愈慢电影读信 (`16:9`)** | `340 ms` | `780 ms` | `1400 ms` | `1600 ms` | `145–175` (`-18%`) | `48_ai_voiceover_pacing_and_narration_templates_AI配音口播气口与台词节奏模板库/vo_prosody_15_slow_cinema_essay_16x9.json` · `48_ai_voiceover_pacing_and_narration_templates_AI配音口播气口与台词节奏模板库/vo_template_08_healing_slow_letter_monologue.md` |

---

## 二、W3C SSML 导演标定规范与三段式变速钩子

黄金 3 秒冷开场与中段反转严禁使用平直单速语流，推荐采用 **“前快、中沉、反转前真空”** 三段式 SSML 编排：

1. **Hook 压迫加速（`0.0–2.4 s`）**：将 `<prosody rate="+10%..+12%" pitch="-1.5st">` 施加在首句主谓之间，关键词外包 `<emphasis level="strong">`，句尾强制写入 `<break time="350ms"/>` 留给剪辑引擎触发 `41_` 道具重击或切镜。
2. **Whisper 压低蓄势（反转前 `3–4 s`）**：切入低语压缩区 `<prosody rate="-22%" pitch="-2st" volume="-6dB">`，并在揭示句之前预留 `<break time="1200ms"/>`（同步把 `40_` 四轨配乐切至真空断奏或压至 `-30 dB`），再配合 `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_12_反转寂静真空急刹_PlotTwistVacuumCutoff_120bpm_4s.wav` 形成物理级听觉急刹。
3. **跨镜头气口防撞线**：每个镜头首尾强制预留 **`0.55–0.70 s` 安全缓冲**（`VO_start >= shot_start + 0.6s`，`VO_end <= shot_end - 0.55s`），确保转场切点与拟音瞬态绝不被语音辅音遮蔽。

---

## 三、外部干声与 `48_` + `36_` + `28_` 自动化对齐与侧链混音管线

当外部 TTS / 录音棚交付 `vo_dry.wav` 后，严禁直接硬叠在配乐上；必须执行 **85 Hz 高通 → 房间 IR 空间融合 → `-15 LUFS` 校准 → 动态人声槽避让** 四步管线：

```bash
export ROOT=/Users/sbraveyoung/Downloads/AI/video
export PY=/Users/sbraveyoung/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/bin/python
export FFMPEG=/opt/homebrew/bin/ffmpeg

# 1. 解析 48_ 韵律配置中的语速、气口与关联声场资产路径
$PY -B -c "
import json
p = json.load(open('$ROOT/48_ai_voiceover_pacing_and_narration_templates_AI配音口播气口与台词节奏模板库/vo_prosody_01_urban_suspense_twist_9x16.json'))
print('CPM:', p['cpm_zh_target'], 'Pause:', p['pause_budget_ms'])
print('IR:', p['recommended_ir_path'])
print('VoiceBed:', p['voice_pocket_mix_path'])
"

# 2. 外部干声空间卷积贴合（18% 湿声）+ R128 -15 LUFS 人声母带规范化
$FFMPEG -y \
  -i /tmp/external_vo_dry.wav \
  -i "$ROOT/36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_05_concrete_interrogation_0.85s.wav" \
  -filter_complex "\
    [0:a]highpass=f=85,compand=attacks=0.015:decays=0.18:points=-80/-80|-24/-24|-12/-16|0/-12[dry];\
    [dry][1:a]afir=dry=10:wet=2[wet];\
    [dry][wet]amix=inputs=2:weights='1 0.18':normalize=0,\
    loudnorm=I=-15:TP=-1.5:LRA=7[vo]" \
  -map "[vo]" -ar 48000 -ac 2 -c:a pcm_s16le /tmp/vo_spatial_master.wav

# 3. 联动 16_ 自动侧链避让工具与 28_ 预挖人声槽铺底混音
$PY -B "$ROOT/16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/tools/smart_bgm_sfx_autoducker.py" \
  --voice /tmp/vo_spatial_master.wav \
  --bgm "$ROOT/28_genre_sound_kits_and_mixes_分题材成套配乐混音包/mix_01_都市悬疑人声槽混音_UrbanSuspenseVoiceBed_60s.wav" \
  --output /tmp/mixed_vo_bgm_48k.wav
```

---

## 四、字幕换行与 `12_` 动效样式同步约束

1. **竖屏 12 字红线**：`9:16` 竖屏单行字幕严禁超过 `12` 个中文汉字（英文 `38` 字符），单条停留时长锁定 `0.8–3.2 s`，与 `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_07_悬疑惊悚红黑冲击标题_9x16.ass` 或 `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_33_刑侦卷宗打字高亮_9x16.ass` 严格对齐。
2. **反转真空必清屏**：在 `twist_silence`（`>= 1000 ms`）期间必须将 `clear_during_twist_silence` 置为 `true`，屏幕清空文字让观众全部注意力聚焦在 `27_` 线索特写与空间底噪上。
3. **多集批量节奏锁**：短剧连载直接复用 `48_ai_voiceover_pacing_and_narration_templates_AI配音口播气口与台词节奏模板库/vo_prosody_24_dual_narrator_commentator_16x9.json` 或 `48_ai_voiceover_pacing_and_narration_templates_AI配音口播气口与台词节奏模板库/vo_template_48_dual_voice_narrator_commentator_grid.md`，避免不同集数忽快忽慢导致观众听觉疲劳。

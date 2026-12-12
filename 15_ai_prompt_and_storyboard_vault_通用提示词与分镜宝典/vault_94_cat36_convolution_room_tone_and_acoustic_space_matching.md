# Vault 94 — `36_` 真实空间卷积混响（IR）与多维环境底噪（Room Tone）声场匹配手册
# Category 36 Convolution Room-Tone & Acoustic Space Matching

> **适用域与合规红线 / Scope & Guardrails**：把录音棚近讲干声（或合成 TTS 干声）直接盖在深宫大殿、钢铁金库、地下隧道或暴雨医院长廊的空镜上，大脑会在 0.2 秒内判定“声音贴在玻璃外面、人不在画面里”。解决“声画两张皮”的唯一电影级工程解，就是用 **真实空间脉冲响应卷积（Convolution Reverb IR）+ 连续空间底噪（Room Tone）** 重建三维声学物理场。本库 `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场` 内置 **48 支 48 kHz Stereo 无损音频（16 支实测真立体声房间脉冲响应 `ir_01..16_*.wav` + 32 支 30s 无缝循环场景空间底噪 `scape_01..32_*.wav`）**，并与 `16_` 卷积工具无缝联动（严格零人声：`contains_people: false`、`contains_vocals: false`）。

---

## 一、RT60 混响时长、预延迟与干湿比物理选型矩阵（`ir_01..16`）

**核心声学原则**：`RT60`（混响衰减 60 dB 所需秒数）决定空间体积感，`Pre-Delay`（预延迟毫秒数）决定声源离墙面的距离，**湿声比例（Wet Mix）严禁超标**——对白与旁白超过 `22%` 湿声就会糊掉辅音清晰度，仅在远景特效或梦境回声中才可拉至 `30–45%`。

| 空间体量分级 | `36_` 真立体声脉冲响应 (`ir_*.wav`) | RT60 时长 | 推荐 Pre-Delay | 口播推荐湿声 (`wet`) | 配套 `36_` 空间底噪 (`scape_*.wav`) |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **极紧致私密空间** | `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_01_tight_closet_0.35s.wav` · `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_03_podcast_wood_booth_0.50s.wav` | `0.35–0.50 s` | `4–8 ms` | `6%–10%` | `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_06_sunlit_apartment_30s.wav` |
| **室内冷硬密闭空间** | `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_05_concrete_interrogation_0.85s.wav` · `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_06_wooden_study_0.95s.wav` | `0.85–0.95 s` | `10–14 ms` | `10%–16%` | `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_04_noir_interrogation_room_30s.wav` · `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_14_mahogany_study_library_30s.wav` |
| **中大型长廊与厅堂** | `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_08_hospital_corridor_1.45s.wav` · `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_09_courthouse_hall_1.80s.wav` | `1.45–1.80 s` | `16–22 ms` | `12%–18%` | `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_02_night_hospital_corridor_30s.wav` · `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_03_grand_courtroom_30s.wav` |
| **金属金库与地下隧道** | `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_10_steel_bank_vault_2.10s.wav` · `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_11_subway_tunnel_2.40s.wav` | `2.10–2.40 s` | `22–28 ms` | `14%–20%` | `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_18_bank_vault_steel_door_30s.wav` |
| **宫廷大殿、大理石馆与巨型穹顶** | `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_13_museum_marble_rotunda_3.10s.wav` · `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_15_ancient_palace_courtyard_2.90s.wav` · `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_16_grand_cathedral_canyon_4.20s.wav` | `2.90–4.20 s` | `28–42 ms` | `8%–14%`（拟音可用 `22%`） | `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_15_crystal_banquet_hall_30s.wav` · `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_21_museum_marble_rotunda_30s.wav` |

---

## 二、Room Tone“防真空断层”连续铺底规范

1. **绝不出现数字死寂（`-inf dBFS`）**：剪辑切镜或反转静默时，即使把配乐完全拉掉，也必须在整场戏下方保留 **`-26..-22 dB`** 的连续 `36_` Room Tone（例如药房冷藏柜微嗡、博物馆大厅气流、雨夜窗台微雨）。正是这层极低的底噪，把干声对白、道具拟音与空镜焊在同一个物理房间里。
2. **切景声场交叉淡入淡出（L-Cut / J-Cut `0.6 s`）**：从室内书房切到室外雨夜站台（`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_19_snowy_train_platform_night_30s.wav`）时，两段底噪之间必须做 `0.5–0.8 s` 等功率交叉淡化（`acrossfade=d=0.6:c1=qsin:c2=qsin`），严禁硬切造成底噪“咔哒”阶跃。
3. **湿声高通去浑浊**：所有送入 `afir` 的干声务必先做 `85–120 Hz` 高通滤波，防止低频隆隆声在长 RT60 大厅中被卷积放大，污染贝斯轨与人声清晰度。

---

## 三、实测 CLI：使用 `16_` 卷积器自动水合侧车参数并叠合 Room Tone

本库 `16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/tools/ai_room_ir_convolver.py` 会自动读取 `ir_*.wav.meta.json` 中的 `recommended_wet_ratio` 与 `predelay_ms`，免去手动换算：

```bash
export ROOT=/Users/sbraveyoung/Downloads/AI/video
export PY=/Users/sbraveyoung/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/bin/python

# 1. 自动调用 16_ 空间卷积工具（--dry-run 检查完整 FFmpeg afir 命令，不修改原文件）
$PY -B "$ROOT/16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/tools/ai_room_ir_convolver.py" \
  --input "$ROOT/41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_06_法庭木槌双击落锤_CourtroomGavelDoubleSlam.wav" \
  --ir "$ROOT/36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_09_courthouse_hall_1.80s.wav" \
  --roomtone "$ROOT/36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_03_grand_courtroom_30s.wav" \
  --roomtone-db -24 \
  --output /tmp/gavel_in_courthouse_hall.wav \
  --dry-run

# 2. 查看内置全部 16 支 IR 的 RT60 与推荐湿声侧车参数
$PY -B -c "
import glob, json
for p in sorted(glob.glob('$ROOT/36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_*.wav.meta.json')):
    m = json.load(open(p))
    print(m['file_name'], 'wet=', m['compositing'].get('recommended_wet_ratio'), 'rt60=', m['measured_tech'].get('rt60_sec'))
"
```

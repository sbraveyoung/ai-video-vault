# Vault 70 — AI 配音口播韵律气口、房间脉冲卷积与人声槽闪避全链路（`48_` + `36_` + `28_`）
# End-to-End TTS Voiceover Prosody, Room-IR Placement & Voice-Pocket Ducking

> **适用域与合规红线 / Scope & Guardrails**：本手册打通 AI 语音合成（TTS）或外部真人口播进入无人物视觉素材库后的**全流程广播级混音工程**：从 `48_` **32 份口播节奏模板（`vo_template_01..32.md`）+ 16 份声学韵律规范（`vo_prosody_01..16.json`）**，到 `36_` **16 条真实立体声房间脉冲响应（`ir_01..16.wav`）** 与 **32 条空间底噪（`scape_01..32.wav`）** 的声学驻场，再到 `28_` **16 套预挖人声槽配乐（`mix_01..16_*.wav`）** 的零打架侧链闪避与 `-14 LUFS` 母带验收。素材库自身保持 `contains_vocals: false`。

---

## 一、为什么 90% 的 AI 配音听起来“像机器念稿”：三大声学与节奏病灶

即便使用最先进的神经网络 TTS，直接把干声贴到配乐上仍会立即暴露机械感，根源在于：
1. **气口停顿等距化**：标点停顿全部僵死在 `250 ms`，缺少悬念句前的 `420–650 ms` 呼吸留白与黄金 3 秒钩子的紧凑节奏（`4.8–5.6 字/秒`）。
2. **干声与空间“两层皮”**：画面在空旷法庭（`RT60 = 1.694 s`）或古老宫殿，配音却是消声室级别 0 ms 干声，人脑立刻识别为假音画分离。
3. **中频 1–3.5 kHz 频谱打架**：普通满编 BGM 在人声基频和齿音区能量过满，导致旁白发闷、听众在 10 秒内划走。

---

## 二、题材口播语速（`48_`）× 房间脉冲响应（`36_`）× 人声槽配乐（`28_`）黄金配置表

> 以下全部路径、RT60 与响度指标均经本库磁盘与 `.meta.json` 实盘核验：

| 内容题材 | `48_` 韵律规范 & 模板（实盘路径） | 推荐语速与停顿节奏 | `36_` 匹配脉冲响应 (IR) & 干湿比 | `28_` 预挖人声槽铺底 (`-20 LUFS`) |
| :--- | :--- | :--- | :--- | :--- |
| **都市悬疑反转 (9:16)** | `48_ai_voiceover_pacing_and_narration_templates_AI配音口播气口与台词节奏模板库/vo_prosody_01_urban_suspense_twist_9x16.json` · `vo_template_01_suspense_golden_3s_twist_hook.md` | `4.6–5.2 字/秒`；反转前气口 `520 ms` | `36_.../ir_05_concrete_interrogation_0.85s.wav` (`RT60=0.748s`, `Dry 84 / Wet 16`) | `28_genre_sound_kits_and_mixes_分题材成套配乐混音包/mix_01_都市悬疑人声槽混音_UrbanSuspenseVoiceBed_60s.wav` |
| **古风宫廷权谋 (9:16)** | `48_.../vo_prosody_02_palace_intrigue_cold_9x16.json` · `vo_template_02_palace_intrigue_cold_narration.md` | `3.4–4.0 字/秒`；冷峻句尾 `600 ms` | `36_.../ir_15_ancient_palace_courtyard_2.90s.wav` (`RT60=2.538s`, `Dry 80 / Wet 20`) | `28_.../mix_04_古风宫廷权谋人声槽混音_AncientPalaceVoiceBed_60s.wav` |
| **民国低沉故事 (9:16)** | `48_.../vo_prosody_03_republican_era_story_9x16.json` · `vo_template_03_republican_era_low_register_story.md` | `3.6–4.2 字/秒`；低音胸腔共鸣 | `36_.../ir_06_wooden_study_0.95s.wav` (`RT60=0.898s`, `Dry 82 / Wet 18`) | `28_.../mix_14_复古港风霓虹人声槽混音_RetroHongKongVoiceBed_60s.wav` |
| **宏观财经中视频 (16:9)** | `48_.../vo_prosody_12_macro_economics_longform_16x9.json` · `vo_template_17_macro_economics_longform_architecture.md` | `4.2–4.8 字/秒`；数字前后 `180 ms` 强调 | `36_.../ir_03_podcast_wood_booth_0.50s.wav` (`RT60=0.407s`, `Dry 90 / Wet 10`) | `28_.../mix_07_财经深度科普人声槽混音_FinanceExplainerVoiceBed_60s.wav` |
| **硬核科技拆解 (16:9)** | `48_.../vo_prosody_13_tech_principle_teardown_16x9.json` · `vo_template_18_hardcore_tech_principle_teardown.md` | `4.5–5.0 字/秒`；术语清晰断句 | `36_.../ir_03_podcast_wood_booth_0.50s.wav` (`RT60=0.407s`, `Dry 92 / Wet 8`) | `28_.../mix_08_科技硬件发布人声槽混音_TechKeynoteVoiceBed_60s.wav` |
| **慢电影治愈散文 (16:9)** | `48_.../vo_prosody_15_slow_cinema_essay_16x9.json` · `vo_template_24_slow_cinema_visual_essay_breathing_guide.md` | `2.6–3.2 字/秒`；段间留白 `1.5–2.8 s` | `36_.../ir_07_bamboo_tea_pavilion_1.10s.wav` (`RT60=0.902s`, `Dry 78 / Wet 22`) | `28_.../mix_09_治愈自然纪录人声槽混音_HealingNatureDocVoiceBed_60s.wav` |

---

## 三、人声干声处理与房间脉冲卷积（`afir`）四步工业链

将外部配音干声（`dry_vo.wav`，48 kHz 单声道或立体声）送入视频母带前，必须依次经过以下 4 个声学处理环节：

1. **前置清理（HPF + 去齿音 + 轻压缩）**：`highpass=f=90` 切除空调低频轰鸣；`acompressor=threshold=-18dB:ratio=3:attack=8:release=110` 稳定语流动态，防止轻声词被配乐吞没。
2. **房间脉冲响应卷积（`16_/tools/ai_room_ir_convolver.py`）**：使用 `36_` 真立体声 `ir_*.wav` 做低湿比卷积（解说旁白 `wet 0.08–0.14`，剧情独白 `wet 0.18–0.26`），并叠加 `pre_delay 12–22 ms` 保护辅音字头清晰度，让声音自然“站进场景空气里”。
3. **人声槽铺底（`28_`）零冲突对接**：`28_` 中全部 16 条 `mix_01..16_*.wav` 均已在 `1000–3500 Hz` 预挖 `-3.4 dB` 动态人声槽并标定至 **`-20.0 LUFS`**，因此可直接以 `0 dB` 原增益铺底，只需极轻度侧链闪避（`-3.5 dB` 压限）即可获得清晰通透的广播级播音厅听感。
4. **双遍 EBU R128 母带定型**：最终通过 `16_/tools/auto_episode_loudness_master_r128.py` 锁定平台目标（抖音/视频号竖屏 `-14 LUFS / -1.5 dBTP`，B站/视频号横屏 `-16 LUFS / -1.5 dBTP`）。

---

## 四、实测 CLI 管线：卷积驻场 → 侧链人声槽闪避 → R128 母带验收

```bash
export ROOT=/Users/sbraveyoung/Downloads/AI/video
export PY=/Users/sbraveyoung/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/bin/python
export FFMPEG=/opt/homebrew/bin/ffmpeg

# Step 1: 用本库工具将干声卷积进木质书房 IR + 同步铺入书房 30s 空间底噪（先 --dry-run 校验）
$PY -B "$ROOT/16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/tools/ai_room_ir_convolver.py" \
  -i /tmp/your_dry_vo.wav \
  --ir "$ROOT/36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_06_wooden_study_0.95s.wav" \
  --roomtone "$ROOT/36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_14_mahogany_study_library_30s.wav" \
  --dry 0.84 --wet 0.16 --pre-delay-ms 15 --roomtone-db -26 \
  -o /tmp/vo_in_study_room.wav --dry-run

# Step 2: 侧链闪避（Sidechain Ducking）——配音发声时自动把 28_ 铺底压低 4dB，停顿气口平滑回弹
$FFMPEG -y \
  -i "$ROOT/28_genre_sound_kits_and_mixes_分题材成套配乐混音包/mix_01_都市悬疑人声槽混音_UrbanSuspenseVoiceBed_60s.wav" \
  -i /tmp/vo_in_study_room.wav \
  -filter_complex "\
    [1:a]highpass=f=90,acompressor=threshold=-18dB:ratio=3:attack=8:release=110,asplit=2[vo_mix][vo_sc];\
    [0:a][vo_sc]sidechaincompress=threshold=0.03:ratio=3.5:attack=25:release=320:makeup=1[bgm_ducked];\
    [bgm_ducked][vo_mix]amix=inputs=2:duration=shortest:normalize=0,\
    alimiter=limit=-1.5dB:level=disabled,\
    loudnorm=I=-14:TP=-1.5:LRA=8[aout]" \
  -map "[aout]" -ar 48000 -ac 2 -c:a pcm_s16le /tmp/vo_mixed_master_r128.wav
```

---

## 五、气口与字幕时间轴联动法则（Prosody-to-Subtitle Lock）

1. **气口决定切镜点**：切忌在口播词语正中央切镜；最佳剪辑点应落在 `48_` 模板标定的呼吸气口（`pause_ms >= 220`）前 **`1–2 帧（33–66 ms）`**，视觉切换刚好引导下一句起音。
2. **字幕单行字数上限**：竖屏 9:16 字幕单行严格不超过 **11–13 个汉字**（避免遮挡右侧互动图标，参考 `21_/safe_01_抖音9比16全屏UI安全区遮罩_Douyin_9x16.png`）；横屏 16:9 单行不超过 **18–22 个汉字**。
3. **静默留白敢于留空**：在每集 45–90 秒中至少保留 **1–2 处 1.2–2.0 秒纯画面+拟音无口播段落**，给听众大脑吸收信息、放大反转张力。

# Script 61 — Ward 408 Monitor Signal / 408 病房监护仪信号

> **Genre**: Medical & Hospital Night-Shift Mystery (`9:16` · `54.0s` · `10` Shots · `30 fps` · `1080×1920`)  
> **Publish (`50_`)**: `50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/pub_profile_01_douyin_9x16_1080p30.json`  
> **VO Guide (`48_`)**: `48_ai_voiceover_pacing_and_narration_templates_AI配音口播气口与台词节奏模板库/vo_template_07_case_file_calm_forensic_statement.md`  
> **Compliance**: `contains_people: false`, `contains_vocals: false` — empty night-shift hospital sets, darkroom film archive, macro prop inserts, `[VO_SLOT]` cues.

## 1. Premise & Arc / 梗概与结构

- **ZH**：凌晨两点十四分，已于午间退房消杀的 408 特需病房突然向总台回传每分钟七十二次心率波形。空荡走廊、电梯直达记录、红光暗房里未归档的复查底片，与窗帘底座下的碎表扣，十镜拼出一场趁夜篡改病历的精密调包局。
- **EN**: At 02:14 AM, vacant VIP Ward 408 transmits a 72-bpm telemetry signal twelve hours after discharge. Silent teal halls, an elevator log, an unfiled red-darkroom X-ray, and a cracked wristwatch beneath the curtains reconstruct a midnight record-tampering plot without showing a single face.
- **Pacing**: `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_25_四十五秒短剧悬念绝杀_ShortDramaCliffhanger_45s_9x16.json` + `28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_01_都市悬疑成套配乐包_UrbanSuspenseKit.json`.

## 2. Look, Color & Audio Bus / 调色、配乐与声场

- **LUTs**: Primary `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_101_医院无菌冷青剧场调_HospitalSterileTeal.cube` (`0.76`); Reversal S07–S08 `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_76_冷峻刑侦法医临床低饱和调_ColdForensicClinical.cube` (`0.72`).
- **Grain & Subs**: `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_05_35mm钨丝500T暗夜胶片颗粒_35mm500TTungsten_9x16_4s.mp4` (`overlay_blend`, `0.20`); `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_19_悬疑打字机解密_9x16.ass`.
- **4-Stem Score (`40_`)**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_09_true_crime_investigation.json` (`100 BPM` / `F#m` — drums, bass, harmony_pad, lead_melody).
- **Ambience & IR (`36_`)**: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_02_night_hospital_corridor_30s.wav` (`-24 dB`), `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_01_vip_hospital_room_30s.wav`, IR `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_08_hospital_corridor_1.45s.wav` (`8%` wet).
- **Sonic Logo (`45_`)**: `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_19_心理脉冲回声渐隐_PsychologicalPulseEchoFade.wav` @ `50.2s`.

## 3. Shot-by-Shot Breakdown / 逐镜头分镜 (`10` Shots)

| Shot | Timecode | Visual Asset (See Sec. 4 Paths) | Curve (`32_`) & Graphics/Wipe (`35_`/`42_`/`44_`/`46_`) | Score (`40_`) & Foley (`33_`/`41_`) | `[VO_SLOT]` Direction & Line |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:05.0` (`5.0s`) | `broll_166` Night hospital teal corridor | `camcurve_07_cinematic_slow_push_in` · `hook_09` + `l3rd_alpha_13` (`WARD 408 · 02:14`) | `intro_hook` + `foley_72` sonar ping @ `0.4s` | `[VO_SLOT_01]` `00:00.6–00:04.5` (Hushed clinical hook): "凌晨两点十四分，空置十二小时的 408 病房，突然传回每分钟七十二次的心率波形。" |
| **S02** | `00:05.0–00:10.5` (`5.5s`) | `set_02` Hospital corridor night plate | `camcurve_10_cctv_micro_jitter_lock` · `camfx_alpha_02` CCTV red-dot reticle | `dialogue_voice_pocket` + `foley_53` corridor footsteps @ `6.2s` | `[VO_SLOT_02]` `00:05.5–00:10.0`: "住院部登记簿清清楚楚写着，床位中午就已退房消杀，整条东翼夜班无人刷卡。" |
| **S03** | `00:10.5–00:16.0` (`5.5s`) | `set_29` Modern elevator lobby | `camcurve_02_suspense_dolly_zoom_vertigo` · `46_/box_alpha_03` chat alert; wipe out `alpha_trans_25` | `dialogue_voice_pocket` + `foley_67` elevator chime @ `11.8s` | `[VO_SLOT_03]` `00:11.0–00:15.4`: "可消防梯对面的客梯显示器，偏偏在两分钟前从地下车库直达四楼，停了十九秒。" |
| **S04** | `00:16.0–00:21.5` (`5.5s`) | `broll_165` Empty VIP ward (graded teal) | `camcurve_01_docu_handheld_breathe` · Post-wipe `alpha_trans_25` frosted cyan glass louver | `tension_build` + `foley_47` window latch @ `17.2s` | `[VO_SLOT_04]` `00:16.6–00:21.0`: "推开虚掩的病房门，洁白床单折痕未动，唯独监护仪测试电极夹头还带着余温。" |
| **S05** | `00:21.5–00:27.5` (`6.0s`) | `38_/era_23` Red safelight X-ray darkroom | `camcurve_09_macro_focus_drift_float` · `box_alpha_07` stamp (`FILM #408-B · UNFILED`) | `tension_build` + `foley_73` telemetry beep @ `23.0s` | `[VO_SLOT_05]` `00:22.1–00:26.9`: "顺着走廊尽头旧影像暗房检查，观片夹上竟多出一张未录入系统的原始复查底片。" |
| **S06** | `00:27.5–00:33.0` (`5.5s`) | `27_/insert_24` Fountain pen & chart | `camcurve_06_heartbeat_double_pulse_zoom` · `37_/hud_alpha_01` target bracket on wet ink | `tension_build` + `riser_13` heartbeat cutoff @ `29.0s` | `[VO_SLOT_06]` `00:28.0–00:32.4`: "值班台抽屉里的出院签字单被换成副本，新页脚的钢笔墨水甚至还没完全干透。" |
| **S07** | `00:33.0–00:38.5` (`5.5s`) | `27_/insert_25` Shattered wristwatch | `camcurve_14_crash_zoom_punch_in` · `lut_76` + `l3rd_alpha_05` (`SIGNAL SPOOF · 02:14`); wipe `alpha_trans_35` | `climax_drop` + `riser_26` sub drop @ `33.0s` | `[VO_SLOT_07]` `00:33.6–00:37.9` (Sharp reveal): "那根本不是监护仪误报——有人接上模拟脉冲器引开护士，只为偷换抽屉里的原始单。" |
| **S08** | `00:38.5–00:44.0` (`5.5s`) | `set_01` VIP hospital room canted angle | `camcurve_13_dutch_angle_tension_tilt` · Post-wipe `alpha_trans_35` obsidian bars | `climax_drop` + `foley_12` drawer slam @ `39.4s` | `[VO_SLOT_08]` `00:39.2–00:43.4`: "可他急着撤离时撞碎了表镜，把带编号的金属表扣遗落在了 408 的窗帘底座下。" |
| **S09** | `00:44.0–00:49.5` (`5.5s`) | `broll_161` Cold underground garage | `camcurve_08_cinematic_slow_pull_out` · Forensic parking exit under sodium flicker | `climax_drop` -> `riser_12` vacuum brake @ `45.5s` | `[VO_SLOT_09]` `00:44.5–00:48.9`: "而他漏算了一件事：地下车库道闸拍下的车牌，恰好属于明早主持复核的主任。" |
| **S10** | `00:49.5–00:54.0` (`4.5s`) | `bumper_03` Crimson cliffhanger pulse | Locked slate · `preset_19` title `NEXT SHIFT · CORRIDOR OUTAGE` | `outro_resolve` + `mnemonic_19` @ `50.2s` | `[VO_SLOT_10]` `00:50.1–00:53.2` (Chill): "天亮前，该去问问 408 真正藏着哪份诊断了。" |

## 4. `timeline_edit_ready` (`v1.0` Disk-Verified Compiler Block)

Bound to `script_pack_16_medical_night_shift_mystery.json` (`episode_id: "script_61"`).

```json
{
  "schema_version": "1.0",
  "recipe_id": "cat43_script_61",
  "title_zh": "408 病房监护仪信号",
  "title_en": "Ward 408 Monitor Signal",
  "genre": "medical_night_shift_mystery",
  "canvas": {"width": 1080, "height": 1920, "fps": 30, "aspect_ratio": "9:16"},
  "video_master": {"crf": 18, "preset": "medium", "fade_in": 0.35, "fade_out": 0.8},
  "global_lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_101_医院无菌冷青剧场调_HospitalSterileTeal.cube", "intensity": 0.76, "stage": "pre_overlays"},
  "shots": [
    {"id": "S01", "path": "08_broll_videos_动态自然空镜视频/broll_166_深夜医院冷光走廊空镜_9x16_6s.mp4", "duration": 5.0, "loop": true},
    {"id": "S02", "path": "01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_02_hospital_corridor_night_9x16.png", "duration": 5.5, "ken_burns": "zoom_in", "zoom_amount": 0.08},
    {"id": "S03", "path": "01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_29_modern_elevator_lobby_9x16.png", "duration": 5.5, "ken_burns": "zoom_in", "zoom_amount": 0.1, "transition_out": {"type": "auto", "path": "44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_25_磨砂青蓝玻璃百叶遮幕_FrostedCyanGlassLouver_9x16.webm", "micro_xfade": 0.0, "use_audio": false}},
    {"id": "S04", "path": "08_broll_videos_动态自然空镜视频/broll_165_VIP高端病房清晨空镜_9x16_6s.mp4", "duration": 5.5, "loop": true},
    {"id": "S05", "path": "38_era_period_drama_sets_年代剧与民国古风实景空镜/era_23_vintage_red_safelight_darkroom_9x16.png", "duration": 6.0, "ken_burns": "pan_right", "zoom_amount": 0.08},
    {"id": "S06", "path": "27_story_clue_inserts_短剧关键线索道具特写/insert_24_fountain_pen_blank_parchment_9x16.png", "duration": 5.5, "ken_burns": "zoom_in", "zoom_amount": 0.12},
    {"id": "S07", "path": "27_story_clue_inserts_短剧关键线索道具特写/insert_25_broken_wristwatch_midnight_9x16.png", "duration": 5.5, "ken_burns": "zoom_in", "zoom_amount": 0.14, "lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_76_冷峻刑侦法医临床低饱和调_ColdForensicClinical.cube", "intensity": 0.72, "stage": "pre_overlays"}, "transition_out": {"type": "auto", "path": "44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_35_极速动感黑曜石竖条扫屏_MotionBlurObsidianBars_9x16.webm", "micro_xfade": 0.0, "use_audio": false}},
    {"id": "S08", "path": "01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_01_vip_hospital_room_9x16.png", "duration": 5.5, "ken_burns": "zoom_out", "zoom_amount": 0.08, "lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_76_冷峻刑侦法医临床低饱和调_ColdForensicClinical.cube", "intensity": 0.72, "stage": "pre_overlays"}},
    {"id": "S09", "path": "08_broll_videos_动态自然空镜视频/broll_161_冷峻刑侦临床暗黑悬疑地下车库_9x16_6s.mp4", "duration": 5.5, "loop": true},
    {"id": "S10", "path": "30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_03_猩红悬念定格脉冲边框_CrimsonCliffhangerPulse_9x16_4s.mp4", "duration": 4.5, "loop": true}
  ],
  "overlays": [
    {"path": "35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/hook_09_红色警戒战术雷达锁定_RedAlertRadarLock_9x16_3s.mp4", "mode": "auto", "start": 0.0, "duration": 2.4, "opacity": 0.55},
    {"path": "42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_13_黑色纪录片石板竖标_NoirDocSlateStrip_9x16.webm", "mode": "auto", "start": 0.8, "duration": 3.6, "opacity": 0.9},
    {"path": "46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_alpha_07_卷宗物证框印章定格动效_CaseFileStampFrame_9x16.webm", "mode": "auto", "start": 22.2, "duration": 4.4, "opacity": 0.9},
    {"path": "42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_05_突发新闻绯红强调条_BreakingCrimsonRibbon_9x16.webm", "mode": "auto", "start": 33.6, "duration": 4.2, "opacity": 0.9}
  ],
  "audio": {
    "bgm": {"path": "40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_09_true_crime_investigation_100bpm_Fsharpm_harmony_pad.wav", "loop": true, "gain_db": -18.0, "fade_in": 0.4, "fade_out": 1.2},
    "rhythm": {"path": "40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_09_true_crime_investigation_100bpm_Fsharpm_drums.wav", "loop": true, "gain_db": -16.5, "fade_in": 0.4, "fade_out": 1.0},
    "ambience": {"path": "36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_02_night_hospital_corridor_30s.wav", "loop": true, "gain_db": -24.0, "fade_in": 0.5, "fade_out": 1.0},
    "sfx": [
      {"path": "41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_72_雷达声呐单次脉冲滴声_RadarSonarSinglePing.wav", "at": 0.4, "align_peak": true, "gain_db": -11.0},
      {"path": "41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_67_电梯抵达清脆提示与开门_ElevatorChimeAndDoorSlide.wav", "at": 11.8, "align_peak": true, "gain_db": -12.0},
      {"path": "33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_26_深渊超重低音坠落_AbyssSubBassDrop_3p5s.wav", "at": 33.0, "align_peak": true, "gain_db": -10.0},
      {"path": "45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_19_心理脉冲回声渐隐_PsychologicalPulseEchoFade.wav", "at": 50.2, "align_peak": true, "gain_db": -8.0}
    ],
    "master": {"target_lufs": -14.0, "true_peak_db": -1.5, "lra": 11.0}
  },
  "subtitles": {"path": "12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_19_悬疑打字机解密_9x16.ass", "box_bg": false}
}
```

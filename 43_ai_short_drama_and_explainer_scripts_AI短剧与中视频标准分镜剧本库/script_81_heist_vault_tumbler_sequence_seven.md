# Script 81 — Vault Tumbler Sequence Seven / 金库七号栓锁解密序列

> **Genre**: Heist & Vault Security Thriller (`9:16` · `56.0s` · `10` Shots · `30 fps` · `1080×1920`)  
> **Publish (`50_`)**: `50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/pub_profile_01_douyin_9x16_1080p30.json`  
> **VO Guide (`48_`)**: `48_ai_voiceover_pacing_and_narration_templates_AI配音口播气口与台词节奏模板库/vo_template_01_suspense_golden_3s_twist_hook.md`  
> **Vector Diagram Ref (`49_`)**: `49_ai_svg_animated_diagrams_and_lottie_specs_动态矢量图解与Lottie关键帧规范库/anim_svg_31_银行金库栓锁解封序列_VaultBoltTumblerUnseal_9x16.svg` + `49_ai_svg_animated_diagrams_and_lottie_specs_动态矢量图解与Lottie关键帧规范库/vec_motion_04_四角取景框锁定_CornerViewfinderLockOn.json`  
> **Compliance**: `contains_people: false`, `contains_vocals: false` — zero faces or silhouettes; steel vaults, brass bank lobbies, macro lock inserts, telemetry reticles, `[VO_SLOT]` cues.

## 1. Premise & Arc / 梗概与结构

- **ZH**：地下三层的七号精钢金库每隔九十秒重置一次动态气压栓锁，任何强行破拆都会瞬间引爆全楼封锁。十个竖屏高压镜头紧扣机械旋钮回弹、历史大理石银行大厅原始图纸、铜质主锁链与液压泄压瞬间，揭开一场无需触碰警报线、全靠声学共振读出七段密码的精密潜入。
- **EN**: Three floors below street level, Steel Vault Seven resets its pneumatic bolt cadence every ninety seconds, locking the building on any forced torque. Ten taut vertical shots track vault-wheel acoustics, vintage marble bank archives, brass padlock metallurgy, and hydraulic pressure release to reveal a silent resonance crack.
- **Pacing**: `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_04_都市悬疑112BPM短剧反转阶梯_UrbanSuspense112Stair_30s_9x16.json` + `28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_01_都市悬疑成套配乐包_UrbanSuspenseKit.json`.

## 2. Look, Color & Audio Bus / 调色、配乐与声场

- **LUTs**: Primary `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_116_银行金库冷钢硬核调_BankVaultColdSteel.cube` (`0.78`); Twist S07–S09 `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_03_悬疑冷调高反差_ThrillerColdNoir.cube` (`0.72`).
- **Grain & Subs**: `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_05_35mm钨丝500T暗夜胶片颗粒_35mm500TTungsten_9x16_4s.mp4` (`0.18`); `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_19_悬疑打字机解密_9x16.ass`.
- **4-Stem Score (`40_`)**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_01_urban_suspense_noir.json` (`96 BPM` / `Dm`).
- **Ambience & IR (`36_`)**: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_18_bank_vault_steel_door_30s.wav` (`-24 dB`), IR `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_10_steel_bank_vault_2.10s.wav` (`9%` wet).
- **Sonic Logo (`45_`)**: `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_17_戏剧金库重门闭合余震_DramaticVaultSlamResonantResolve.wav` @ `51.8s`.

## 3. Shot-by-Shot Breakdown / 逐镜头分镜 (`10` Shots)

| Shot | Timecode | Visual Asset (See Sec. 4 Paths) | Curve (`32_`) & Graphics/Wipe (`35_`/`37_`/`42_`/`44_`/`46_`) | Score (`40_`) & Foley (`33_`/`41_`) | `[VO_SLOT]` Direction & Line |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:05.5` (`5.5s`) | `broll_181` Steel vault door motion | `camcurve_07_cinematic_slow_push_in` · `hook_03` Golden vault iris + `l3rd_alpha_13` (`VAULT 07 · LEVEL B3`) | `intro_hook` + `foley_10` steel wheel latch @ `0.6s` | `[VO_SLOT_01]` `00:00.7–00:04.9` (Cold clipped hook): "地下三层的七号精钢金库，每隔九十秒重置一次栓锁序列——今天它只剩最后一轮窗口。" |
| **S02** | `00:05.5–00:11.0` (`5.5s`) | `set_18` Vault steel door macro plate | `camcurve_06_heartbeat_double_pulse_zoom` · `hud_21` Vault decryption wheel overlay | `dialogue_voice_pocket` + `foley_15` clockwork tick @ `6.8s` | `[VO_SLOT_02]` `00:06.1–00:10.4`: "十二根实心合金门栓咬合深度四寸，靠外力切割只会触发气压泄爆，彻底锁死整栋大楼。" |
| **S03** | `00:11.0–00:17.0` (`6.0s`) | `38_/era_broll_15` Vintage marble bank hall | `camcurve_23_smooth_kenburns_diag_tl_br` · Archive marble counter; wipe `alpha_trans_03` brushed steel shutter | `dialogue_voice_pocket` + `foley_03` blueprint page @ `12.5s` | `[VO_SLOT_03]` `00:11.6–00:16.3`: "可这间百年老行库改造时留下一个致命习惯：它沿用了半世纪前铸造的黄铜齿轮母盘。" |
| **S04** | `00:17.0–00:22.5` (`5.5s`) | `38_/era_04` Brass clockmaker workshop | `camcurve_09_macro_focus_drift_float` · Post-wipe `alpha_trans_03`; `46_/box_alpha_07` dossier stamp (`TOLERANCE · 0.04mm`) | `tension_build` + `foley_08` brass padlock snap @ `18.2s` | `[VO_SLOT_04]` `00:17.6–00:21.9`: "只要某枚副齿轮磨损超过零点零四毫米，回转到第七齿槽时就会发出一记极轻的低频余颤。" |
| **S05** | `00:22.5–00:28.0` (`5.5s`) | `27_/insert_28` Antique brass padlock chain | `camcurve_02_suspense_dolly_zoom_vertigo` · `hud_alpha_01` target bracket on chain tension | `tension_build` + `foley_09` iron chain clank @ `24.0s` | `[VO_SLOT_05]` `00:23.1–00:27.4`: "外部听诊传感器紧贴门轴，把七段密码翻译成七次微小共振峰，一毫伏都逃不过记录仪。" |
| **S06** | `00:28.0–00:34.0` (`6.0s`) | `27_/insert_16` Golden skeleton key | `camcurve_13_dutch_angle_tension_tilt` · `camfx_alpha_02` CCTV red dot; `riser_09` clockwork build | `tension_build` + `riser_09` clockwork riser @ `31.8s` | `[VO_SLOT_06]` `00:28.6–00:33.2`: "前三道栓锁顺利归位，监控室屏幕上方的电压曲线却突然抬高了零点二安培。" |
| **S07** | `00:34.0–00:40.0` (`6.0s`) | `broll_181` Vault wheel hydraulic release | `camcurve_14_crash_zoom_punch_in` · `lut_03` cold noir + `l3rd_alpha_05` (`BOLT 07 · UNSEALED`); wipe `alpha_trans_27` | `climax_drop` + `foley_79` hydraulic disengage @ `34.4s` | `[VO_SLOT_07]` `00:34.7–00:39.3` (Sharp crescendo): "第四、第五、第六声接连落槽——就在重置倒计时还剩三秒时，七号液压主栓轰然弹开！" |
| **S08** | `00:40.0–00:45.5` (`5.5s`) | `38_/era_14` Subterranean inner vault cellar | `camcurve_01_docu_handheld_breathe` · Post-wipe `alpha_trans_27` tactical iris; inner chamber reveals empty plinth | `climax_drop` + `riser_26` sub drop @ `40.3s` | `[VO_SLOT_08]` `00:40.6–00:44.9`: "厚重钢门缓缓让出一条缝隙，冷光洒进内室底座——可编号七的保险箱里，竟然空无一物。" |
| **S09** | `00:45.5–00:51.0` (`5.5s`) | `27_/insert_25` Broken wristwatch on floor | `camcurve_08_cinematic_slow_pull_out` · `lut_03` cold flash on stopped hands (`02:07`) | `outro_resolve` + `riser_12` vacuum cutoff @ `47.0s` | `[VO_SLOT_09]` `00:46.1–00:50.3`: "只剩一只停在两小时前的碎面机械表——真正拿走底片的人，早已从内部锁死了门。" |
| **S10** | `00:51.0–00:56.0` (`5.0s`) | `bumper_03` Crimson cliffhanger pulse | Locked slate · `preset_19` next episode card `SEQUENCE 08 · LASER GRID` | `outro_resolve` + `mnemonic_17` @ `51.8s` | `[VO_SLOT_10]` `00:51.6–00:55.0` (Whispered hook): "而警报重置后，他们发现门是从里面反锁的。" |

## 4. `timeline_edit_ready` (`v1.0` Disk-Verified Compiler Block)

Bound to `script_pack_21_heist_vault_security_thrillers.json` (`episode_id: "script_81"`).

```json
{
  "schema_version": "1.0",
  "recipe_id": "cat43_script_81",
  "title_zh": "金库七号栓锁解密序列",
  "title_en": "Vault Tumbler Sequence Seven",
  "genre": "heist_vault_security_thrillers",
  "canvas": {"width": 1080, "height": 1920, "fps": 30, "aspect_ratio": "9:16"},
  "video_master": {"crf": 18, "preset": "medium", "fade_in": 0.3, "fade_out": 0.75},
  "global_lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_116_银行金库冷钢硬核调_BankVaultColdSteel.cube", "intensity": 0.78, "stage": "pre_overlays"},
  "shots": [
    {"id": "S01", "path": "08_broll_videos_动态自然空镜视频/broll_181_重型精钢银行金库大门空镜_16x9_6s.mp4", "duration": 5.5, "loop": true},
    {"id": "S02", "path": "01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_18_bank_vault_steel_door_16x9.png", "duration": 5.5, "ken_burns": "zoom_in", "zoom_amount": 0.1},
    {"id": "S03", "path": "38_era_period_drama_sets_年代剧与民国古风实景空镜/era_broll_15_vintage_marble_bank_hall_16x9_6s.mp4", "duration": 6.0, "loop": true, "transition_out": {"type": "auto", "path": "44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_03_拉丝钢金库机械快门_BrushedSteelVaultShutter_9x16.webm", "micro_xfade": 0.0, "use_audio": false}},
    {"id": "S04", "path": "38_era_period_drama_sets_年代剧与民国古风实景空镜/era_04_antique_brass_clockmaker_workshop_16x9.png", "duration": 5.5, "ken_burns": "pan_right", "zoom_amount": 0.08},
    {"id": "S05", "path": "27_story_clue_inserts_短剧关键线索道具特写/insert_28_antique_brass_padlock_chain_16x9.png", "duration": 5.5, "ken_burns": "zoom_in", "zoom_amount": 0.12},
    {"id": "S06", "path": "27_story_clue_inserts_短剧关键线索道具特写/insert_16_golden_antique_skeleton_key_9x16.png", "duration": 6.0, "ken_burns": "zoom_in", "zoom_amount": 0.1},
    {"id": "S07", "path": "08_broll_videos_动态自然空镜视频/broll_181_重型精钢银行金库大门空镜_16x9_6s.mp4", "duration": 6.0, "loop": true, "lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_03_悬疑冷调高反差_ThrillerColdNoir.cube", "intensity": 0.72, "stage": "pre_overlays"}, "transition_out": {"type": "auto", "path": "44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_27_战术哑光板岩镜头光圈叶片_TacticalIrisAperture_9x16.webm", "micro_xfade": 0.0, "use_audio": false}},
    {"id": "S08", "path": "38_era_period_drama_sets_年代剧与民国古风实景空镜/era_14_subterranean_oak_wine_cellar_9x16.png", "duration": 5.5, "ken_burns": "zoom_in", "zoom_amount": 0.09, "lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_03_悬疑冷调高反差_ThrillerColdNoir.cube", "intensity": 0.72, "stage": "pre_overlays"}},
    {"id": "S09", "path": "27_story_clue_inserts_短剧关键线索道具特写/insert_25_broken_wristwatch_midnight_9x16.png", "duration": 5.5, "ken_burns": "zoom_out", "zoom_amount": 0.08, "lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_03_悬疑冷调高反差_ThrillerColdNoir.cube", "intensity": 0.72, "stage": "pre_overlays"}},
    {"id": "S10", "path": "30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_03_猩红悬念定格脉冲边框_CrimsonCliffhangerPulse_9x16_4s.mp4", "duration": 5.0, "loop": true}
  ],
  "overlays": [
    {"path": "35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/hook_03_黑金机械虹膜金库解锁_GoldenVaultIris_9x16_3s.mp4", "mode": "auto", "start": 0.0, "duration": 2.6, "opacity": 0.55},
    {"path": "42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_13_黑色纪录片石板竖标_NoirDocSlateStrip_9x16.webm", "mode": "auto", "start": 0.8, "duration": 4.0, "opacity": 0.9},
    {"path": "37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_21_机械金库密码轮解密环_VaultDecryptionWheel_9x16_4s.mp4", "mode": "auto", "start": 6.0, "duration": 4.4, "opacity": 0.52},
    {"path": "46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_alpha_07_卷宗物证框印章定格动效_CaseFileStampFrame_9x16.webm", "mode": "auto", "start": 17.6, "duration": 4.2, "opacity": 0.9},
    {"path": "32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camfx_alpha_02_监控CCTV角标呼吸红点_SurveillanceCCTVFrame_9x16.webm", "mode": "auto", "start": 28.2, "duration": 5.2, "opacity": 0.85},
    {"path": "42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_05_突发新闻绯红强调条_BreakingCrimsonRibbon_9x16.webm", "mode": "auto", "start": 34.5, "duration": 4.5, "opacity": 0.9}
  ],
  "audio": {
    "bgm": {"path": "40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_01_urban_suspense_noir_96bpm_Dm_harmony_pad.wav", "loop": true, "gain_db": -18.0, "fade_in": 0.35, "fade_out": 1.1},
    "rhythm": {"path": "40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_01_urban_suspense_noir_96bpm_Dm_drums.wav", "loop": true, "gain_db": -16.5, "fade_in": 0.35, "fade_out": 1.0},
    "ambience": {"path": "36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_18_bank_vault_steel_door_30s.wav", "loop": true, "gain_db": -24.0, "fade_in": 0.4, "fade_out": 1.0},
    "sfx": [
      {"path": "41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_10_金库钢轮旋钮卡扣_VaultSteelWheelSpinLatch.wav", "at": 0.6, "align_peak": true, "gain_db": -10.5},
      {"path": "41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_08_厚重黄铜挂锁扣合_HeavyBrassPadlockSnap.wav", "at": 18.2, "align_peak": true, "gain_db": -11.5},
      {"path": "33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_09_机械发条加速爬升_ClockworkAccelerationRiser_2s.wav", "at": 31.8, "align_peak": true, "gain_db": -11.0},
      {"path": "41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_79_银行金库液压锁解锁_BankVaultHydraulicDisengage.wav", "at": 34.4, "align_peak": true, "gain_db": -9.5},
      {"path": "33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_26_深渊超重低音坠落_AbyssSubBassDrop_3p5s.wav", "at": 40.3, "align_peak": true, "gain_db": -10.0},
      {"path": "45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_17_戏剧金库重门闭合余震_DramaticVaultSlamResonantResolve.wav", "at": 51.8, "align_peak": true, "gain_db": -8.0}
    ],
    "master": {"target_lufs": -14.0, "true_peak_db": -1.5, "lra": 11.0}
  },
  "subtitles": {"path": "12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_19_悬疑打字机解密_9x16.ass", "box_bg": false}
}
```

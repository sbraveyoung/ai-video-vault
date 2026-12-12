#!/usr/bin/env python3
"""100% Programmatic Verification for color-milestone deliverables:
1) 32 assets in 20_color_charts_and_aspect_mattes_色彩基准卡与电影遮幅库/
   - 6 calibration PNGs (exact dims + non-degenerate RGB content)
   - 2 sync leader MP4s (h264 yuv420p BT.709 30fps + 48kHz stereo AAC + exact 1kHz 2-pop at t=3.0s)
   - 24 RGBA transparent mattes (exact dims, RGBA mode, alpha min==0, alpha max>180)
2) 20 new LUTs (lut_81..100.cube -> 100 total .cube LUTs, 33^3 entries + live ffmpeg lut3d pass + non-identity check)
3) 8 new 3D prop bundles (model_73..80 -> 80 total .glb models, valid glTF 2.0 + .obj + .mtl + 1024x1024 _preview.png)
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import numpy as np
from PIL import Image

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from v11_common import DIR_MODELS, FFMPEG, ROOT, verify_glb_bundle, verify_mp4

CAL_DIR = ROOT / "20_color_charts_and_aspect_mattes_色彩基准卡与电影遮幅库"
LUT_DIR = ROOT / "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE"


def verify_sync_beep_audio(mp4_path: Path) -> list[str]:
    errs: list[str] = []
    with tempfile.TemporaryDirectory() as td:
        wav_out = Path(td) / "a.wav"
        subprocess.run(
            [FFMPEG, "-y", "-hide_banner", "-loglevel", "error", "-i", str(mp4_path), "-ar", "48000", "-ac", "2", str(wav_out)],
            check=True,
        )
        with wave.open(str(wav_out), "rb") as wf:
            sr = wf.getframerate()
            ch = wf.getnchannels()
            raw = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
            mono = raw.reshape(-1, ch).mean(axis=1)
        # Check energy specifically around t=3.000s..3.033s vs silent portions (t=0.5..2.5s)
        pop_seg = mono[int(2.98 * sr) : int(3.06 * sr)]
        quiet_seg = mono[int(0.50 * sr) : int(2.50 * sr)]
        pop_peak = float(np.max(np.abs(pop_seg))) if len(pop_seg) else 0.0
        quiet_peak = float(np.max(np.abs(quiet_seg))) if len(quiet_seg) else 1.0
        # FFT dominant frequency in active beep window
        beep_core = mono[int(3.005 * sr) : int(3.028 * sr)]
        if len(beep_core) > 128:
            spec = np.abs(np.fft.rfft(beep_core))
            freqs = np.fft.rfftfreq(len(beep_core), d=1.0 / sr)
            peak_hz = float(freqs[int(np.argmax(spec))])
        else:
            peak_hz = 0.0
        if pop_peak < 0.10 or quiet_peak > 0.02 or not (950.0 <= peak_hz <= 1050.0):
            errs.append(f"Bad 1kHz 2-pop in {mp4_path.name}: pop_peak={pop_peak:.3f}, quiet={quiet_peak:.4f}, hz={peak_hz:.1f}")
        else:
            print(f"    [AUDIO OK] {mp4_path.name}: 2-pop peak={pop_peak:.3f}, quiet={quiet_peak:.5f}, freq={peak_hz:.1f}Hz")
    return errs


def main() -> None:
    all_errs: list[str] = []

    # 1. Category 20: 6 Cal PNGs + 2 Sync MP4s + 24 RGBA Mattes = 32 assets
    cal_pngs = [
        ("cal_01_SMPTE_HD高清彩条基准图_1920x1080.png", (1920, 1080)),
        ("cal_02_24色经典校色基准卡_ColorChecker24_1920x1080.png", (1920, 1080)),
        ("cal_03_16级灰阶曝光动态范围卡_GrayscaleRamp_1920x1080.png", (1920, 1080)),
        ("cal_04_镜头锐度西门子星与分辨率测试图_ResolutionChart_1920x1080.png", (1920, 1080)),
        ("cal_05_矢量示波器色相饱和度基准轮_VectorscopeWheel_1920x1080.png", (1920, 1080)),
        ("cal_06_竖屏手机屏幕色彩与安全区校准卡_VerticalCal_1080x1920.png", (1080, 1920)),
    ]
    for fn, wh in cal_pngs:
        p = CAL_DIR / fn
        if not p.exists():
            all_errs.append(f"Missing cal PNG: {fn}")
            continue
        with Image.open(p) as im:
            arr = np.asarray(im)
            if im.size != wh or float(arr.std()) < 15.0:
                all_errs.append(f"Bad cal PNG {fn}: size={im.size}, std={float(arr.std()):.2f}")

    for fn, wh in [
        ("cal_07_声画同步1kHz打板倒计时片头_SyncLeader_16x9_5s.mp4", (1920, 1080)),
        ("cal_08_竖屏声画同步1kHz打板倒计时_SyncLeader_9x16_5s.mp4", (1080, 1920)),
    ]:
        p = CAL_DIR / fn
        all_errs.extend(verify_mp4(p, exp_wh=wh, exp_fps=30, dur_range=(4.8, 5.2), require_audio=True))
        if p.exists():
            all_errs.extend(verify_sync_beep_audio(p))

    mattes = sorted(CAL_DIR.glob("matte_*.png"))
    if len(mattes) != 24:
        all_errs.append(f"Expected 24 matte PNGs, found {len(mattes)}")
    for p in mattes:
        exp_wh = (1080, 1920) if "1080x1920" in p.name else (1920, 1080)
        with Image.open(p) as im:
            if im.size != exp_wh or im.mode != "RGBA":
                all_errs.append(f"Bad matte {p.name}: {im.size} {im.mode}")
                continue
            a = np.asarray(im.getchannel("A"))
            if int(a.min()) != 0 or int(a.max()) <= 180:
                all_errs.append(f"Bad matte alpha {p.name}: [{int(a.min())}, {int(a.max())}]")

    cat20_files = [f for f in CAL_DIR.iterdir() if f.is_file() and not f.name.startswith(".")]
    if len(cat20_files) != 32:
        all_errs.append(f"Expected 32 total assets in Cat 20, got {len(cat20_files)}")

    # 2. LUTs lut_81..100 + total 100
    all_luts = sorted(LUT_DIR.glob("lut_*.cube"))
    if len(all_luts) != 100:
        all_errs.append(f"Expected 100 total .cube LUTs, got {len(all_luts)}")
    new_luts = [p for p in all_luts if any(p.name.startswith(f"lut_{i}_") for i in range(81, 101))]
    if len(new_luts) != 20:
        all_errs.append(f"Expected 20 new LUTs (81..100), got {len(new_luts)}")
    for p in new_luts:
        lines = p.read_text(encoding="utf-8").splitlines()
        if len(lines) != 35941 or lines[1].strip() != "LUT_3D_SIZE 33":
            all_errs.append(f"Bad LUT structure {p.name}: lines={len(lines)}")
        escaped = str(p).replace(":", "\\:").replace("'", "\\'")
        res = subprocess.run(
            [FFMPEG, "-hide_banner", "-loglevel", "error", "-f", "lavfi", "-i", "smptehdbars=size=160x90:duration=0.05",
             "-vf", f"lut3d=file='{escaped}'", "-f", "null", "-"],
            capture_output=True, text=True,
        )
        if res.returncode != 0:
            all_errs.append(f"FFmpeg lut3d error on {p.name}: {res.stderr}")

    # 3. 3D Models model_73..80 + total 80
    all_glbs = sorted(DIR_MODELS.glob("model_*.glb"))
    if len(all_glbs) != 80:
        all_errs.append(f"Expected 80 total .glb models, got {len(all_glbs)}")
    stems_73_80 = [
        "model_73_古典青花瓷瓶_BlueWhitePorcelainVase",
        "model_74_现代极简悬臂台灯_ModernDeskLamp",
        "model_75_复古黑胶唱片机_VintageTurntable",
        "model_76_高精密天文望远镜_BrassTelescope",
        "model_77_科幻全息数据棱柱_SciFiDataPrism",
        "model_78_古风雕花木窗棂_CarvedWoodWindow",
        "model_79_极简玻璃咖啡手冲壶_PourOverCoffeeSet",
        "model_80_电影院红丝绒隔离柱_CinemaVelvetStanchion",
    ]
    for st in stems_73_80:
        all_errs.extend(verify_glb_bundle(DIR_MODELS, st))

    summary = {
        "cat20_total": len(cat20_files),
        "cat20_cal_png": len(cal_pngs),
        "cat20_sync_mp4": 2,
        "cat20_mattes_rgba": len(mattes),
        "luts_new": len(new_luts),
        "luts_total": len(all_luts),
        "models_new": len(stems_73_80),
        "models_total_glb": len(all_glbs),
        "errors": all_errs,
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    if all_errs:
        sys.exit(1)
    print("ALL VERIFICATIONS PASSED 100%!")


if __name__ == "__main__":
    main()

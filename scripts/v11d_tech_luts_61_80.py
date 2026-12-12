#!/usr/bin/env python3
"""Generate 20 Technical Camera Log-to-Rec709 & Film Print .cube LUTs (lut_61..lut_80.cube).

Standard 33x33x33 .cube format (35937 entries, R varies fastest, then G, then B),
identical to lut_01..60.cube, and programmatically verified with ffmpeg -vf lut3d.
"""

from __future__ import annotations

import subprocess
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
LUT_DIR = ROOT / "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE"
FFMPEG = "/opt/homebrew/bin/ffmpeg"
SIZE = 33


def rec709_oetf(lin: np.ndarray) -> np.ndarray:
    """Filmic highlight rolloff (Reinhard/ACES-like knee) + BT.709 OETF."""
    x = np.maximum(lin, 0.0)
    # Soft filmic highlight compression preserving mid-gray ~0.18 -> ~0.41
    a, b, c, d, e = 2.51, 0.03, 2.43, 0.59, 0.14
    mapped = np.clip((x * (a * x + b)) / (x * (c * x + d) + e), 0.0, 1.0)
    return np.where(mapped < 0.018, 4.5 * mapped, 1.099 * np.power(np.maximum(mapped, 1e-6), 0.45) - 0.099)


def apply_matrix(rgb: np.ndarray, m: list[list[float]]) -> np.ndarray:
    mat = np.array(m, dtype=np.float64)
    return np.einsum("ij,...j->...i", mat, rgb)


def s_curve(x: np.ndarray, contrast: float = 1.15, pivot: float = 0.48) -> np.ndarray:
    c = np.clip(x, 0.0, 1.0)
    lo = pivot * np.power(np.maximum(c / max(pivot, 1e-5), 1e-6), contrast)
    hi = 1.0 - (1.0 - pivot) * np.power(np.maximum((1.0 - c) / max(1.0 - pivot, 1e-5), 1e-6), contrast)
    return np.where(c <= pivot, lo, hi)


def adjust_sat(rgb: np.ndarray, sat: float) -> np.ndarray:
    y = (0.2126 * rgb[..., 0] + 0.7152 * rgb[..., 1] + 0.0722 * rgb[..., 2])[..., None]
    return y + (rgb - y) * sat


def log_to_rec709(rgb: np.ndarray, cam: str) -> np.ndarray:
    x = rgb.astype(np.float64)
    if cam == "slog3":
        # Official Sony S-Log3 inverse transfer -> linear
        lin = np.where(
            x >= 171.2102946929 / 1023.0,
            np.power(10.0, ((x * 1023.0 - 420.0) / 261.5)) * (0.18 + 0.01) - 0.01,
            (x * 1023.0 - 95.0) * 0.01125 / (171.2102946929 - 95.0),
        )
        lin = apply_matrix(lin, [[1.621, -0.447, -0.174], [-0.125, 1.242, -0.117], [-0.022, -0.156, 1.178]])
        return np.clip(rec709_oetf(lin * 1.05), 0.0, 1.0)

    if cam == "clog3":
        # Canon C-Log3 inverse curve -> linear
        lin = np.where(
            x >= 0.097465473,
            (np.power(10.0, (x - 0.073059361) / 0.36726845) - 1.0) / 14.98325,
            -(np.power(10.0, (0.073059361 - x) / 0.36726845) - 1.0) / 14.98325,
        )
        lin = apply_matrix(lin, [[1.486, -0.342, -0.144], [-0.088, 1.188, -0.100], [0.008, -0.128, 1.120]])
        return np.clip(rec709_oetf(lin * 1.12), 0.0, 1.0)

    if cam == "dlogm":
        # DJI D-Log M (10-bit quasi-log) -> vivid aerial Rec.709
        lin = np.power(np.clip((x - 0.055) / 0.945, 0.0, 1.0), 2.15) * 1.45
        lin = apply_matrix(lin, [[1.28, -0.18, -0.10], [-0.07, 1.16, -0.09], [-0.02, -0.11, 1.13]])
        out = rec709_oetf(lin)
        return np.clip(adjust_sat(s_curve(out, 1.08), 1.12), 0.0, 1.0)

    if cam == "applelog":
        # Apple Log official piecewise inverse (iPhone 15/16 Pro) -> Rec.2020 -> Rec.709
        R_t = 0.01
        c_p = 0.0855987966
        gamma, beta, delta = 0.09286412512218964, 0.00964052, 0.69336945
        c_lin = 47.28711236
        lin = np.where(
            x >= c_p,
            np.power(2.0, (x - delta) / gamma) - beta,
            np.sqrt(np.maximum(x / c_lin, 0.0)) - 0.05641088,
        )
        # Rec.2020 -> Rec.709 matrix
        lin = apply_matrix(lin, [[1.6605, -0.5876, -0.0728], [-0.1246, 1.1329, -0.0083], [-0.0182, -0.1006, 1.1187]])
        return np.clip(rec709_oetf(lin * 1.08), 0.0, 1.0)

    if cam == "logc4":
        # ARRI LogC4 official inverse -> AWG4 -> Rec.709
        a = (2.0 ** 18 - 16.0) / 117.45
        b = (1023.0 - 95.0) / 1023.0
        c = 95.0 / 1023.0
        s = (7.0 * np.log(2.0) * (2.0 ** (7.0 - 14.0 * c / b))) / (a * b)
        t_cut = (2.0 ** (14.0 * (-c / b) + 6.0) - 64.0) / a
        lin = np.where(
            x >= 0.0,
            (np.power(2.0, 14.0 * (x - c) / b + 6.0) - 64.0) / a,
            x * s + t_cut,
        )
        lin = apply_matrix(lin, [[1.6175, -0.5373, -0.0802], [-0.0706, 1.3346, -0.2640], [-0.0211, -0.2270, 1.2481]])
        return np.clip(rec709_oetf(lin * 1.10), 0.0, 1.0)

    if cam == "red_ipp2":
        # RED Log3G10 -> REDWideGamutRGB -> Rec.709 (IPP2 Medium Contrast Soft Rolloff)
        a, b, c, g = 0.224282, 155.975327, 0.01, 15.1927
        lin = np.where(x >= 0.0, (np.power(10.0, x / a) - 1.0) / b - c, x / g - c)
        lin = apply_matrix(lin, [[1.756, -0.562, -0.194], [-0.145, 1.298, -0.153], [0.012, -0.215, 1.203]])
        return np.clip(rec709_oetf(lin * 1.02), 0.0, 1.0)

    if cam == "vlog":
        # Panasonic V-Log inverse -> V-Gamut -> Rec.709
        cut, b, c, d = 0.181, 0.00873, 0.241514, 0.598206
        lin = np.where(x >= cut, np.power(10.0, (x - d) / c) - b, (x - 0.125) / 5.6)
        lin = apply_matrix(lin, [[1.589, -0.449, -0.140], [-0.099, 1.198, -0.099], [-0.016, -0.168, 1.184]])
        return np.clip(rec709_oetf(lin * 1.08), 0.0, 1.0)

    # bmd_gen5
    lin = np.where(
        x >= 0.092465753,
        np.exp((x - 0.406728156) / 0.086928760) - 0.005494072,
        (x - 0.092465753) / 10.44426855,
    )
    lin = apply_matrix(lin, [[1.525, -0.398, -0.127], [-0.112, 1.236, -0.124], [-0.014, -0.172, 1.186]])
    return np.clip(rec709_oetf(lin * 1.06), 0.0, 1.0)


def technical_look(rgb: np.ndarray, kind: str) -> np.ndarray:
    x = rgb.astype(np.float64)
    lum = (0.2126 * x[..., 0] + 0.7152 * x[..., 1] + 0.0722 * x[..., 2])[..., None]

    if kind == "broadcast_safe":
        # Legalize chroma excursions & soft-knee luma into [0.025, 0.965] broadcast bounds
        out = 0.025 + x * 0.94
        out = adjust_sat(out, 0.92)
        return np.clip(out, 0.02, 0.97)

    if kind == "day_for_night":
        # Cinema day-for-night: -1.5EV gamma compression + Purkinje desat + steel-blue moonlight
        d = np.power(x, 1.68) * 0.62
        d = adjust_sat(d, 0.46)
        d = np.stack([d[..., 0] * 0.64, d[..., 1] * 0.84 + 0.012, d[..., 2] * 1.22 + 0.032], axis=-1)
        return np.clip(s_curve(d, 1.18, 0.35), 0.0, 1.0)

    if kind == "bleach_bypass":
        # Silver-retention high-contrast ENR look
        c = s_curve(x, 1.48, 0.46)
        mono = (0.299 * c[..., 0] + 0.587 * c[..., 1] + 0.114 * c[..., 2])[..., None]
        out = c * 0.44 + mono * 0.56
        out[..., 0] *= 0.98
        out[..., 2] = out[..., 2] * 0.95 + (1.0 - mono[..., 0]) * 0.025
        return np.clip(out, 0.0, 1.0)

    if kind == "technicolor_2strip":
        # Authentic 2-strip Technicolor (red-orange / cyan-teal dye split)
        r, g, b = x[..., 0], x[..., 1], x[..., 2]
        out_r = np.clip(r * 1.10 + g * 0.06 - b * 0.12, 0, 1)
        out_g = np.clip(g * 0.72 + b * 0.30, 0, 1)
        out_b = np.clip(g * 0.48 + b * 0.46 - r * 0.05, 0, 1)
        out = np.stack([out_r, out_g, out_b], axis=-1)
        return np.clip(s_curve(adjust_sat(out, 1.18), 1.18), 0.0, 1.0)

    if kind == "cross_process":
        # E-6 in C-41 cross-processing: teal shadows, yellow-lime highlights
        c = s_curve(x, 1.32, 0.48)
        r = np.clip(c[..., 0] * 1.04 + (c[..., 0] ** 2) * 0.08 - (1 - lum[..., 0]) * 0.05, 0, 1)
        g = np.clip(c[..., 1] * 1.06 + (1 - lum[..., 0]) * 0.04, 0, 1)
        b = np.clip(c[..., 2] * 0.84 + (1 - lum[..., 0]) * 0.14 - (lum[..., 0] ** 2) * 0.12, 0, 1)
        return np.clip(adjust_sat(np.stack([r, g, b], axis=-1), 1.15), 0.0, 1.0)

    if kind == "archival_sepia":
        # Warm parchment silver-sepia archival film with lifted matte black floor
        m = np.clip(s_curve(lum[..., 0], 1.12, 0.45), 0, 1)
        r = 0.045 + m * 0.94
        g = 0.032 + np.power(m, 1.08) * 0.82
        b = 0.022 + np.power(m, 1.24) * 0.64
        out = x * 0.12 + np.stack([r, g, b], axis=-1) * 0.88
        return np.clip(out, 0.0, 1.0)

    if kind == "warm_halation":
        # Velvety shadow floor + warm crimson-amber highlight bloom tint + cool shadow balance
        c = s_curve(x, 1.18, 0.46)
        hi = np.clip((lum[..., 0] - 0.52) / 0.48, 0, 1) ** 1.6
        sh = np.clip((0.42 - lum[..., 0]) / 0.42, 0, 1)
        r = c[..., 0] + hi * 0.11 + 0.012
        g = c[..., 1] + hi * 0.04 + sh * 0.015
        b = c[..., 2] - hi * 0.04 + sh * 0.045
        return np.clip(np.stack([r, g, b], axis=-1), 0.0, 1.0)

    if kind == "cold_forensic":
        # Sterile desaturated cyan-slate clinical thriller look
        c = adjust_sat(s_curve(x, 1.22, 0.48), 0.58)
        out = np.stack([c[..., 0] * 0.88, c[..., 1] * 0.98 + 0.01, c[..., 2] * 1.08 + 0.025], axis=-1)
        return np.clip(out, 0.0, 1.0)

    if kind == "neutral_commercial":
        # Clean commercial punchy contrast & pure neutral whites
        c = s_curve(x, 1.10, 0.48)
        return np.clip(adjust_sat(c, 1.06), 0.0, 1.0)

    if kind == "high_key_beauty":
        # Lifted shadows, creamy pearlescent highlights, subtle rose warmth
        c = np.power(x, 0.84) * 0.92 + 0.075
        out = np.stack([c[..., 0] * 1.03, c[..., 1] * 1.00, c[..., 2] * 0.99], axis=-1)
        return np.clip(adjust_sat(out, 0.94), 0.0, 1.0)

    if kind == "deep_obsidian":
        # Dramatic low-key luxury obsidian shadows & crisp sculpted speculars
        c = np.power(x, 1.38)
        c = s_curve(c, 1.26, 0.52)
        out = np.stack([c[..., 0] * 1.02, c[..., 1] * 0.98, c[..., 2] * 0.94], axis=-1)
        return np.clip(adjust_sat(out, 0.90), 0.0, 1.0)

    # golden_doc
    c = s_curve(x, 1.12, 0.47)
    hi = np.clip((lum[..., 0] - 0.35) / 0.65, 0, 1)
    out = np.stack([c[..., 0] + hi * 0.06, c[..., 1] + hi * 0.025, c[..., 2] - hi * 0.03 + 0.01], axis=-1)
    return np.clip(adjust_sat(out, 1.05), 0.0, 1.0)


LUTS = [
    ("lut_61_索尼SLOG3还原Rec709标准_SonySLog3_To_Rec709.cube", "Sony S-Log3 to Rec709", "log", "slog3"),
    ("lut_62_佳能CLOG3还原Rec709标准_CanonCLog3_To_Rec709.cube", "Canon C-Log3 to Rec709", "log", "clog3"),
    ("lut_63_大疆DLOGM还原Rec709标准_DJIDLogM_To_Rec709.cube", "DJI D-LogM to Rec709", "log", "dlogm"),
    ("lut_64_苹果AppleLog还原Rec709标准_AppleLog_To_Rec709.cube", "Apple iPhone AppleLog to Rec709", "log", "applelog"),
    ("lut_65_阿莱LogC4还原Rec709标准_ARRILogC4_To_Rec709.cube", "ARRI LogC4 to Rec709", "log", "logc4"),
    ("lut_66_RED_IPP2还原Rec709标准_REDIPP2_To_Rec709.cube", "RED IPP2 to Rec709", "log", "red_ipp2"),
    ("lut_67_松下VLOG还原Rec709标准_PanasonicVLog_To_Rec709.cube", "Panasonic V-Log to Rec709", "log", "vlog"),
    ("lut_68_黑魔BMDGen5还原Rec709标准_BlackmagicGen5_To_Rec709.cube", "Blackmagic Gen5 to Rec709", "log", "bmd_gen5"),
    ("lut_69_广电安全色域合法化校准_BroadcastSafeLegalizer.cube", "Broadcast Safe Legalizer", "look", "broadcast_safe"),
    ("lut_70_日转夜电影冷蓝月光模拟_DayForNightCinemaBlue.cube", "Day-for-Night Cinema Blue", "look", "day_for_night"),
    ("lut_71_银留漂白高反差胶片质感_BleachBypassHighContrast.cube", "Bleach Bypass High Contrast", "look", "bleach_bypass"),
    ("lut_72_复古两色特艺彩色电影胶片_Technicolor2StripVintage.cube", "Technicolor 2-Strip Vintage", "look", "technicolor_2strip"),
    ("lut_73_正片负冲青黄实验胶片色调_CrossProcessTealYellow.cube", "Cross-Process Teal-Yellow", "look", "cross_process"),
    ("lut_74_典藏历史泛黄棕褐档案胶片_ArchivalSepiaFilm.cube", "Archival Sepia Film", "look", "archival_sepia"),
    ("lut_75_胶片暖红高光光晕质感预设_WarmHalationCinema.cube", "Warm Halation Cinema", "look", "warm_halation"),
    ("lut_76_冷峻刑侦法医临床低饱和调_ColdForensicClinical.cube", "Cold Forensic Clinical", "look", "cold_forensic"),
    ("lut_77_商业广告纯净中性还原校准_NeutralCleanCommercial.cube", "Neutral Clean Commercial", "look", "neutral_commercial"),
    ("lut_78_高调明媚清透美妆人像柔光_HighKeyBrightBeauty.cube", "High-Key Bright Beauty", "look", "high_key_beauty"),
    ("lut_79_深邃黑曜石低调高奢影调_DeepObsidianLowKey.cube", "Deep Obsidian Low-Key", "look", "deep_obsidian"),
    ("lut_80_暖金人文纪录片平衡色调_GoldenDocumentaryBalance.cube", "Golden Documentary Balance", "look", "golden_doc"),
]


def build_and_verify_lut(spec: tuple[str, str, str, str]) -> str:
    fname, title, family, key = spec
    axis = np.linspace(0.0, 1.0, SIZE, dtype=np.float64)
    # .cube order: B outer, G middle, R inner (R varies fastest)
    b, g, r = np.meshgrid(axis, axis, axis, indexing="ij")
    grid = np.stack([r, g, b], axis=-1).reshape(-1, 3)

    out = log_to_rec709(grid, key) if family == "log" else technical_look(grid, key)
    out = np.clip(out, 0.0, 1.0)
    assert np.isfinite(out).all(), f"Non-finite in {fname}"

    path = LUT_DIR / fname
    lines = [
        f'TITLE "{title}"',
        f"LUT_3D_SIZE {SIZE}",
        "DOMAIN_MIN 0.0 0.0 0.0",
        "DOMAIN_MAX 1.0 1.0 1.0",
    ]
    lines.extend(f"{row[0]:.6f} {row[1]:.6f} {row[2]:.6f}" for row in out)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    # Verify with ffmpeg -vf lut3d
    cmd = [
        FFMPEG, "-hide_banner", "-loglevel", "error",
        "-f", "lavfi", "-i", "testsrc2=s=160x90:d=0.1:r=10",
        "-vf", f"lut3d={str(path)}",
        "-f", "null", "-",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"ffmpeg lut3d failed for {fname}: {res.stderr}")
    return f"OK {fname} ({len(out)} pts, ffmpeg lut3d PASS)"


def main() -> None:
    LUT_DIR.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(max_workers=8) as ex:
        for msg in ex.map(build_and_verify_lut, LUTS):
            print(" ", msg)
    print(f"Total .cube LUTs in {LUT_DIR.name}: {len(list(LUT_DIR.glob('*.cube')))}")


if __name__ == "__main__":
    main()

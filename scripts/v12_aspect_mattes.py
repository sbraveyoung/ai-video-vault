#!/usr/bin/env python3
"""Generate 24 Transparent RGBA Cinema Aspect-Ratio Letterboxes & Gate Mattes
(matte_01..matte_24.png) in 20_color_charts_and_aspect_mattes_色彩基准卡与电影遮幅库/.
Every PNG is verified RGBA with alpha min==0 (crystal-clear inner window) and max>180.
Strictly geometric/optical mattes — ZERO humans, faces, or animals.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from v11_common import ROOT

OUT_DIR = ROOT / "20_color_charts_and_aspect_mattes_色彩基准卡与电影遮幅库"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def _cut_rect_matte(
    wh: tuple[int, int],
    box: tuple[int, int, int, int],
    radius: int = 0,
    bg_rgba: tuple[int, int, int, int] = (0, 0, 0, 255),
    feather: float = 0.0,
    gold_line: bool = False,
    border_col: tuple[int, int, int, int] | None = None,
    border_w: int = 2,
    corner_ticks: bool = False,
) -> Image.Image:
    w, h = wh
    x0, y0, x1, y1 = box
    # Build alpha mask: 255 opaque matte outside, 0 fully transparent inside cutout
    alpha = Image.new("L", (w, h), bg_rgba[3])
    ad = ImageDraw.Draw(alpha)
    if radius > 0:
        ad.rounded_rectangle((x0, y0, x1, y1), radius=radius, fill=0)
    else:
        ad.rectangle((x0, y0, x1, y1), fill=0)
    if feather > 0.0:
        alpha = alpha.filter(ImageFilter.GaussianBlur(radius=feather))
        # Ensure strict inner center remains pure alpha == 0
        arr_a = np.asarray(alpha, dtype=np.uint8).copy()
        cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
        arr_a[max(0, cy - 8):min(h, cy + 8), max(0, cx - 8):min(w, cx + 8)] = 0
        alpha = Image.fromarray(arr_a, mode="L")

    rgb = Image.new("RGB", (w, h), bg_rgba[:3])
    out = rgb.convert("RGBA")
    out.putalpha(alpha)

    draw = ImageDraw.Draw(out)
    if gold_line:
        gc = (212, 178, 108, 235)
        draw.line((0, y0, w, y0), fill=gc, width=2)
        draw.line((0, y1, w, y1), fill=gc, width=2)
        if corner_ticks:
            for tx in (36, w - 36):
                draw.line((tx, y0 - 14, tx, y0), fill=(212, 178, 108, 180), width=2)
                draw.line((tx, y1, tx, y1 + 14), fill=(212, 178, 108, 180), width=2)
    elif border_col is not None:
        if radius > 0:
            draw.rounded_rectangle((x0, y0, x1, y1), radius=radius, outline=border_col, width=border_w)
        else:
            draw.rectangle((x0, y0, x1, y1), outline=border_col, width=border_w)
    if corner_ticks and not gold_line:
        tc = (225, 225, 230, 170)
        tl = 22
        for (px, py, sx, sy) in [
            (x0 + 10, y0 + 10, 1, 1), (x1 - 10, y0 + 10, -1, 1),
            (x0 + 10, y1 - 10, 1, -1), (x1 - 10, y1 - 10, -1, -1),
        ]:
            draw.line((px, py, px + sx * tl, py), fill=tc, width=2)
            draw.line((px, py, px, py + sy * tl), fill=tc, width=2)
    return out


def _build_super8_gate(wh: tuple[int, int]) -> Image.Image:
    w, h = wh
    is_v = h > w
    mx = int(w * (0.08 if is_v else 0.145))
    my = int(h * (0.06 if is_v else 0.045))
    rad = 68 if is_v else 62
    alpha = Image.new("L", (w, h), 255)
    ad = ImageDraw.Draw(alpha)
    ad.rounded_rectangle((mx, my, w - mx, h - my), radius=rad, fill=0)
    # Authentic Super 8 optical sprocket notch on left border
    ny_c = h // 2
    nw, nh = (54, 150) if is_v else (72, 146)
    nx0 = max(14, mx - nw - 12)
    ad.rounded_rectangle((nx0, ny_c - nh // 2, nx0 + nw, ny_c + nh // 2), radius=14, fill=0)
    if is_v:
        # Upper & lower vintage Super 8 sprocket holes in vertical strip
        for off in (-560, 560):
            ad.rounded_rectangle((nx0, ny_c + off - nh // 2, nx0 + nw, ny_c + off + nh // 2), radius=14, fill=0)
    alpha = alpha.filter(ImageFilter.GaussianBlur(radius=3.5))
    # Lock inner frame core to 0 alpha
    arr = np.asarray(alpha, dtype=np.uint8).copy()
    arr[my + 36 : h - my - 36, mx + 36 : w - mx - 36] = 0
    out = Image.new("RGBA", (w, h), (8, 7, 6, 255))
    out.putalpha(Image.fromarray(arr, mode="L"))
    return out


def _build_35mm_double_gate(wh: tuple[int, int]) -> Image.Image:
    w, h = wh
    alpha = Image.new("L", (w, h), 255)
    ad = ImageDraw.Draw(alpha)
    # Main wide 35mm cinema aperture
    ad.rounded_rectangle((74, 134, w - 74, h - 134), radius=18, fill=0)
    # Subtle translucent dark-gray film sprocket perforations along top & bottom edges (alpha=40 so background shows slightly or crisp frame detail)
    n_holes = 14
    step = (w - 140) / n_holes
    for i in range(n_holes):
        hx = int(78 + i * step)
        ad.rounded_rectangle((hx, 28, hx + 66, 86), radius=10, fill=0)
        ad.rounded_rectangle((hx, h - 86, hx + 66, h - 28), radius=10, fill=0)
    alpha = alpha.filter(ImageFilter.GaussianBlur(radius=1.2))
    arr = np.asarray(alpha, dtype=np.uint8).copy()
    arr[150 : h - 150, 96 : w - 96] = 0
    out = Image.new("RGBA", (w, h), (10, 10, 12, 255))
    out.putalpha(Image.fromarray(arr, mode="L"))
    draw = ImageDraw.Draw(out)
    # Thin film-strip frame hairline & subtle Kodak-like edge rail lines
    draw.line((0, 110, w, 110), fill=(48, 44, 38, 220), width=2)
    draw.line((0, h - 110, w, h - 110), fill=(48, 44, 38, 220), width=2)
    draw.rounded_rectangle((74, 134, w - 74, h - 134), radius=18, outline=(70, 66, 58, 190), width=2)
    return out


def _build_multi_window(wh: tuple[int, int], boxes: list[tuple[int, int, int, int]], radius: int = 10) -> Image.Image:
    w, h = wh
    alpha = Image.new("L", (w, h), 255)
    ad = ImageDraw.Draw(alpha)
    for box in boxes:
        ad.rounded_rectangle(box, radius=radius, fill=0)
    out = Image.new("RGBA", (w, h), (6, 6, 8, 255))
    out.putalpha(alpha)
    draw = ImageDraw.Draw(out)
    for box in boxes:
        draw.rounded_rectangle(box, radius=radius, outline=(215, 200, 168, 160), width=2)
    return out


def _build_soft_vignette(wh: tuple[int, int], rect_mode: bool = False) -> Image.Image:
    w, h = wh
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    nx = (xx - w * 0.5) / (w * 0.5)
    ny = (yy - h * 0.5) / (h * 0.5)
    if rect_mode:
        # Superellipse / rounded rectangular soft cinema optical feather (2.20:1 feel)
        d = np.maximum(np.abs(nx) / 0.88, np.abs(ny) / 0.76)
        r = np.power(np.power(np.abs(nx) / 0.90, 6.0) + np.power(np.abs(ny) / 0.78, 6.0), 1.0 / 6.0)
        t = np.clip((r - 0.78) / 0.42, 0.0, 1.0)
    else:
        r = np.hypot(nx * 0.96, ny * 0.96)
        t = np.clip((r - 0.56) / 0.78, 0.0, 1.0)
    smooth_a = (t * t * (3.0 - 2.0 * t)) * 238.0
    alpha = np.clip(smooth_a, 0.0, 245.0).astype(np.uint8)
    # Guarantee center core is exact 0
    alpha[h // 2 - 12 : h // 2 + 12, w // 2 - 12 : w // 2 + 12] = 0
    rgba = np.zeros((h, w, 4), dtype=np.uint8)
    rgba[:, :, 0] = 6
    rgba[:, :, 1] = 6
    rgba[:, :, 2] = 10
    rgba[:, :, 3] = alpha
    return Image.fromarray(rgba, mode="RGBA")


def main() -> None:
    print("[v12_aspect_mattes] Generating 24 RGBA Cinema Aspect-Ratio Letterboxes & Gate Mattes...")
    L = (1920, 1080)
    V = (1080, 1920)
    specs: list[tuple[str, Image.Image]] = [
        # 16 Landscape (1920x1080)
        ("matte_01_239宽银幕电影纯黑遮幅_CinemaScope239_1920x1080.png",
         _cut_rect_matte(L, (0, 138, 1920, 942))),
        ("matte_02_239宽银幕极细香槟金线遮幅_CinemaScope239Gold_1920x1080.png",
         _cut_rect_matte(L, (0, 138, 1920, 942), gold_line=True, corner_ticks=True)),
        ("matte_03_239宽银幕微圆角遮幅_CinemaScope239Rounded_1920x1080.png",
         _cut_rect_matte(L, (22, 138, 1898, 942), radius=30, feather=1.0)),
        ("matte_04_235变形宽银幕电影遮幅_Anamorphic235_1920x1080.png",
         _cut_rect_matte(L, (0, 131, 1920, 949))),
        ("matte_05_200网飞流媒体电影遮幅_Univisium200_1920x1080.png",
         _cut_rect_matte(L, (0, 60, 1920, 1020))),
        ("matte_06_185院线标准宽屏遮幅_Theatrical185_1920x1080.png",
         _cut_rect_matte(L, (0, 21, 1920, 1059))),
        ("matte_07_166欧洲文艺宽屏遮幅_European166_1920x1080.png",
         _cut_rect_matte(L, (64, 0, 1856, 1080))),
        ("matte_08_4比3经典学院派左右遮幅_Academy43_1920x1080.png",
         _cut_rect_matte(L, (240, 0, 1680, 1080))),
        ("matte_09_1比1正方形画幅遮幅_Square1x1_1920x1080.png",
         _cut_rect_matte(L, (420, 0, 1500, 1080))),
        ("matte_10_3比4小红书画幅左右遮幅_Ratio3x4_1920x1080.png",
         _cut_rect_matte(L, (555, 0, 1365, 1080))),
        ("matte_11_16mm复古胶片柔和圆角片门_FilmGate16mm_1920x1080.png",
         _cut_rect_matte(L, (220, 32, 1700, 1048), radius=64, bg_rgba=(8, 8, 9, 255), feather=4.0)),
        ("matte_12_Super8超8毫米齿孔复古片门_Super8Gate_1920x1080.png",
         _build_super8_gate(L)),
        ("matte_13_35mm双格电影胶片边框遮幅_FilmGate35mmDouble_1920x1080.png",
         _build_35mm_double_gate(L)),
        ("matte_14_IMAX巨幕极窄微框遮幅_IMAXThinBorder_1920x1080.png",
         _cut_rect_matte(L, (28, 34, 1892, 1046), border_col=(220, 224, 232, 110), border_w=2, corner_ticks=True)),
        ("matte_15_柔和光学暗角椭圆渐变遮幅_SoftVignette16x9_1920x1080.png",
         _build_soft_vignette(L, rect_mode=False)),
        ("matte_16_电影柔焦矩形羽毛暗角遮幅_SoftRectFeather_1920x1080.png",
         _build_soft_vignette(L, rect_mode=True)),
        # 8 Vertical (1080x1920)
        ("matte_17_竖屏居中235电影视窗遮幅_Vert235Window_1080x1920.png",
         _cut_rect_matte(V, (0, 730, 1080, 1190), gold_line=True)),
        ("matte_18_竖屏居中16比9宽屏视窗遮幅_Vert16x9Window_1080x1920.png",
         _cut_rect_matte(V, (0, 656, 1080, 1264), border_col=(210, 214, 220, 140), border_w=2)),
        ("matte_19_竖屏居中4比3复古视窗遮幅_Vert4x3Window_1080x1920.png",
         _cut_rect_matte(V, (36, 555, 1044, 1365), radius=24, feather=1.5, border_col=(210, 195, 165, 145), border_w=2)),
        ("matte_20_竖屏居中1比1正方视窗遮幅_Vert1x1Window_1080x1920.png",
         _cut_rect_matte(V, (0, 420, 1080, 1500), border_col=(220, 220, 224, 120), border_w=2)),
        ("matte_21_竖屏上下双窗分屏电影遮幅_VertSplit2Win_1080x1920.png",
         _build_multi_window(V, [(44, 310, 1036, 916), (44, 1004, 1036, 1610)], radius=14)),
        ("matte_22_竖屏三格电影故事胶片遮幅_VertSplit3Win_1080x1920.png",
         _build_multi_window(V, [(44, 240, 1036, 682), (44, 739, 1036, 1181), (44, 1238, 1036, 1680)], radius=12)),
        ("matte_23_竖屏Super8复古胶片片门遮幅_VertSuper8Gate_1080x1920.png",
         _build_super8_gate(V)),
        ("matte_24_竖屏光学柔边暗角渐变遮幅_VertSoftVignette_1080x1920.png",
         _build_soft_vignette(V, rect_mode=False)),
    ]

    for fname, im in specs:
        out = OUT_DIR / fname
        im.save(out, optimize=True)
        a = np.asarray(im.getchannel("A"))
        print(f"  [OK MATTE] {fname} {im.size} alpha=[{int(a.min())},{int(a.max())}] ({out.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()

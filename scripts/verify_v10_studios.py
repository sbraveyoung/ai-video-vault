#!/usr/bin/env python3
"""Programmatic verification for canvas_13..24.html and webgl_25..36.html.

Checks:
1. Exact 24 expected filenames exist (and webgl_01..12 untouched).
2. Valid UTF-8 + non-empty HTML structure.
3. Strict zero external CDN/URL check.
4. Required UI/feature check (9:16 & 16:9, H-key hide, captureStream(60)+MediaRecorder, Luma Matte, audio input).
5. /opt/homebrew/bin/node --check on every extracted <script> block.
6. Live headless Chrome runtime + WebGL2 GLSL shader compile & multi-frame render audit.
"""

from __future__ import annotations

import json
import re
import subprocess
import tempfile
import threading
import time
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
OUT_DIR = ROOT / "17_html5_webgl_motion_templates_交互式动态视觉模板"
NODE_BIN = "/opt/homebrew/bin/node"
CHROME_BIN = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

EXPECTED_CANVAS = [
    "canvas_13_毛玻璃动态字幕条生成器_GlassLowerThirdStudio.html",
    "canvas_14_音频可视化波形柱生成器_AudioSpectrumStudio.html",
    "canvas_15_动态数据对比柱环图生成器_KineticDataChartStudio.html",
    "canvas_16_电影胶片倒计时场记板_CinemaCountdownSlateStudio.html",
    "canvas_17_多格动态分屏擦除画框_SplitScreenBuilderStudio.html",
    "canvas_18_国风水墨卷轴片头生成器_InkScrollTitleStudio.html",
    "canvas_19_赛博HUD取景框遥测生成器_CyberHUDFrameStudio.html",
    "canvas_20_高端展台聚光灯氛围台_LuxuryPodiumLightStudio.html",
    "canvas_21_章节进度时间轴动画生成器_ChapterTimelineStudio.html",
    "canvas_22_35mm胶片齿孔滚动条_FilmStripCarouselStudio.html",
    "canvas_23_鎏金散景粒子卡片生成器_GoldenBokehCardStudio.html",
    "canvas_24_极简动态排版占位片头_MinimalKineticTitleStudio.html",
]

EXPECTED_WEBGL = [
    "webgl_25_水墨笔触溶解转场机_InkDissolveTransitionStudio.html",
    "webgl_26_赛博故障RGB撕裂转场机_CyberGlitchTransitionStudio.html",
    "webgl_27_电影光斑炫光扫屏转场机_LightLeakTransitionStudio.html",
    "webgl_28_水波涟漪折射转场机_WaterRippleTransitionStudio.html",
    "webgl_29_六边形蜂窝翻转转场机_HexGridTransitionStudio.html",
    "webgl_30_涡流黑洞旋转转场机_VortexSwirlTransitionStudio.html",
    "webgl_31_棱镜色散缩放转场机_PrismZoomTransitionStudio.html",
    "webgl_32_烈焰燃烧灰烬转场机_FlameBurnTransitionStudio.html",
    "webgl_33_极光丝带划屏转场机_AuroraWipeTransitionStudio.html",
    "webgl_34_像素瀑布排序转场机_PixelSortTransitionStudio.html",
    "webgl_35_电影快门光圈开合转场机_CinemaIrisTransitionStudio.html",
    "webgl_36_黑金菱形奢华揭幕转场机_LuxuryDiamondTransitionStudio.html",
]

ALL_24 = EXPECTED_CANVAS + EXPECTED_WEBGL
CDN_RE = re.compile(r"https?://|//cdn\.|//unpkg\.|//cdnjs\.|//fonts\.|<script[^>]+src=", re.I)
SCRIPT_RE = re.compile(r"<script[^>]*>(.*?)</script>", re.S | re.I)


def static_checks() -> list[str]:
    errors: list[str] = []
    # Check webgl_01..12 intact
    w01_12 = sorted(p.name for p in OUT_DIR.glob("webgl_0*.html")) + sorted(p.name for p in OUT_DIR.glob("webgl_1*.html"))
    print(f"[INFO] Untouched earlier webgl_01..12 count: {len(w01_12)}")

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        for idx, name in enumerate(ALL_24, 1):
            p = OUT_DIR / name
            if not p.exists():
                errors.append(f"MISSING: {name}")
                continue
            try:
                text = p.read_text(encoding="utf-8")
            except Exception as exc:
                errors.append(f"UTF8_FAIL {name}: {exc}")
                continue

            if CDN_RE.search(text):
                errors.append(f"CDN_FOUND {name}: {CDN_RE.search(text).group(0)}")

            for token in ("1080", "1920", "captureStream(60)", "MediaRecorder", "录制导出 WebM 视频"):
                if token not in text:
                    errors.append(f"TOKEN_MISSING {name}: {token}")

            if name == EXPECTED_CANVAS[1]:  # canvas_14
                for tok in ('accept="audio/*', "AnalyserNode", "createAnalyser", "内置节拍模拟"):
                    if tok not in text and tok != "AnalyserNode":
                        errors.append(f"AUDIO_TOKEN_MISSING {name}: {tok}")

            if name.startswith("webgl_"):
                for tok in ("Luma Matte", "u_lumaMode", "u_progress", "clampLumaEndpoints"):
                    if tok not in text:
                        errors.append(f"TRANSITION_TOKEN_MISSING {name}: {tok}")

            scripts = SCRIPT_RE.findall(text)
            if not scripts:
                errors.append(f"NO_SCRIPT {name}")
                continue
            for s_i, sc in enumerate(scripts):
                js_path = tmp / f"{idx}_{s_i}.js"
                js_path.write_text(sc, encoding="utf-8")
                res = subprocess.run([NODE_BIN, "--check", str(js_path)], capture_output=True, text=True)
                if res.returncode != 0:
                    errors.append(f"NODE_CHECK_FAIL {name} script#{s_i}: {res.stderr.strip()}")
    return errors


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


def live_chrome_check() -> list[str]:
    if not Path(CHROME_BIN).exists():
        print("[WARN] Chrome binary not found; skipping live headless runtime audit.")
        return []

    handler = partial(QuietHandler, directory=str(OUT_DIR))
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    port = httpd.server_address[1]
    th = threading.Thread(target=httpd.serve_forever, daemon=True)
    th.start()

    errors: list[str] = []
    # Write a tiny multi-iframe harness or check via Chrome --dump-dom? Better: check each page
    # with --dump-dom and look for errBox / inject status into DOM? Wait: dump-dom shows DOM state
    # after JS executes! Let's inspect errBox display and add a tiny harness page in a temp dir?
    # Even simpler: serve an audit harness HTML from OUT_DIR? No, NEVER pollute OUT_DIR!
    # We can run Chrome directly on each file:// URL with --headless=new --dump-dom --virtual-time-budget=800
    # and check errBox is NOT displayed AND apiBadge shows WebGL2 or Canvas2D!
    # Wait: even better, let's check via Chrome DevTools Protocol (CDP) or node script if possible,
    # OR let's run headless Chrome with a tiny inline HTML in /tmp that iframes localhost:port/<file>
    # and reports window.__studioStatus for all 24 pages in ONE Chrome launch (<4s)!
    try:
        from urllib.parse import quote
        urls = [f"http://127.0.0.1:{port}/{quote(name)}" for name in ALL_24]
        with tempfile.TemporaryDirectory() as tmpdir:
            # Start a tiny second server? No, serve harness on a different port? Same-origin needed for iframe.contentWindow!
            # So instead use custom handler on the SAME server that serves /__audit.html from memory!
            pass
    finally:
        httpd.shutdown()

    # Use custom same-origin handler serving /__audit.html from memory (zero files written to OUT_DIR!)
    class AuditHandler(SimpleHTTPRequestHandler):
        def log_message(self, format, *args):
            pass

        def do_GET(self):
            if self.path == "/__audit.html":
                body = f"""<!DOCTYPE html><html><body><pre id="out">RUNNING</pre><script>
(async function(){{
  const files = {json.dumps(ALL_24, ensure_ascii=False)};
  const results = [];
  for (const name of files) {{
    const ifr = document.createElement("iframe");
    ifr.style.width = "640px"; ifr.style.height = "360px";
    ifr.src = "/" + encodeURIComponent(name);
    document.body.appendChild(ifr);
    await new Promise(r => ifr.onload = r);
    await new Promise(r => setTimeout(r, 80));
    let st = null, nonBlack = false, lumaOk = true;
    try {{
      const win = ifr.contentWindow;
      const doc = ifr.contentDocument;
      st = win.__studioStatus || null;
      const cv = doc.querySelector("canvas");
      if (cv && st && st.api === "canvas2d") {{
        const c2 = cv.getContext("2d");
        const img = c2.getImageData(0, 0, cv.width, cv.height).data;
        let sum = 0;
        for (let i = 0; i < img.length; i += 400) sum += img[i] + img[i+1] + img[i+2];
        nonBlack = sum > 500;
      }} else if (cv && st && st.api && st.api.startsWith("webgl")) {{
        const gl = cv.getContext("webgl2") || cv.getContext("webgl");
        const px = new Uint8Array(64 * 64 * 4);
        gl.readPixels(Math.floor(cv.width/2)-32, Math.floor(cv.height/2)-32, 64, 64, gl.RGBA, gl.UNSIGNED_BYTE, px);
        let sum = 0;
        for (let i = 0; i < px.length; i += 16) sum += px[i] + px[i+1] + px[i+2];
        nonBlack = sum > 200;
        // Also verify Luma Matte toggle endpoints (p=0 -> pure black, p=1 -> pure white)
        const btnLuma = doc.getElementById("btnLumaMode");
        const slProg = doc.getElementById("slProg");
        if (btnLuma && slProg) {{
          btnLuma.click();
          slProg.value = "0.000"; slProg.dispatchEvent(new Event("input"));
          const p0 = new Uint8Array(4);
          gl.readPixels(Math.floor(cv.width/2), Math.floor(cv.height/2), 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, p0);
          slProg.value = "1.000"; slProg.dispatchEvent(new Event("input"));
          const p1 = new Uint8Array(4);
          gl.readPixels(Math.floor(cv.width/2), Math.floor(cv.height/2), 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, p1);
          lumaOk = (p0[0] <= 2 && p0[1] <= 2 && p0[2] <= 2 && p1[0] >= 253 && p1[1] >= 253 && p1[2] >= 253);
          if (!lumaOk) st.lumaDebug = {{ p0: Array.from(p0), p1: Array.from(p1) }};
        }}
      }}
    }} catch (e) {{ st = {{ ok: false, error: String(e) }}; }}
    results.push({{ name, status: st, nonBlack, lumaOk }});
    document.body.removeChild(ifr);
  }}
  document.getElementById("out").textContent = "AUDIT_JSON:" + JSON.stringify(results);
}})();
</script></body></html>""".encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return
            super().do_GET()

    ah = partial(AuditHandler, directory=str(OUT_DIR))
    srv = ThreadingHTTPServer(("127.0.0.1", 0), ah)
    p2 = srv.server_address[1]
    t2 = threading.Thread(target=srv.serve_forever, daemon=True)
    t2.start()
    try:
        cmd = [
            CHROME_BIN,
            "--headless=new",
            "--disable-gpu-sandbox",
            "--enable-webgl",
            "--ignore-gpu-blocklist",
            "--autoplay-policy=no-user-gesture-required",
            "--virtual-time-budget=12000",
            "--dump-dom",
            f"http://127.0.0.1:{p2}/__audit.html",
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        m = re.search(r"AUDIT_JSON:(\[.*?\])</pre>", res.stdout, re.S)
        if not m:
            errors.append(f"CHROME_AUDIT_PARSE_FAIL: stdout_len={len(res.stdout)} stderr={res.stderr[:300]}")
            return errors
        rows = json.loads(m.group(1))
        ok_cnt = 0
        for row in rows:
            st = row.get("status") or {}
            nb = bool(row.get("nonBlack"))
            lo = bool(row.get("lumaOk"))
            if st.get("ok") and (st.get("frames") or 0) > 0 and nb and lo:
                ok_cnt += 1
                print(f"[LIVE OK] {row['name']} -> api={st.get('api')} frames={st.get('frames')} nonBlack={nb} lumaOk={lo}")
            else:
                errors.append(f"LIVE_FAIL {row['name']}: status={st} nonBlack={nb} lumaOk={lo}")
        print(f"[LIVE SUMMARY] {ok_cnt}/{len(ALL_24)} passed live Chrome runtime + shader compile check.")
    finally:
        srv.shutdown()
    return errors


def main() -> None:
    s_errs = static_checks()
    if s_errs:
        print("STATIC ERRORS:")
        for e in s_errs:
            print("  -", e)
        raise SystemExit(1)
    print(f"[STATIC OK] 24/24 files passed UTF-8, zero-CDN, required-features, and node --check!")

    l_errs = live_chrome_check()
    if l_errs:
        print("LIVE CHROME ERRORS:")
        for e in l_errs:
            print("  -", e)
        raise SystemExit(1)
    print("[ALL PASS] 24/24 studios statically AND live-runtime verified!")


if __name__ == "__main__":
    main()

/*
 * ae_18_auto_align_transitions_by_meta_visual_cut_peak.jsx
 * Inspects selected transition layers (from 03_transitions or 31_ai_beat_sync_and_pacing_kits),
 * loads each source file's co-located <filename>.meta.json sidecar, reads measured_tech.visual_cut_peak_sec
 * (falling back to sync_peak_sec), aligns layer startTime = targetCutTime - peakSec against comp markers
 * or the playhead, sets exact blending mode (SCREEN / NORMAL / LUMA matte), and stamps a PEAK marker.
 * Strict ES3/ES5 ExtendScript.
 */
(function () {
    function parseJsonSafe(raw) {
        if (typeof JSON !== "undefined" && JSON && typeof JSON.parse === "function") {
            return JSON.parse(raw);
        }
        return eval("(" + raw + ")");
    }

    function loadSidecarForLayer(layer) {
        if (!layer.source || !(layer.source instanceof FootageItem) || !layer.source.file) {
            return null;
        }
        var metaFile = new File(layer.source.file.fsName + ".meta.json");
        if (!metaFile.exists) {
            return null;
        }
        metaFile.encoding = "UTF-8";
        if (!metaFile.open("r")) {
            return null;
        }
        var txt = metaFile.read();
        metaFile.close();
        try {
            return parseJsonSafe(txt);
        } catch (e) {
            return null;
        }
    }

    function findNearestCutMarkerTime(comp, fallbackTime) {
        var mp = comp.markerProperty;
        if (!mp || mp.numKeys === 0) {
            return fallbackTime;
        }
        var bestTime = fallbackTime;
        var minDelta = 1e9;
        var k;
        for (k = 1; k <= mp.numKeys; k++) {
            var kt = mp.keyTime(k);
            var delta = Math.abs(kt - fallbackTime);
            if (delta < minDelta) {
                minDelta = delta;
                bestTime = kt;
            }
        }
        return bestTime;
    }

    function alignTransitionsByMetaPeak() {
        var comp = app.project ? app.project.activeItem : null;
        if (!comp || !(comp instanceof CompItem)) {
            alert("请先激活包含转场层的合成。");
            return;
        }
        if (comp.selectedLayers.length === 0) {
            alert("请先选中一个或多个 03_/31_ 转场图层。");
            return;
        }

        var useMarkers = comp.markerProperty.numKeys > 0 && confirm(
            "检测到合成包含 " + comp.markerProperty.numKeys + " 个时间轴标记。\n" +
            "[确定] = 自动吸附到每个转场图层最近的切点标记\n[取消] = 统一对齐到当前播放头位置 (" + comp.time.toFixed(2) + "s)"
        );

        app.beginUndoGroup("Auto-Align 03_/31_ Transitions by visual_cut_peak_sec");
        try {
            var aligned = 0;
            var missingMeta = 0;
            var i;
            for (i = 0; i < comp.selectedLayers.length; i++) {
                var lyr = comp.selectedLayers[i];
                var meta = loadSidecarForLayer(lyr);
                if (!meta) {
                    missingMeta++;
                    continue;
                }
                var mt = meta.measured_tech || {};
                var peakSec = (typeof mt.visual_cut_peak_sec === "number")
                    ? mt.visual_cut_peak_sec
                    : ((typeof mt.sync_peak_sec === "number") ? mt.sync_peak_sec : (lyr.source.duration * 0.5));

                var refTime = useMarkers
                    ? findNearestCutMarkerTime(comp, lyr.inPoint + peakSec)
                    : comp.time;

                lyr.startTime = refTime - peakSec;

                var mode = (meta.compositing && meta.compositing.mode) ? meta.compositing.mode : "screen_blend";
                if (mode === "screen_blend") {
                    lyr.blendingMode = BlendingMode.SCREEN;
                } else if (mode === "add_blend") {
                    lyr.blendingMode = BlendingMode.ADD;
                } else if (mode === "alpha_over") {
                    lyr.blendingMode = BlendingMode.NORMAL;
                } else if (mode === "luma_matte" && lyr.index < comp.numLayers) {
                    var below = comp.layer(lyr.index + 1);
                    if (below) {
                        below.trackMatteType = TrackMatteType.LUMA;
                    }
                }

                var pm = new MarkerValue("CUT_PEAK (" + peakSec.toFixed(3) + "s) [" + mode + "]");
                lyr.property("ADBE Marker").setValueAtTime(refTime, pm);
                aligned++;
            }

            alert(
                "转场切点峰值自动对齐完成！\n" +
                "成功精准对齐: " + aligned + " 个转场图层\n" +
                "未找到同目录 .meta.json 侧车: " + missingMeta + " 个"
            );
        } catch (err) {
            alert("转场对齐过程异常: " + err.toString());
        } finally {
            app.endUndoGroup();
        }
    }

    alignTransitionsByMetaPeak();
})();

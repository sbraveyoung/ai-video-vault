/*
 * ae_30_batch_snap_44_alpha_wipes_to_layer_cuts.jsx
 * Scans selected video layers in the active composition to collect cut boundaries (outPoints),
 * imports a chosen category 44_ true-alpha opaque wipe (.webm/.mov) along with its .meta.json
 * sidecar (visual_cut_peak_sec / opaque_peak_sec), and places a frame-accurate wipe layer
 * straddling every cut so the 100% opaque sweep peak lands directly on each edit boundary.
 * Strict ES3/ES5 ExtendScript.
 */
(function () {
    function parseJsonSafe(raw) {
        if (typeof JSON !== "undefined" && JSON && typeof JSON.parse === "function") {
            return JSON.parse(raw);
        }
        return eval("(" + raw + ")");
    }

    function readSidecarJson(mediaFile) {
        var metaFile = new File(mediaFile.fsName + ".meta.json");
        if (!metaFile.exists) {
            return null;
        }
        metaFile.encoding = "UTF-8";
        if (!metaFile.open("r")) {
            return null;
        }
        var raw = metaFile.read();
        metaFile.close();
        try {
            return parseJsonSafe(raw);
        } catch (err) {
            return null;
        }
    }

    function dedupeAndSortTimes(times, minGapSec) {
        times.sort(function (a, b) {
            return a - b;
        });
        var out = [];
        var i;
        for (i = 0; i < times.length; i++) {
            if (out.length === 0 || (times[i] - out[out.length - 1]) >= minGapSec) {
                out.push(times[i]);
            }
        }
        return out;
    }

    function snapAlphaWipesToCuts() {
        var comp = app.project.activeItem;
        if (!comp || !(comp instanceof CompItem)) {
            alert("请先打开并激活目标合成（CompItem），并选中需要跨切转场的镜头图层。");
            return;
        }

        var selected = comp.selectedLayers;
        if (!selected || selected.length < 2) {
            alert("请至少选中 2 个连续剪辑的镜头图层，脚本将自动读取其硬切点并铺设 44_ 全遮挡转场。");
            return;
        }

        var wipeFile = File.openDialog("选择 44_ 真透明全遮挡转场素材 (alpha_trans_*.webm / .mov)", "*.webm;*.mov;*.mp4");
        if (!wipeFile) {
            return;
        }

        var meta = readSidecarJson(wipeFile) || {};
        var mt = meta.measured_tech || {};
        var peakSec = 0.6667;
        if (typeof mt.visual_cut_peak_sec === "number") {
            peakSec = mt.visual_cut_peak_sec;
        } else if (typeof mt.opaque_peak_sec === "number") {
            peakSec = mt.opaque_peak_sec;
        }
        var wipeDur = (typeof mt.duration_sec === "number") ? mt.duration_sec : 1.4;

        var rawCuts = [];
        var i;
        for (i = 0; i < selected.length; i++) {
            var outT = selected[i].outPoint;
            if (outT > 0.25 && outT < (comp.duration - 0.15)) {
                rawCuts.push(outT);
            }
        }

        var cutTimes = dedupeAndSortTimes(rawCuts, 0.20);
        if (cutTimes.length === 0) {
            alert("未在所选图层中检测到有效内部硬切点（所有图层均抵达合成末尾）。");
            return;
        }

        app.beginUndoGroup("Batch Snap 44_ Alpha Wipes to Layer Cuts");
        try {
            var bin = app.project.items.addFolder("_44_AlphaWipes_AutoSnap");
            var wipeItem = app.project.importFile(new ImportOptions(wipeFile));
            wipeItem.parentFolder = bin;
            if (wipeItem.duration > 0) {
                wipeDur = wipeItem.duration;
            }

            var frameDur = 1.0 / comp.frameRate;
            var placedCount = 0;
            var c;
            for (c = 0; c < cutTimes.length; c++) {
                var cutT = Math.round(cutTimes[c] / frameDur) * frameDur;
                var startT = Math.max(0.0, cutT - peakSec);
                var wipeLyr = comp.layers.add(wipeItem, wipeDur);
                wipeLyr.name = "44_AlphaWipe_" + (c + 1) + "_Cut@" + cutT.toFixed(2) + "s";
                wipeLyr.startTime = startT;
                wipeLyr.label = 14;
                wipeLyr.moveToBeginning();

                if (wipeItem.width > 0 && wipeItem.height > 0 && (wipeItem.width !== comp.width || wipeItem.height !== comp.height)) {
                    var sx = (comp.width / wipeItem.width) * 100.0;
                    var sy = (comp.height / wipeItem.height) * 100.0;
                    wipeLyr.property("ADBE Transform Group").property("ADBE Scale").setValue([sx, sy]);
                }

                comp.markerProperty.setValueAtTime(cutT, new MarkerValue("44_ALPHA_OPAQUE_PEAK #" + (c + 1)));
                placedCount += 1;
            }

            alert(
                "44_ 真透明全遮挡转场批量跨切对齐完成！\n" +
                "已铺设转场数: " + placedCount + " 处 | 遮挡主峰偏移: -" + peakSec.toFixed(4) + "s"
            );
        } catch (runErr) {
            alert("44_ 转场批量对齐失败: " + runErr.toString());
        } finally {
            app.endUndoGroup();
        }
    }

    snapAlphaWipesToCuts();
})();

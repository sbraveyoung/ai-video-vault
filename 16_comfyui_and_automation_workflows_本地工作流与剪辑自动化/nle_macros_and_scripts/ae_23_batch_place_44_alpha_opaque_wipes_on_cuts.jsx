/*
 * ae_23_batch_place_44_alpha_opaque_wipes_on_cuts.jsx
 * Scans selected video layers in the active After Effects composition to detect all sequential
 * editorial cut points, imports true-alpha VP9 opaque-wipe transitions from category 44_,
 * reads each transition's sidecar peak opaque timestamp (visual_cut_peak_sec / opaque_peak_sec),
 * and places them cleanly over each cut point in Normal Alpha-Over mode with cover scaling.
 * Strict ES3/ES5 ExtendScript.
 */
(function () {
    function parseJsonSafe(raw) {
        if (typeof JSON !== "undefined" && JSON && typeof JSON.parse === "function") {
            return JSON.parse(raw);
        }
        return eval("(" + raw + ")");
    }

    function readTextFile(fileObj) {
        fileObj.encoding = "UTF-8";
        if (!fileObj.open("r")) {
            return null;
        }
        var txt = fileObj.read();
        fileObj.close();
        return txt;
    }

    function readOpaquePeakSec(mediaFile, fallbackDur) {
        var metaFile = new File(mediaFile.fsName + ".meta.json");
        var peak = fallbackDur * 0.5;
        if (!metaFile.exists) {
            return peak;
        }
        try {
            var raw = readTextFile(metaFile);
            if (!raw) {
                return peak;
            }
            var data = parseJsonSafe(raw);
            var mt = data.measured_tech || {};
            if (typeof mt.visual_cut_peak_sec === "number") {
                return mt.visual_cut_peak_sec;
            }
            if (typeof mt.opaque_peak_sec === "number") {
                return mt.opaque_peak_sec;
            }
            if (typeof mt.peak_opaque_sec === "number") {
                return mt.peak_opaque_sec;
            }
        } catch (err) {}
        return peak;
    }

    function detectCutPoints(comp) {
        var targets = [];
        var i;
        if (comp.selectedLayers && comp.selectedLayers.length >= 2) {
            for (i = 0; i < comp.selectedLayers.length; i++) {
                if (comp.selectedLayers[i].hasVideo) {
                    targets.push(comp.selectedLayers[i]);
                }
            }
        } else {
            for (i = 1; i <= comp.numLayers; i++) {
                var lyr = comp.layer(i);
                if (lyr.hasVideo && !lyr.adjustmentLayer && lyr.enabled) {
                    targets.push(lyr);
                }
            }
        }

        targets.sort(function (a, b) {
            return a.inPoint - b.inPoint;
        });

        var cuts = [];
        for (i = 0; i < targets.length - 1; i++) {
            var tCut = targets[i].outPoint;
            if (Math.abs(targets[i + 1].inPoint - tCut) <= 0.15 && tCut > 0.2 && tCut < comp.duration - 0.2) {
                cuts.push(tCut);
            }
        }
        return cuts;
    }

    function scaleLayerCover(layer, compW, compH) {
        if (!layer.width || !layer.height) {
            return;
        }
        var s = Math.max((compW / layer.width) * 100.0, (compH / layer.height) * 100.0);
        layer.property("ADBE Transform Group").property("ADBE Scale").setValue([s, s]);
        layer.property("ADBE Transform Group").property("ADBE Position").setValue([compW * 0.5, compH * 0.5]);
    }

    function runAlphaWipePlacer() {
        var comp = app.project ? app.project.activeItem : null;
        if (!comp || !(comp instanceof CompItem)) {
            alert("请先激活包含主轨镜头切点的合成 (Composition)。");
            return;
        }

        var cuts = detectCutPoints(comp);
        if (cuts.length === 0) {
            alert("未检测到首尾相接的视频硬切点。请选中主轨镜头层或确保图层首尾相连。");
            return;
        }

        var wipeFolder = Folder.selectDialog("选择 44_ 真透明 Alpha 转场目录 (44_ai_optical_transitions_alpha_webm_*)");
        if (!wipeFolder) {
            return;
        }

        var aspectTag = (comp.height > comp.width) ? "9x16" : "16x9";
        var allFiles = wipeFolder.getFiles(function (f) {
            if (!(f instanceof File)) {
                return false;
            }
            var n = f.displayName.toLowerCase();
            var isVideo = (n.indexOf(".webm") !== -1 || n.indexOf(".mov") !== -1);
            return isVideo && n.indexOf(aspectTag) !== -1;
        });

        if (!allFiles || allFiles.length === 0) {
            allFiles = wipeFolder.getFiles("*.webm");
        }
        if (!allFiles || allFiles.length === 0) {
            alert("未在所选目录找到适配 " + aspectTag + " 的真透明转场文件。");
            return;
        }

        app.beginUndoGroup("Batch Place 44_ Alpha Opaque Wipes");
        try {
            var bin = app.project.items.addFolder("_44_AlphaWipes_" + aspectTag);
            var cache = {};
            var placed = 0;
            var i;

            for (i = 0; i < cuts.length; i++) {
                var srcFile = allFiles[i % allFiles.length];
                var item = cache[srcFile.fsName];
                if (!item) {
                    item = app.project.importFile(new ImportOptions(srcFile));
                    item.parentFolder = bin;
                    cache[srcFile.fsName] = item;
                }

                var peakSec = readOpaquePeakSec(srcFile, item.duration || 1.4);
                var wipeLyr = comp.layers.add(item);
                wipeLyr.name = "AlphaWipe_" + (i + 1) + "_" + srcFile.displayName.replace(/\.[^.]+$/, "");
                wipeLyr.startTime = Math.max(0, cuts[i] - peakSec);
                wipeLyr.blendingMode = BlendingMode.NORMAL;
                wipeLyr.label = 10;
                scaleLayerCover(wipeLyr, comp.width, comp.height);
                wipeLyr.moveToBeginning();

                wipeLyr.property("ADBE Marker").setValueAtTime(cuts[i], new MarkerValue("100%_OPAQUE_CUT_PEAK"));
                placed += 1;
            }

            alert(
                "44_ 真透明 Alpha 全遮挡转场批量铺设完成！\n" +
                "匹配画幅: " + aspectTag + " | 检测到切点: " + cuts.length + " 处 | 已铺设转场: " + placed + " 个。"
            );
        } catch (runErr) {
            alert("铺设 44_ 真透明转场失败: " + runErr.toString());
        } finally {
            app.endUndoGroup();
        }
    }

    runAlphaWipePlacer();
})();

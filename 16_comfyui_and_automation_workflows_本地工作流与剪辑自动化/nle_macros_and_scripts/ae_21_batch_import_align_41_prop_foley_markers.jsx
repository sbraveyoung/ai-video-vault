/*
 * ae_21_batch_import_align_41_prop_foley_markers.jsx
 * Batch-imports category 41_ prop foley WAV assets matching active comp markers (or selected
 * foley files), reads sibling <file>.meta.json measured_tech.sync_peak_sec & recommended_gain_db,
 * and aligns each foley transient peak to exact comp marker timestamps with marker annotations.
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
        var content = fileObj.read();
        fileObj.close();
        return content;
    }

    function readFoleySidecar(wavFile) {
        var metaFile = new File(wavFile.fsName + ".meta.json");
        var info = {
            peakSec: 0.0,
            gainDb: -10.0,
            label: wavFile.displayName.replace(/\.wav$/i, "")
        };
        if (!metaFile.exists) {
            return info;
        }
        try {
            var raw = readTextFile(metaFile);
            if (!raw) {
                return info;
            }
            var data = parseJsonSafe(raw);
            if (data.measured_tech && typeof data.measured_tech.sync_peak_sec === "number") {
                info.peakSec = data.measured_tech.sync_peak_sec;
            }
            if (data.compositing && typeof data.compositing.recommended_gain_db === "number") {
                info.gainDb = data.compositing.recommended_gain_db;
            }
            if (data.asset_id) {
                info.label = data.asset_id;
            }
        } catch (err) {}
        return info;
    }

    function collectCompMarkers(comp) {
        var markers = [];
        var mProp = comp.markerProperty;
        var i;
        if (mProp && mProp.numKeys > 0) {
            for (i = 1; i <= mProp.numKeys; i++) {
                var mv = mProp.keyValue(i);
                markers.push({
                    time: mProp.keyTime(i),
                    comment: (mv && mv.comment) ? String(mv.comment) : ("Foley_" + i)
                });
            }
        }
        return markers;
    }

    function findBestFoleyForComment(comment, wavFiles) {
        var lower = comment.toLowerCase();
        var tokens = lower.split(/[^a-z0-9\u4e00-\u9fa5]+/);
        var bestFile = null;
        var bestScore = 0;
        var i, j;
        for (i = 0; i < wavFiles.length; i++) {
            var fname = wavFiles[i].displayName.toLowerCase();
            var score = 0;
            for (j = 0; j < tokens.length; j++) {
                if (tokens[j].length >= 2 && fname.indexOf(tokens[j]) !== -1) {
                    score += 1;
                }
            }
            if (score > bestScore) {
                bestScore = score;
                bestFile = wavFiles[i];
            }
        }
        return bestFile;
    }

    function runFoleyBatchAligner() {
        var comp = app.project ? app.project.activeItem : null;
        if (!comp || !(comp instanceof CompItem)) {
            alert("请先打开并选中一个目标合成 (Composition)，并在合成标尺上添加动作/道具标记。");
            return;
        }

        var markers = collectCompMarkers(comp);
        if (markers.length === 0) {
            var usePlayhead = confirm("当前合成没有合成标记 (Comp Markers)。是否在当前时间指针 (" + comp.time.toFixed(2) + "s) 处对齐所选 41_ 道具拟音？");
            if (!usePlayhead) {
                return;
            }
            markers.push({ time: comp.time, comment: "PLAYHEAD_FOLEY" });
        }

        var folder = Folder.selectDialog("选择 41_ 短剧道具拟音目录 (41_ai_drama_prop_foley_and_impacts_*)");
        if (!folder) {
            return;
        }

        var wavFiles = folder.getFiles("*.wav");
        if (!wavFiles || wavFiles.length === 0) {
            alert("所选目录未发现 .wav 道具拟音文件。");
            return;
        }

        app.beginUndoGroup("Batch Import & Align 41_ Prop Foley");
        try {
            var bin = app.project.items.addFolder("_41_Foley_Aligned_" + comp.name);
            var importCache = {};
            var placedCount = 0;
            var i;

            for (i = 0; i < markers.length; i++) {
                var mk = markers[i];
                var matched = findBestFoleyForComment(mk.comment, wavFiles);
                if (!matched) {
                    matched = wavFiles[i % wavFiles.length];
                }
                var key = matched.fsName;
                var item = importCache[key];
                if (!item) {
                    item = app.project.importFile(new ImportOptions(matched));
                    item.parentFolder = bin;
                    importCache[key] = item;
                }

                var meta = readFoleySidecar(matched);
                var startSec = mk.time - meta.peakSec;
                if (startSec < 0) {
                    startSec = 0;
                }

                var audioLyr = comp.layers.add(item);
                audioLyr.name = "Foley_" + (i + 1) + "_" + meta.label;
                audioLyr.startTime = startSec;
                audioLyr.label = 11;

                var lvlProp = audioLyr.property("ADBE Audio Group").property("ADBE Audio Levels");
                if (lvlProp) {
                    lvlProp.setValue([meta.gainDb, meta.gainDb]);
                }

                var layerMarker = new MarkerValue("PEAK@" + meta.peakSec.toFixed(3) + "s -> " + mk.comment);
                audioLyr.property("ADBE Marker").setValueAtTime(mk.time, layerMarker);
                placedCount += 1;
            }

            alert(
                "41_ 道具拟音瞬态峰值对齐完成！\n" +
                "合成: " + comp.name + "\n" +
                "已对齐拟音层: " + placedCount + " 条（已按 .meta.json sync_peak_sec 自动提前对点并设置推荐电平）。"
            );
        } catch (runErr) {
            alert("批量对齐 41_ 拟音失败: " + runErr.toString());
        } finally {
            app.endUndoGroup();
        }
    }

    runFoleyBatchAligner();
})();

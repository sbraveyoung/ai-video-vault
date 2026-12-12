/*
 * ae_14_auto_markers_and_cut_layers_from_beatgrid.jsx
 * Reads 31_ai_beat_sync_and_pacing_kits beatgrid_*.json, stamps color-coded comp beat/bar/energy
 * markers across the active composition, automatically trims and sequences selected footage layers
 * to match exact cut boundaries, and places transition-alignment guide markers at overlay_start_sec.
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
            throw new Error("无法打开文件: " + fileObj.fsName);
        }
        var txt = fileObj.read();
        fileObj.close();
        return txt;
    }

    function energyToLabelColor(energy) {
        if (energy === "drop" || energy === "climax") {
            return 1;
        }
        if (energy === "hook") {
            return 2;
        }
        if (energy === "build") {
            return 9;
        }
        return 8;
    }

    function applyBeatGridToComp() {
        var comp = app.project ? app.project.activeItem : null;
        if (!comp || !(comp instanceof CompItem)) {
            alert("请先激活目标合成 (Active CompItem required).");
            return;
        }

        var gridFile = File.openDialog("选择 31_ 卡点节奏网格 JSON (beatgrid_*.json)", "*.json");
        if (!gridFile) {
            return;
        }

        var grid;
        try {
            grid = parseJsonSafe(readTextFile(gridFile));
        } catch (err) {
            alert("BeatGrid JSON 解析失败: " + err.toString());
            return;
        }

        var cuts = grid.cuts || [];
        if (cuts.length === 0) {
            alert("该 JSON 未包含 cuts 切点数组。");
            return;
        }

        var selectedLayers = [];
        var i;
        for (i = 0; i < comp.selectedLayers.length; i++) {
            selectedLayers.push(comp.selectedLayers[i]);
        }

        app.beginUndoGroup("Apply 31_ BeatGrid Markers & Cut Sequence");
        try {
            var compMarkers = comp.markerProperty;
            var gridDuration = grid.actual_grid_duration_sec || grid.target_duration_sec || comp.duration;
            if (gridDuration > comp.duration) {
                comp.duration = gridDuration;
            }

            var transGuideNull = comp.layers.addNull(comp.duration);
            transGuideNull.name = "_BeatGrid_Transitions_" + (grid.bpm || 120) + "BPM";
            transGuideNull.guideLayer = true;
            transGuideNull.label = 11;

            var sequencedCount = 0;
            var transitionCueCount = 0;

            for (i = 0; i < cuts.length; i++) {
                var c = cuts[i];
                var tStart = typeof c.time_sec === "number" ? c.time_sec : 0;
                var dur = typeof c.shot_duration_sec === "number" ? c.shot_duration_sec : 1.0;
                var energy = c.shot_energy || "beat";
                var camHint = c.camera_motion_hint || "static";

                var mv = new MarkerValue(
                    "CUT#" + (i + 1) + " B" + (c.bar || 1) + "." + (c.beat_in_bar || 1) + " [" + energy.toUpperCase() + "]"
                );
                mv.duration = dur;
                mv.comment = "BPM=" + (grid.bpm || 120) + " | motion=" + camHint;
                mv.label = energyToLabelColor(energy);
                compMarkers.setValueAtTime(tStart, mv);

                if (c.transition_asset && typeof c.transition_asset.overlay_start_sec === "number") {
                    var tmv = new MarkerValue("TRANS: " + (c.transition_asset.mode || "screen_blend"));
                    tmv.comment = c.transition_asset.path || "";
                    tmv.duration = c.transition_asset.duration_sec || 1.0;
                    transGuideNull.property("ADBE Marker").setValueAtTime(c.transition_asset.overlay_start_sec, tmv);
                    transitionCueCount++;
                }

                if (selectedLayers.length > 0) {
                    var srcLayer = selectedLayers[i % selectedLayers.length];
                    var targetLayer = (i < selectedLayers.length) ? srcLayer : srcLayer.duplicate();
                    targetLayer.startTime = tStart;
                    targetLayer.inPoint = tStart;
                    targetLayer.outPoint = tStart + dur;
                    targetLayer.label = energyToLabelColor(energy);
                    targetLayer.comment = "BeatGrid cut#" + (i + 1) + " (" + energy + ", " + camHint + ")";
                    sequencedCount++;
                }
            }

            alert(
                "31_ 卡点节奏模板应用完成 (" + (grid.title_en || grid.grid_id || "BeatGrid") + ")\n" +
                "写入合成切点标记: " + cuts.length + " 个 (" + (grid.bpm || 120) + " BPM)\n" +
                "转场峰值引导标记: " + transitionCueCount + " 个\n" +
                "已按节拍精准裁剪排布图层: " + sequencedCount + " 段"
            );
        } catch (runErr) {
            alert("应用卡点网格出错: " + runErr.toString());
        } finally {
            app.endUndoGroup();
        }
    }

    applyBeatGridToComp();
})();

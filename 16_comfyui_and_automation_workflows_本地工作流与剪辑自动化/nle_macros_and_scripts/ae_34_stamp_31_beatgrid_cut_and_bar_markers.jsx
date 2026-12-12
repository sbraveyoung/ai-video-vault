/*
 * ae_34_stamp_31_beatgrid_cut_and_bar_markers.jsx
 * Imports a category 31_ beat-sync pacing grid JSON (beatgrid_*.json), stamps comp markers
 * for every bar/cut timestamp (annotated with shot_energy and camera_motion_hint), and if
 * footage layers are selected in the active comp, trims and sequences them consecutively to
 * lock every cut point onto exact BPM beat boundaries.
 * Strict ES3/ES5 ExtendScript.
 */
(function () {
    function parseJsonSafe(raw) {
        if (typeof JSON !== "undefined" && JSON && typeof JSON.parse === "function") {
            return JSON.parse(raw);
        }
        return eval("(" + raw + ")");
    }

    function readTextFile(f) {
        f.encoding = "UTF-8";
        if (!f.open("r")) {
            return null;
        }
        var raw = f.read();
        f.close();
        return raw;
    }

    function stampBeatgridAndSequenceLayers() {
        var comp = app.project.activeItem;
        if (!comp || !(comp instanceof CompItem)) {
            alert("请先激活目标合成（CompItem），可选中若干空镜图层以自动按 31_ 节拍表裁切排布。");
            return;
        }

        var gridFile = File.openDialog("选择 31_ AI卡点节奏网格 JSON (beatgrid_*.json)", "*.json");
        if (!gridFile) {
            return;
        }

        var raw = readTextFile(gridFile);
        if (!raw) {
            alert("无法读取 31_ 节拍网格文件。");
            return;
        }

        var grid;
        try {
            grid = parseJsonSafe(raw);
        } catch (err) {
            alert("节拍网格 JSON 解析失败: " + err.toString());
            return;
        }

        var cuts = (grid.cuts && grid.cuts instanceof Array) ? grid.cuts : [];
        if (cuts.length === 0) {
            alert("选中的 JSON 不包含有效 cuts 数组。");
            return;
        }

        var bpm = (typeof grid.bpm === "number") ? grid.bpm : 120;
        var frameDur = 1.0 / comp.frameRate;

        app.beginUndoGroup("Stamp 31_ Beatgrid Markers & Lock Selected Cuts");
        try {
            var selLayers = [];
            var s;
            for (s = 0; s < comp.selectedLayers.length; s++) {
                selLayers.push(comp.selectedLayers[s]);
            }

            var markersStamped = 0;
            var layersSnapped = 0;
            var i;
            for (i = 0; i < cuts.length; i++) {
                var item = cuts[i];
                if (!item || typeof item.time_sec !== "number") {
                    continue;
                }
                var tSnap = Math.round(item.time_sec / frameDur) * frameDur;
                var energy = item.shot_energy ? String(item.shot_energy) : "beat";
                var cam = item.camera_motion_hint ? String(item.camera_motion_hint) : "static";
                var barTag = (typeof item.bar === "number") ? ("B" + item.bar + "." + (item.beat_in_bar || 1)) : ("CUT" + (i + 1));
                var comment = barTag + " | " + energy.toUpperCase() + " | " + cam;

                var mv = new MarkerValue(comment);
                if (typeof item.shot_duration_sec === "number" && item.shot_duration_sec > 0) {
                    mv.duration = item.shot_duration_sec;
                }
                comp.markerProperty.setValueAtTime(tSnap, mv);
                markersStamped += 1;

                if (i < selLayers.length) {
                    var lyr = selLayers[i];
                    var durSec = (typeof item.shot_duration_sec === "number" && item.shot_duration_sec > 0)
                        ? item.shot_duration_sec
                        : ((i + 1 < cuts.length && typeof cuts[i + 1].time_sec === "number")
                            ? Math.max(frameDur, cuts[i + 1].time_sec - item.time_sec)
                            : 2.0);
                    var endSnap = Math.round((tSnap + durSec) / frameDur) * frameDur;
                    var shift = tSnap - lyr.inPoint;
                    lyr.startTime = lyr.startTime + shift;
                    lyr.inPoint = tSnap;
                    lyr.outPoint = Math.min(comp.duration, endSnap);
                    layersSnapped += 1;
                }
            }

            alert(
                "31_ 卡点节拍网格同步完成！\n" +
                "BPM: " + bpm + " | 已打点卡点标记: " + markersStamped + " 个 | 已精准对齐选定镜头: " + layersSnapped + " 层。"
            );
        } catch (runErr) {
            alert("31_ 节拍表打点失败: " + runErr.toString());
        } finally {
            app.endUndoGroup();
        }
    }

    stampBeatgridAndSequenceLayers();
})();

/*
 * ae_13_import_camcurve_keyframes_to_camera_null.jsx
 * Imports parametric 60fps camera motion keyframes from 32_ai_camera_movement_and_shake_presets
 * (camcurve_*.json) onto a newly created 2D or 3D Camera Control Null in the active AE Comp,
 * applies overscan scale protection, writes Position/Scale/Rotation keyframes & motion-blur slider,
 * and parents currently selected layers (or the active CameraLayer) to the rig.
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
        var content = fileObj.read();
        fileObj.close();
        return content;
    }

    function importCamCurveToNull() {
        var comp = app.project ? app.project.activeItem : null;
        if (!comp || !(comp instanceof CompItem)) {
            alert("请先选中一个目标合成 (Please select an active CompItem first).");
            return;
        }

        var jsonFile = File.openDialog("选择 32_ 运镜曲线预设 JSON (camcurve_*.json)", "*.json");
        if (!jsonFile) {
            return;
        }

        var data;
        try {
            data = parseJsonSafe(readTextFile(jsonFile));
        } catch (err) {
            alert("JSON 解析失败: " + err.toString());
            return;
        }

        var keyframes = data.keyframes_60fps || data.keyframes || [];
        if (!keyframes || keyframes.length === 0) {
            alert("未在 JSON 中找到 keyframes_60fps 关键帧数组。");
            return;
        }

        var use3D = confirm("是否将控制空对象设为 3D 摄像机控制层？\n[确定] = 3D Null (可挂接 3D Camera)\n[取消] = 2D Null (直接驱动 2D 镜头)");
        var overscan = (typeof data.overscan_factor === "number" && data.overscan_factor > 1.0) ? data.overscan_factor : 1.06;
        var presetId = data.preset_id || jsonFile.displayName.replace(/\.json$/i, "");
        var startOffset = comp.time;

        app.beginUndoGroup("Import 32_ CamCurve Keyframes (" + presetId + ")");
        try {
            var selected = [];
            var i;
            for (i = 0; i < comp.selectedLayers.length; i++) {
                selected.push(comp.selectedLayers[i]);
            }

            var nullLayer = comp.layers.addNull(comp.duration);
            nullLayer.name = "CamRig_" + presetId;
            nullLayer.startTime = 0;
            nullLayer.threeDLayer = use3D;

            var cx = comp.width * 0.5;
            var cy = comp.height * 0.5;
            var times = [];
            var posVals = [];
            var scaleVals = [];
            var rotVals = [];
            var mbVals = [];

            var frameStep = Math.max(1, Math.round((data.fps || 60) / comp.frameRate));
            for (i = 0; i < keyframes.length; i += frameStep) {
                var kf = keyframes[i];
                var t = startOffset + (typeof kf.t === "number" ? kf.t : (i / (data.fps || 60)));
                var dxPx = (kf.dx_norm || 0) * comp.width;
                var dyPx = (kf.dy_norm || 0) * comp.height;
                var zMul = (typeof kf.zoom === "number" ? kf.zoom : 1.0) * overscan;
                var roll = kf.roll_deg || 0;
                var mbw = kf.motion_blur_weight || 0;

                times.push(t);
                if (use3D) {
                    var zOffset = (1.0 - (1.0 / zMul)) * -800.0;
                    posVals.push([cx + dxPx, cy + dyPx, zOffset]);
                    scaleVals.push([zMul * 100.0, zMul * 100.0, 100.0]);
                } else {
                    posVals.push([cx + dxPx, cy + dyPx]);
                    scaleVals.push([zMul * 100.0, zMul * 100.0]);
                }
                rotVals.push(roll);
                mbVals.push(mbw * 100.0);
            }

            var xform = nullLayer.property("ADBE Transform Group");
            xform.property("ADBE Position").setValuesAtTimes(times, posVals);
            xform.property("ADBE Scale").setValuesAtTimes(times, scaleVals);
            if (use3D) {
                xform.property("ADBE Rotate Z").setValuesAtTimes(times, rotVals);
            } else {
                xform.property("ADBE Rotate Z").setValuesAtTimes(times, rotVals);
            }

            var mbFx = nullLayer.property("ADBE Effect Parade").addProperty("ADBE Slider Control");
            mbFx.name = "MotionBlur_Weight_Pct";
            mbFx.property("ADBE Slider Control-0001").setValuesAtTimes(times, mbVals);

            var parentedCount = 0;
            for (i = 0; i < selected.length; i++) {
                if (selected[i] !== nullLayer && !selected[i].locked) {
                    if (use3D && !selected[i].threeDLayer && !(selected[i] instanceof CameraLayer)) {
                        selected[i].threeDLayer = true;
                    }
                    selected[i].parent = nullLayer;
                    selected[i].motionBlur = true;
                    parentedCount++;
                }
            }
            comp.motionBlur = true;

            var marker = new MarkerValue("CAMCURVE: " + (data.name_zh || presetId) + " | overscan=" + overscan);
            nullLayer.property("ADBE Marker").setValueAtTime(startOffset, marker);

            alert(
                "已成功导入 32_ 运镜曲线 [" + presetId + "]\n" +
                "写入关键帧: " + times.length + " 帧 (" + (use3D ? "3D" : "2D") + " Null)\n" +
                "安全过扫缩放: " + Math.round(overscan * 100) + "% | 已父级绑定图层: " + parentedCount
            );
        } catch (runErr) {
            alert("导入运镜关键帧出错: " + runErr.toString());
        } finally {
            app.endUndoGroup();
        }
    }

    importCamCurveToNull();
})();

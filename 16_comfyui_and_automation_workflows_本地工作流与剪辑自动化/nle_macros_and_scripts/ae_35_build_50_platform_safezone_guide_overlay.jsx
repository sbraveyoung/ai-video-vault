/*
 * ae_35_build_50_platform_safezone_guide_overlay.jsx
 * Imports a category 50_ multi-platform publish profile JSON (pub_profile_*.json), builds a
 * non-rendering Guide Layer rig in the active composition visualizing translucent red platform
 * UI danger zones (ui_danger_zones_px), a crisp cyan UI-safe bounding frame (ui_safe_bbox_px),
 * and a top corner broadcast spec HUD label (resolution, fps, LUFS, true peak).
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

    function addGuideBox(comp, name, bbox, fillRgb, opacityPct, parentNull, isStrokeOnly) {
        var w = Math.max(4, Math.round(bbox[2]));
        var h = Math.max(4, Math.round(bbox[3]));
        var cx = bbox[0] + w * 0.5;
        var cy = bbox[1] + h * 0.5;

        var shp = comp.layers.addShape();
        shp.name = name;
        shp.guideLayer = true;
        shp.label = isStrokeOnly ? 10 : 1;

        var contents = shp.property("ADBE Root Vectors Group");
        var grp = contents.addProperty("ADBE Vector Group");
        var vecs = grp.property("ADBE Vectors Group");
        var rect = vecs.addProperty("ADBE Vector Shape - Rect");
        rect.property("ADBE Vector Rect Size").setValue([w, h]);

        if (isStrokeOnly) {
            var st = vecs.addProperty("ADBE Vector Graphic - Stroke");
            st.property("ADBE Vector Stroke Color").setValue([fillRgb[0], fillRgb[1], fillRgb[2], 1.0]);
            st.property("ADBE Vector Stroke Width").setValue(4);
        } else {
            var fl = vecs.addProperty("ADBE Vector Graphic - Fill");
            fl.property("ADBE Vector Fill Color").setValue([fillRgb[0], fillRgb[1], fillRgb[2], 1.0]);
            var border = vecs.addProperty("ADBE Vector Graphic - Stroke");
            border.property("ADBE Vector Stroke Color").setValue([fillRgb[0], fillRgb[1], fillRgb[2], 0.9]);
            border.property("ADBE Vector Stroke Width").setValue(2);
        }

        shp.property("ADBE Transform Group").property("ADBE Position").setValue([cx, cy]);
        shp.property("ADBE Transform Group").property("ADBE Opacity").setValue(opacityPct);
        shp.parent = parentNull;
        shp.locked = true;
        return shp;
    }

    function buildPlatformSafeZoneGuide() {
        var comp = app.project.activeItem;
        if (!comp || !(comp instanceof CompItem)) {
            alert("请先激活目标合成（CompItem），再生成 50_ 平台安全区非渲染参考层。");
            return;
        }

        var profFile = File.openDialog("选择 50_ 多平台发布规范 JSON (pub_profile_*.json)", "*.json");
        if (!profFile) {
            return;
        }

        var raw = readTextFile(profFile);
        if (!raw) {
            alert("无法读取 50_ 平台发布规范 JSON 文件。");
            return;
        }

        var prof;
        try {
            prof = parseJsonSafe(raw);
        } catch (err) {
            alert("规范 JSON 解析失败: " + err.toString());
            return;
        }

        var res = prof.resolution || {};
        var refW = res.width || comp.width;
        var refH = res.height || comp.height;
        var sx = comp.width / refW;
        var sy = comp.height / refH;

        app.beginUndoGroup("Build 50_ Platform Safe-Zone Guide Overlay");
        try {
            var rootNull = comp.layers.addNull(comp.duration);
            rootNull.name = "GUIDE_50_" + (prof.profile_id || "PlatformSafeZone");
            rootNull.guideLayer = true;
            rootNull.label = 14;
            rootNull.property("ADBE Transform Group").property("ADBE Position").setValue([0, 0]);

            var dangerZones = (prof.ui_danger_zones_px && prof.ui_danger_zones_px instanceof Array) ? prof.ui_danger_zones_px : [];
            var d;
            for (d = 0; d < dangerZones.length; d++) {
                var dz = dangerZones[d];
                if (dz && dz.bbox && dz.bbox.length === 4) {
                    var scaledDz = [dz.bbox[0] * sx, dz.bbox[1] * sy, dz.bbox[2] * sx, dz.bbox[3] * sy];
                    addGuideBox(comp, "DANGER_" + (dz.label || ("zone_" + (d + 1))), scaledDz, [0.95, 0.22, 0.24], 26, rootNull, false);
                }
            }

            if (prof.ui_safe_bbox_px && prof.ui_safe_bbox_px.length === 4) {
                var sb = prof.ui_safe_bbox_px;
                var scaledSafe = [sb[0] * sx, sb[1] * sy, sb[2] * sx, sb[3] * sy];
                addGuideBox(comp, "SAFE_UI_BOUNDARY", scaledSafe, [0.16, 0.90, 0.96], 88, rootNull, true);
            }

            var hudTxt = comp.layers.addText(
                "50_ SAFE-ZONE GUIDE (NON-RENDERING)\r" +
                (prof.platform_zh || prof.platform || "Platform") + " | " + refW + "x" + refH + " @" + (prof.fps || comp.frameRate) + "fps | " +
                "LUFS " + (prof.target_lufs || -14) + " / TP " + (prof.true_peak_dbtp || -1.5) + "dBTP"
            );
            hudTxt.name = "GUIDE_50_SpecReadout";
            hudTxt.guideLayer = true;
            hudTxt.label = 10;
            var tp = hudTxt.property("ADBE Text Properties").property("ADBE Text Document");
            var doc = tp.value;
            doc.fontSize = Math.max(18, Math.round(comp.width * 0.018));
            doc.fillColor = [0.20, 0.92, 0.98];
            doc.justification = ParagraphJustification.LEFT_JUSTIFY;
            tp.setValue(doc);
            hudTxt.property("ADBE Transform Group").property("ADBE Position").setValue([Math.round(comp.width * 0.04), Math.round(comp.height * 0.05)]);
            hudTxt.parent = rootNull;
            hudTxt.locked = true;

            alert(
                "50_ 平台非渲染安全区参考图层已创建（导出成片时自动隐藏）！\n" +
                "目标档位: " + (prof.title_zh || prof.profile_id) + "\n" +
                "红色遮挡危险区: " + dangerZones.length + " 块 | 青色安全框已锁定。"
            );
        } catch (runErr) {
            alert("50_ 安全区参考层构建失败: " + runErr.toString());
        } finally {
            app.endUndoGroup();
        }
    }

    buildPlatformSafeZoneGuide();
})();

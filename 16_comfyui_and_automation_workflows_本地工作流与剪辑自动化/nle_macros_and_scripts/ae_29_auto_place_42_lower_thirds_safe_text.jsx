/*
 * ae_29_auto_place_42_lower_thirds_safe_text.jsx
 * Imports a category 42_ broadcast lower-third alpha plate (.webm/.mov), reads its co-located
 * .meta.json sidecar (primary_text_bbox_px, secondary_text_bbox_px, text_hold_window_sec,
 * recommended_primary_text_hex, recommended_secondary_text_hex), and constructs synchronized
 * primary + secondary box-text layers parented to the lower-third plate at current comp time.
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

    function hexToRgb01(hexStr, fallbackRgb) {
        if (typeof hexStr !== "string") {
            return fallbackRgb;
        }
        var cleaned = hexStr.replace(/^#/, "");
        if (cleaned.length !== 6) {
            return fallbackRgb;
        }
        var r = parseInt(cleaned.substring(0, 2), 16) / 255.0;
        var g = parseInt(cleaned.substring(2, 4), 16) / 255.0;
        var b = parseInt(cleaned.substring(4, 6), 16) / 255.0;
        if (isNaN(r) || isNaN(g) || isNaN(b)) {
            return fallbackRgb;
        }
        return [r, g, b];
    }

    function createBoundedTextLayer(comp, name, textStr, bbox, fontScale, rgb01, startSec, holdWin, plateDur, parentLayer) {
        var boxW = Math.max(120, Math.round(bbox[2]));
        var boxH = Math.max(36, Math.round(bbox[3]));
        var lyr = comp.layers.addBoxText([boxW, boxH]);
        lyr.name = name;
        lyr.label = 11;
        lyr.inPoint = startSec;
        lyr.outPoint = Math.min(comp.duration, startSec + plateDur);

        var tProp = lyr.property("ADBE Text Properties").property("ADBE Text Document");
        var doc = tProp.value;
        doc.text = textStr;
        doc.fontSize = Math.max(18, Math.round(boxH * fontScale));
        doc.fillColor = rgb01;
        doc.justification = ParagraphJustification.LEFT_JUSTIFY;
        tProp.setValue(doc);

        var pos = lyr.property("ADBE Transform Group").property("ADBE Position");
        pos.setValue([bbox[0] + boxW * 0.5, bbox[1] + boxH * 0.5]);

        var fadeInStart = startSec + Math.max(0.05, holdWin[0] - 0.25);
        var fadeInEnd = startSec + holdWin[0];
        var fadeOutStart = startSec + holdWin[1];
        var fadeOutEnd = Math.min(comp.duration, startSec + Math.min(plateDur, holdWin[1] + 0.30));

        var op = lyr.property("ADBE Transform Group").property("ADBE Opacity");
        op.setValueAtTime(fadeInStart, 0);
        op.setValueAtTime(fadeInEnd, 100);
        op.setValueAtTime(fadeOutStart, 100);
        op.setValueAtTime(fadeOutEnd, 0);

        lyr.parent = parentLayer;
        return lyr;
    }

    function placeLowerThirdWithSafeText() {
        var comp = app.project.activeItem;
        if (!comp || !(comp instanceof CompItem)) {
            alert("请先激活目标合成（CompItem），再运行 42_ 字幕条自动装配脚本。");
            return;
        }

        var l3File = File.openDialog("选择 42_ 栏目字幕条透明素材 (l3rd_alpha_*.webm / .mov)", "*.webm;*.mov;*.mp4");
        if (!l3File) {
            return;
        }

        var primaryTxt = prompt("输入主标题文字（例如：专题章节 / 行业术语名称）：", "核心机制拆解 · 第一章");
        if (primaryTxt === null) {
            return;
        }
        var secondaryTxt = prompt("输入副标题说明（例如：数据来源 / 时间地点标注）：", "DATA SOURCE · ARCHIVE 2026");
        if (secondaryTxt === null) {
            secondaryTxt = "";
        }

        var meta = readSidecarJson(l3File) || {};
        var mt = meta.measured_tech || {};
        var plateW = mt.width || comp.width;
        var plateH = mt.height || comp.height;
        var scaleX = comp.width / plateW;
        var scaleY = comp.height / plateH;

        var pBox = mt.primary_text_bbox_px || [Math.round(plateW * 0.08), Math.round(plateH * 0.74), Math.round(plateW * 0.45), Math.round(plateH * 0.08)];
        var sBox = mt.secondary_text_bbox_px || [Math.round(plateW * 0.08), Math.round(plateH * 0.83), Math.round(plateW * 0.42), Math.round(plateH * 0.055)];
        var holdWin = mt.text_hold_window_sec || [0.6, 3.4];

        var pScaled = [pBox[0] * scaleX, pBox[1] * scaleY, pBox[2] * scaleX, pBox[3] * scaleY];
        var sScaled = [sBox[0] * scaleX, sBox[1] * scaleY, sBox[2] * scaleX, sBox[3] * scaleY];

        var pRgb = hexToRgb01(mt.recommended_primary_text_hex, [0.97, 0.97, 0.98]);
        var sRgb = hexToRgb01(mt.recommended_secondary_text_hex, [0.85, 0.88, 0.92]);

        app.beginUndoGroup("Auto-Place 42_ Lower-Third + Safe Text");
        try {
            var bin = app.project.items.addFolder("_42_LowerThird_Import");
            var footItem = app.project.importFile(new ImportOptions(l3File));
            footItem.parentFolder = bin;

            var startSec = comp.time;
            var plateDur = mt.duration_sec || footItem.duration || 4.0;
            var plateLyr = comp.layers.add(footItem, plateDur);
            plateLyr.name = "42_LowerThird_" + l3File.displayName.replace(/\.[^\.]+$/, "");
            plateLyr.startTime = startSec;
            plateLyr.label = 9;
            if (plateW !== comp.width || plateH !== comp.height) {
                plateLyr.property("ADBE Transform Group").property("ADBE Scale").setValue([scaleX * 100.0, scaleY * 100.0]);
            }

            createBoundedTextLayer(comp, "L3RD_Primary_Title", primaryTxt, pScaled, 0.56, pRgb, startSec, holdWin, plateDur, plateLyr);
            if (secondaryTxt.length > 0) {
                createBoundedTextLayer(comp, "L3RD_Secondary_Sub", secondaryTxt, sScaled, 0.54, sRgb, startSec, holdWin, plateDur, plateLyr);
            }

            comp.markerProperty.setValueAtTime(startSec + holdWin[0], new MarkerValue("42_L3RD_HOLD_IN: " + primaryTxt));
            alert(
                "42_ 栏目字幕条与安全框双栏文本装配完成！\n" +
                "入点: " + startSec.toFixed(2) + "s | 停留窗口: [" + holdWin[0] + "s, " + holdWin[1] + "s]"
            );
        } catch (runErr) {
            alert("42_ 字幕条装配失败: " + runErr.toString());
        } finally {
            app.endUndoGroup();
        }
    }

    placeLowerThirdWithSafeText();
})();

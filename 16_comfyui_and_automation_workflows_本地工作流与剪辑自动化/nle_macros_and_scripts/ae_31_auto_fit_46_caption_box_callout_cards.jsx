/*
 * ae_31_auto_fit_46_caption_box_callout_cards.jsx
 * Imports a category 46_ non-human RGBA caption box / quote card (.png), reads its .meta.json
 * sidecar (text_safe_bbox_px, recommended_text_hex, recommended_accent_hex), creates a bounded
 * multi-line quote text layer + accent indicator bar inside the exact safe box, and animates a
 * crisp 0.35s pop-in and 0.30s fade-out anchored to a shared control null.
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
        var c = hexStr.replace(/^#/, "");
        if (c.length !== 6) {
            return fallbackRgb;
        }
        var r = parseInt(c.substring(0, 2), 16) / 255.0;
        var g = parseInt(c.substring(2, 4), 16) / 255.0;
        var b = parseInt(c.substring(4, 6), 16) / 255.0;
        if (isNaN(r) || isNaN(g) || isNaN(b)) {
            return fallbackRgb;
        }
        return [r, g, b];
    }

    function autoFitCaptionBoxCard() {
        var comp = app.project.activeItem;
        if (!comp || !(comp instanceof CompItem)) {
            alert("请先激活目标合成（CompItem），再运行 46_ 信息框安全文本卡片脚本。");
            return;
        }

        var boxFile = File.openDialog("选择 46_ 非人物透明信息框 PNG (box_*.png)", "*.png");
        if (!boxFile) {
            return;
        }

        var quoteText = prompt("输入信息框正文（可用 \\n 换行）：", "关键结论：\\n三项核心指标在 24 小时内同步跃升 42%。");
        if (quoteText === null) {
            return;
        }
        quoteText = quoteText.replace(/\\n/g, "\r");

        var durInput = prompt("输入卡片停留时长（秒）：", "4.5");
        var holdDur = parseFloat(durInput);
        if (isNaN(holdDur) || holdDur < 1.0) {
            holdDur = 4.5;
        }

        var meta = readSidecarJson(boxFile) || {};
        var mt = meta.measured_tech || {};
        var srcW = mt.width || comp.width;
        var srcH = mt.height || comp.height;
        var sx = comp.width / srcW;
        var sy = comp.height / srcH;

        var safe = mt.text_safe_bbox_px || [Math.round(srcW * 0.14), Math.round(srcH * 0.38), Math.round(srcW * 0.72), Math.round(srcH * 0.22)];
        var boxX = safe[0] * sx;
        var boxY = safe[1] * sy;
        var boxW = Math.max(160, safe[2] * sx);
        var boxH = Math.max(80, safe[3] * sy);

        var textRgb = hexToRgb01(mt.recommended_text_hex, [0.97, 0.98, 0.99]);
        var accentRgb = hexToRgb01(mt.recommended_accent_hex, [0.22, 0.74, 0.97]);

        app.beginUndoGroup("Auto-Fit 46_ Caption Box Callout Card");
        try {
            var bin = app.project.items.addFolder("_46_CaptionBoxes");
            var boxItem = app.project.importFile(new ImportOptions(boxFile));
            boxItem.parentFolder = bin;

            var t0 = comp.time;
            var t1 = Math.min(comp.duration, t0 + holdDur);
            var ctrlNull = comp.layers.addNull(holdDur);
            ctrlNull.name = "46_CardCtrl_" + Math.round(t0 * 10);
            ctrlNull.startTime = t0;
            ctrlNull.inPoint = t0;
            ctrlNull.outPoint = t1;
            ctrlNull.property("ADBE Transform Group").property("ADBE Position").setValue([boxX + boxW * 0.5, boxY + boxH * 0.5]);

            var boxLyr = comp.layers.add(boxItem, holdDur);
            boxLyr.name = "46_BoxPlate_" + boxFile.displayName.replace(/\.png$/i, "");
            boxLyr.startTime = t0;
            boxLyr.inPoint = t0;
            boxLyr.outPoint = t1;
            boxLyr.label = 10;
            if (srcW !== comp.width || srcH !== comp.height) {
                boxLyr.property("ADBE Transform Group").property("ADBE Scale").setValue([sx * 100.0, sy * 100.0]);
            }
            boxLyr.parent = ctrlNull;

            var barH = Math.max(6, Math.round(boxH * 0.032));
            var barW = Math.round(boxW * 0.28);
            var accentBar = comp.layers.addSolid(accentRgb, "46_AccentRuleBar", barW, barH, 1.0, holdDur);
            accentBar.startTime = t0;
            accentBar.inPoint = t0;
            accentBar.outPoint = t1;
            accentBar.property("ADBE Transform Group").property("ADBE Position").setValue([boxX + barW * 0.5, boxY + barH]);
            accentBar.parent = ctrlNull;

            var padTop = barH * 3.0;
            var txtLyr = comp.layers.addBoxText([Math.round(boxW), Math.round(Math.max(48, boxH - padTop))]);
            txtLyr.name = "46_QuoteText_SafeFitted";
            txtLyr.startTime = t0;
            txtLyr.inPoint = t0;
            txtLyr.outPoint = t1;
            txtLyr.label = 11;

            var tProp = txtLyr.property("ADBE Text Properties").property("ADBE Text Document");
            var tDoc = tProp.value;
            tDoc.text = quoteText;
            var approxFont = Math.round(Math.min(boxH * 0.20, (boxW / Math.max(8, Math.min(22, quoteText.length))) * 1.15));
            tDoc.fontSize = Math.max(22, Math.min(64, approxFont));
            tDoc.fillColor = textRgb;
            tDoc.justification = ParagraphJustification.LEFT_JUSTIFY;
            tProp.setValue(tDoc);
            txtLyr.property("ADBE Transform Group").property("ADBE Position").setValue([boxX + boxW * 0.5, boxY + padTop + (boxH - padTop) * 0.5]);
            txtLyr.parent = ctrlNull;

            var sc = ctrlNull.property("ADBE Transform Group").property("ADBE Scale");
            sc.setValueAtTime(t0, [92, 92]);
            sc.setValueAtTime(t0 + 0.24, [101.5, 101.5]);
            sc.setValueAtTime(t0 + 0.36, [100, 100]);

            var fadeOutS = Math.max(t0 + 0.5, t1 - 0.30);
            var layersToFade = [boxLyr, accentBar, txtLyr];
            var k;
            for (k = 0; k < layersToFade.length; k++) {
                var op = layersToFade[k].property("ADBE Transform Group").property("ADBE Opacity");
                op.setValueAtTime(t0, 0);
                op.setValueAtTime(t0 + 0.22, 100);
                op.setValueAtTime(fadeOutS, 100);
                op.setValueAtTime(t1, 0);
            }

            comp.markerProperty.setValueAtTime(t0, new MarkerValue("46_CALLOUT_BOX_IN (" + holdDur.toFixed(1) + "s)"));
            alert(
                "46_ 透明信息框与安全区金句卡片创建完成！\n" +
                "安全框像素: [" + Math.round(boxX) + ", " + Math.round(boxY) + ", " + Math.round(boxW) + ", " + Math.round(boxH) + "]"
            );
        } catch (runErr) {
            alert("46_ 信息框卡片构建失败: " + runErr.toString());
        } finally {
            app.endUndoGroup();
        }
    }

    autoFitCaptionBoxCard();
})();

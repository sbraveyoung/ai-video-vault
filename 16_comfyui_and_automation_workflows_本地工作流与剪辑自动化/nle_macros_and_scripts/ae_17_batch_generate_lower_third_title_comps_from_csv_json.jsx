/*
 * ae_17_batch_generate_lower_third_title_comps_from_csv_json.jsx
 * Batch generates modular broadcast Lower-Third title compositions (42_ data-driven pattern)
 * from a CSV (id,title,subtitle,accent_hex,duration_sec) or JSON array manifest. Builds an
 * auto-sizing rounded glass backing plate (via sourceRectAtTime expressions), animated accent bar,
 * safe-zone aligned typography, and places all outputs in _Generated_LowerThirds folder.
 * Strict ES3/ES5 ExtendScript.
 */
(function () {
    function parseJsonSafe(raw) {
        if (typeof JSON !== "undefined" && JSON && typeof JSON.parse === "function") {
            return JSON.parse(raw);
        }
        return eval("(" + raw + ")");
    }

    function hexToRgbNorm(hexStr) {
        var clean = String(hexStr || "#38BDF8").replace(/^#/, "");
        if (clean.length !== 6) {
            return [0.22, 0.74, 0.97];
        }
        var r = parseInt(clean.substring(0, 2), 16) / 255.0;
        var g = parseInt(clean.substring(2, 4), 16) / 255.0;
        var b = parseInt(clean.substring(4, 6), 16) / 255.0;
        return [r, g, b];
    }

    function parseCsvRows(text) {
        var lines = text.replace(/\r\n/g, "\n").replace(/\r/g, "\n").split("\n");
        var out = [];
        var i;
        var headers = null;
        for (i = 0; i < lines.length; i++) {
            var line = lines[i].replace(/^\s+|\s+$/g, "");
            if (!line) {
                continue;
            }
            var cols = line.split(",");
            if (!headers) {
                headers = cols;
                continue;
            }
            var row = {};
            var c;
            for (c = 0; c < headers.length; c++) {
                var key = headers[c].replace(/^\s+|\s+$/g, "");
                row[key] = (cols[c] !== undefined) ? cols[c].replace(/^"|"$/g, "").replace(/^\s+|\s+$/g, "") : "";
            }
            out.push(row);
        }
        return out;
    }

    function createLowerThirdComp(folder, entry, idx, compW, compH) {
        var dur = parseFloat(entry.duration_sec || entry.duration || 5.0);
        if (isNaN(dur) || dur < 1.5) {
            dur = 5.0;
        }
        var idTag = entry.id || ("LT_" + (idx < 9 ? "0" : "") + (idx + 1));
        var titleText = entry.title || entry.headline || "章节主题标题";
        var subText = entry.subtitle || entry.subhead || "AI 自动化广电包装条";
        var accentRgb = hexToRgbNorm(entry.accent_hex || entry.accent || "#38BDF8");

        var comp = app.project.items.addComp(idTag + "_LowerThird", compW, compH, 1.0, dur, 30);
        comp.parentFolder = folder;

        var baseX = Math.round(compW * 0.08);
        var baseY = Math.round(compH * 0.80);

        var titleLayer = comp.layers.addText(titleText);
        titleLayer.name = "Title_Main";
        var tDoc = titleLayer.property("ADBE Text Properties").property("ADBE Text Document").value;
        tDoc.fontSize = (compW > compH) ? 46 : 42;
        tDoc.fillColor = [0.98, 0.99, 1.0];
        tDoc.justification = ParagraphJustification.LEFT_JUSTIFY;
        titleLayer.property("ADBE Text Properties").property("ADBE Text Document").setValue(tDoc);
        titleLayer.property("ADBE Transform Group").property("ADBE Position").setValue([baseX + 34, baseY]);

        var subLayer = comp.layers.addText(subText);
        subLayer.name = "Subtitle_Meta";
        var sDoc = subLayer.property("ADBE Text Properties").property("ADBE Text Document").value;
        sDoc.fontSize = (compW > compH) ? 26 : 24;
        sDoc.fillColor = [0.78, 0.86, 0.94];
        sDoc.justification = ParagraphJustification.LEFT_JUSTIFY;
        subLayer.property("ADBE Text Properties").property("ADBE Text Document").setValue(sDoc);
        subLayer.property("ADBE Transform Group").property("ADBE Position").setValue([baseX + 34, baseY + 42]);

        var plateShape = comp.layers.addShape();
        plateShape.name = "Glass_AutoSize_Plate";
        plateShape.moveAfter(subLayer);
        var rectGrp = plateShape.property("ADBE Root Vectors Group").addProperty("ADBE Vector Group");
        var rectPath = rectGrp.property("ADBE Vectors Group").addProperty("ADBE Vector Shape - Rect");
        rectPath.property("ADBE Vector Rect Size").expression =
            "var r1 = thisComp.layer('Title_Main').sourceRectAtTime(time, false);" +
            "var r2 = thisComp.layer('Subtitle_Meta').sourceRectAtTime(time, false);" +
            "[Math.max(r1.width, r2.width) + 96, r1.height + r2.height + 54];";
        rectPath.property("ADBE Vector Rect Roundness").setValue(14);
        var rectFill = rectGrp.property("ADBE Vectors Group").addProperty("ADBE Vector Graphic - Fill");
        rectFill.property("ADBE Vector Fill Color").setValue([0.06, 0.08, 0.12, 1.0]);
        plateShape.property("ADBE Transform Group").property("ADBE Opacity").setValuesAtTimes([0, 0.35, dur - 0.35, dur], [0, 86, 86, 0]);
        plateShape.property("ADBE Transform Group").property("ADBE Position").expression =
            "var r1 = thisComp.layer('Title_Main').sourceRectAtTime(time, false);" +
            "var r2 = thisComp.layer('Subtitle_Meta').sourceRectAtTime(time, false);" +
            "var w = Math.max(r1.width, r2.width) + 96;" +
            "[" + baseX + " + w * 0.5, " + (baseY + 8) + "];";

        var barShape = comp.layers.addShape();
        barShape.name = "Accent_Bar";
        var barGrp = barShape.property("ADBE Root Vectors Group").addProperty("ADBE Vector Group");
        var barRect = barGrp.property("ADBE Vectors Group").addProperty("ADBE Vector Shape - Rect");
        barRect.property("ADBE Vector Rect Size").setValue([10, 96]);
        barRect.property("ADBE Vector Rect Roundness").setValue(5);
        var barFill = barGrp.property("ADBE Vectors Group").addProperty("ADBE Vector Graphic - Fill");
        barFill.property("ADBE Vector Fill Color").setValue([accentRgb[0], accentRgb[1], accentRgb[2], 1.0]);
        barShape.property("ADBE Transform Group").property("ADBE Position").setValue([baseX + 12, baseY + 8]);
        barShape.property("ADBE Transform Group").property("ADBE Scale").setValuesAtTimes([0, 0.3, dur - 0.3, dur], [[100, 0], [100, 100], [100, 100], [100, 0]]);

        titleLayer.property("ADBE Transform Group").property("ADBE Opacity").setValuesAtTimes([0.1, 0.45, dur - 0.35, dur], [0, 100, 100, 0]);
        subLayer.property("ADBE Transform Group").property("ADBE Opacity").setValuesAtTimes([0.2, 0.55, dur - 0.35, dur], [0, 100, 100, 0]);
        return comp;
    }

    function runBatchLowerThirds() {
        var dataFile = File.openDialog("选择 42_ 标题数据表 CSV 或 JSON 文件", "*.csv;*.json");
        if (!dataFile) {
            return;
        }
        dataFile.encoding = "UTF-8";
        if (!dataFile.open("r")) {
            alert("无法读取数据文件。");
            return;
        }
        var raw = dataFile.read();
        dataFile.close();

        var records = [];
        try {
            if (/\.json$/i.test(dataFile.name)) {
                var parsed = parseJsonSafe(raw);
                records = (parsed instanceof Array) ? parsed : (parsed.items || parsed.lower_thirds || parsed.titles || []);
            } else {
                records = parseCsvRows(raw);
            }
        } catch (err) {
            alert("标题表解析失败: " + err.toString());
            return;
        }

        if (!records || records.length === 0) {
            alert("未读取到任何标题条目。");
            return;
        }

        var isVertical = confirm("选择生成画幅：\n[确定] = 9:16 竖屏 (1080x1920)\n[取消] = 16:9 横屏 (1920x1080)");
        var compW = isVertical ? 1080 : 1920;
        var compH = isVertical ? 1920 : 1080;

        app.beginUndoGroup("Batch Generate 42_ Lower-Third Comps");
        try {
            var folder = app.project.items.addFolder("_Generated_LowerThirds_" + records.length);
            var i;
            for (i = 0; i < records.length; i++) {
                createLowerThirdComp(folder, records[i], i, compW, compH);
            }
            alert("已批量生成 " + records.length + " 套自适应宽度毛玻璃下三分之一标题合成 (" + compW + "x" + compH + ")！");
        } catch (runErr) {
            alert("批量生成标题合成出错: " + runErr.toString());
        } finally {
            app.endUndoGroup();
        }
    }

    runBatchLowerThirds();
})();

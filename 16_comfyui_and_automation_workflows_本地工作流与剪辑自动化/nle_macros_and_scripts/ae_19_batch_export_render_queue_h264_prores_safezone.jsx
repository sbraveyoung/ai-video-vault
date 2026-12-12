/*
 * ae_19_batch_export_render_queue_h264_prores_safezone.jsx
 * Audits selected compositions against platform safe-zone & BT.709 even-dimension rules
 * (9:16 Douyin/WeChat/Xiaohongshu UI exclusion zones & 16:9 Bilibili/YouTube title margins),
 * hides _SAFEZONE_GUIDE reference layers, queues each comp to AE Render Queue with ProRes/H.264
 * template matching, and writes a delivery QC report JSON next to the output directory.
 * Strict ES3/ES5 ExtendScript.
 */
(function () {
    function getSafeMargins(w, h) {
        if (h > w) {
            return {
                profile: "douyin_wechat_9x16",
                topPx: Math.round(h * 0.11),
                bottomPx: Math.round(h * 0.21),
                leftPx: Math.round(w * 0.06),
                rightPx: Math.round(w * 0.14)
            };
        }
        return {
            profile: "bilibili_youtube_16x9",
            topPx: Math.round(h * 0.05),
            bottomPx: Math.round(h * 0.10),
            leftPx: Math.round(w * 0.05),
            rightPx: Math.round(w * 0.05)
        };
    }

    function auditCompSafeZone(comp) {
        var issues = [];
        if ((comp.width % 2) !== 0 || (comp.height % 2) !== 0) {
            issues.push("Non-even dimensions (" + comp.width + "x" + comp.height + ") violate yuv420p H.264");
        }
        var margins = getSafeMargins(comp.width, comp.height);
        var i;
        var hiddenGuides = 0;
        for (i = 1; i <= comp.numLayers; i++) {
            var lyr = comp.layer(i);
            if (/SAFEZONE|SAFE_ZONE|GUIDE/i.test(lyr.name) && lyr.enabled) {
                lyr.guideLayer = true;
                hiddenGuides++;
                continue;
            }
            if (lyr instanceof TextLayer && lyr.enabled && !lyr.guideLayer) {
                var pos = lyr.property("ADBE Transform Group").property("ADBE Position").value;
                var px = pos[0];
                var py = pos[1];
                if (py < margins.topPx || py > (comp.height - margins.bottomPx) ||
                    px < margins.leftPx || px > (comp.width - margins.rightPx)) {
                    issues.push("TextLayer '" + lyr.name + "' at (" + Math.round(px) + "," + Math.round(py) + ") intrudes " + margins.profile + " UI safe zone");
                }
            }
        }
        return {
            compName: comp.name,
            width: comp.width,
            height: comp.height,
            fps: comp.frameRate,
            duration: comp.duration,
            profile: margins.profile,
            hiddenGuides: hiddenGuides,
            issues: issues
        };
    }

    function pickOutputModuleTemplate(om, preferProRes) {
        var templates = om.templates;
        var targets = preferProRes
            ? ["Apple ProRes 422 HQ", "High Quality", "Lossless"]
            : ["H.264 - Match Render Settings - 15 Mbps", "H.264", "High Quality"];
        var t, k;
        for (t = 0; t < targets.length; t++) {
            for (k = 0; k < templates.length; k++) {
                if (templates[k].indexOf(targets[t]) !== -1) {
                    om.applyTemplate(templates[k]);
                    return templates[k];
                }
            }
        }
        return "(default)";
    }

    function runSafeZoneBatchQueue() {
        var comps = [];
        var i;
        if (app.project && app.project.selection) {
            for (i = 0; i < app.project.selection.length; i++) {
                if (app.project.selection[i] instanceof CompItem) {
                    comps.push(app.project.selection[i]);
                }
            }
        }
        if (comps.length === 0 && app.project && app.project.activeItem instanceof CompItem) {
            comps.push(app.project.activeItem);
        }
        if (comps.length === 0) {
            alert("请先在项目面板选中至少一个合成。");
            return;
        }

        var outFolder = Folder.selectDialog("选择批量渲染输出目录 (ProRes / H.264)");
        if (!outFolder) {
            return;
        }

        var preferProRes = confirm("选择输出母带编码预设：\n[确定] = Apple ProRes 422 HQ (.mov，推荐后期进 FFmpeg BT.709 终压)\n[取消] = H.264 MP4 直出");
        var ext = preferProRes ? ".mov" : ".mp4";

        app.beginUndoGroup("Batch Queue H.264/ProRes with Platform Safe-Zone Check");
        try {
            var reports = [];
            var warningTotal = 0;
            for (i = 0; i < comps.length; i++) {
                var c = comps[i];
                var audit = auditCompSafeZone(c);
                warningTotal += audit.issues.length;

                var rqItem = app.project.renderQueue.items.add(c);
                var om = rqItem.outputModule(1);
                var chosenTpl = pickOutputModuleTemplate(om, preferProRes);
                var safeFileName = c.name.replace(/[^a-zA-Z0-9_\-\u4e00-\u9fa5]/g, "_");
                om.file = new File(outFolder.fsName + "/" + safeFileName + ext);

                audit.outputFile = om.file.fsName;
                audit.outputModuleTemplate = chosenTpl;
                reports.push(audit);
            }

            var reportLines = ["{"];
            reportLines.push('  "exported_comps": ' + reports.length + ',');
            reportLines.push('  "safezone_warnings": ' + warningTotal + ',');
            reportLines.push('  "items": [');
            for (i = 0; i < reports.length; i++) {
                var r = reports[i];
                reportLines.push(
                    '    {"comp": "' + r.compName.replace(/"/g, '\\"') + '", "size": "' + r.width + 'x' + r.height +
                    '", "profile": "' + r.profile + '", "template": "' + r.outputModuleTemplate.replace(/"/g, '\\"') +
                    '", "warnings": ' + r.issues.length + '}' + (i < reports.length - 1 ? "," : "")
                );
            }
            reportLines.push("  ]");
            reportLines.push("}");

            var reportFile = new File(outFolder.fsName + "/ae_safezone_export_audit.json");
            reportFile.encoding = "UTF-8";
            if (reportFile.open("w")) {
                reportFile.write(reportLines.join("\n"));
                reportFile.close();
            }

            alert(
                "已将 " + comps.length + " 个合成加入渲染队列并完成安全区预检！\n" +
                "安全区越界告警: " + warningTotal + " 条\n" +
                "质检报告已落盘: " + reportFile.fsName
            );
        } catch (err) {
            alert("批量入队导出失败: " + err.toString());
        } finally {
            app.endUndoGroup();
        }
    }

    runSafeZoneBatchQueue();
})();

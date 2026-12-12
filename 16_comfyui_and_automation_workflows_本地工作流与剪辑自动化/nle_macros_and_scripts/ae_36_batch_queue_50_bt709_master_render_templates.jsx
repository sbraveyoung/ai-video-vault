/*
 * ae_36_batch_queue_50_bt709_master_render_templates.jsx
 * Reads a category 50_ platform publish profile JSON (pub_profile_*.json), queues the active
 * composition (or all selected compositions in the Project panel) into After Effects' Render
 * Queue with standardized BT.709 master file naming, applies the best matching lossless /
 * ProRes / H.264 Output Module template available, and exports a co-located shell handoff
 * script invoking FFmpeg H.264 High yuv420p BT.709 TV Range + EBU R128 loudness mastering.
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

    function pickBestOutputTemplate(om) {
        var templates = om.templates;
        var preferred = [
            "High Quality",
            "Apple ProRes 422 HQ",
            "ProRes 422",
            "H.264 - Match Render Settings - 15 Mbps",
            "Lossless"
        ];
        var p;
        var t;
        for (p = 0; p < preferred.length; p++) {
            for (t = 0; t < templates.length; t++) {
                if (templates[t].indexOf(preferred[p]) !== -1) {
                    return templates[t];
                }
            }
        }
        return null;
    }

    function collectTargetComps() {
        var comps = [];
        var sel = app.project.selection;
        var i;
        for (i = 0; i < sel.length; i++) {
            if (sel[i] instanceof CompItem) {
                comps.push(sel[i]);
            }
        }
        if (comps.length === 0 && app.project.activeItem && (app.project.activeItem instanceof CompItem)) {
            comps.push(app.project.activeItem);
        }
        return comps;
    }

    function sanitizeName(str) {
        return String(str).replace(/[^A-Za-z0-9_\-\u4e00-\u9fa5]/g, "_");
    }

    function batchQueueBt709Masters() {
        var comps = collectTargetComps();
        if (comps.length === 0) {
            alert("请先在项目面板选中至少一个合成，或激活当前合成。");
            return;
        }

        var profFile = File.openDialog("选择 50_ 目标发布平台规范 JSON (pub_profile_*.json)", "*.json");
        if (!profFile) {
            return;
        }
        var raw = readTextFile(profFile);
        if (!raw) {
            alert("无法读取 50_ 规范文件。");
            return;
        }
        var prof;
        try {
            prof = parseJsonSafe(raw);
        } catch (err) {
            alert("50_ JSON 解析失败: " + err.toString());
            return;
        }

        var outFolder = Folder.selectDialog("选择 BT.709 母版渲染输出目录");
        if (!outFolder) {
            return;
        }

        var profTag = sanitizeName(prof.profile_id || "bt709_master");
        var res = prof.resolution || {};
        var targetW = res.width || 1920;
        var targetH = res.height || 1080;
        var targetFps = prof.fps || 30;
        var targetLufs = (typeof prof.target_lufs === "number") ? prof.target_lufs : -14.0;
        var targetTp = (typeof prof.true_peak_dbtp === "number") ? prof.true_peak_dbtp : -1.5;
        var crfVal = (prof.rate_control && typeof prof.rate_control.crf === "number") ? prof.rate_control.crf : 18;

        app.beginUndoGroup("Batch Queue 50_ BT.709 Master Render Templates");
        try {
            var ffmpegLines = [
                "#!/usr/bin/env bash",
                "set -euo pipefail",
                "# Auto-generated BT.709 TV Range + EBU R128 mastering handoff for " + profTag
            ];

            var queuedCount = 0;
            var i;
            for (i = 0; i < comps.length; i++) {
                var c = comps[i];
                var rqItem = app.project.renderQueue.items.add(c);
                var om = rqItem.outputModule(1);
                var chosenTpl = pickBestOutputTemplate(om);
                if (chosenTpl) {
                    om.applyTemplate(chosenTpl);
                }

                var baseName = sanitizeName(c.name) + "__" + profTag + "_MEZZANINE";
                var outFile = new File(outFolder.fsName + "/" + baseName + ".mov");
                om.file = outFile;

                var finalMp4 = outFolder.fsName + "/" + sanitizeName(c.name) + "__" + profTag + "_BT709_FINAL.mp4";
                ffmpegLines.push(
                    "ffmpeg -y -i \"" + outFile.fsName + "\" " +
                    "-vf \"scale=" + targetW + ":" + targetH + ":force_original_aspect_ratio=increase,crop=" + targetW + ":" + targetH + ",fps=" + targetFps + ",format=yuv420p\" " +
                    "-c:v libx264 -profile:v high -level:v 4.1 -crf " + crfVal + " -pix_fmt yuv420p " +
                    "-colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -movflags +faststart " +
                    "-af \"loudnorm=I=" + targetLufs + ":TP=" + targetTp + ":LRA=9\" -c:a aac -ar 48000 -ac 2 -b:a 192k " +
                    "\"" + finalMp4 + "\""
                );
                queuedCount += 1;
            }

            var handoffFile = new File(outFolder.fsName + "/run_" + profTag + "_bt709_master.sh");
            handoffFile.encoding = "UTF-8";
            if (handoffFile.open("w")) {
                handoffFile.write(ffmpegLines.join("\n") + "\n");
                handoffFile.close();
            }

            alert(
                "50_ BT.709 母版批量渲染队列配置完成！\n" +
                "已加入渲染队列合成数: " + queuedCount + " 个\n" +
                "配套 FFmpeg 广播级转码/响度脚本已生成:\n" + handoffFile.fsName
            );
        } catch (runErr) {
            alert("批量渲染队列配置失败: " + runErr.toString());
        } finally {
            app.endUndoGroup();
        }
    }

    batchQueueBt709Masters();
})();

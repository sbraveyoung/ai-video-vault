/*
 * ae_28_auto_create_45_sonic_logo_30_endcard_outro.jsx
 * Automatically builds a broadcast-ready Outro Precomp combining a category 30_ dual-window
 * endcard backdrop and a category 45_ brand sonic logo WAV: parses both .meta.json sidecars,
 * constructs exact rounded placeholder precomp slots from endcard_slot_bboxes_px, places a
 * safe header title inside text_safe_bbox_px, and frame-aligns the 45_ sonic logo's sync_peak_sec
 * directly to the 30_ endcard's visual resolve peak.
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

    function addRoundedSlotPlaceholder(comp, bin, slotIdx, rect, dur) {
        var w = Math.max(160, Math.round(rect[2]));
        var h = Math.max(90, Math.round(rect[3]));
        var subName = "Slot_" + slotIdx + "_RecommendPreview";
        var subComp = app.project.items.addComp(subName, w, h, 1.0, dur, comp.frameRate);
        subComp.parentFolder = bin;

        var bg = subComp.layers.addSolid([0.11, 0.14, 0.20], "Placeholder_Bg", w, h, 1.0, dur);
        bg.label = 8;
        var hint = subComp.layers.addText("推荐视频槽位 0" + slotIdx + "\n(" + w + "x" + h + ")");
        var tProp = hint.property("ADBE Text Properties").property("ADBE Text Document");
        var doc = tProp.value;
        doc.fontSize = Math.round(h * 0.11);
        doc.fillColor = [0.92, 0.86, 0.68];
        doc.justification = ParagraphJustification.CENTER_JUSTIFY;
        tProp.setValue(doc);
        hint.property("ADBE Transform Group").property("ADBE Position").setValue([w * 0.5, h * 0.5]);

        var slotLyr = comp.layers.add(subComp, dur);
        slotLyr.name = "Endcard_" + subName;
        slotLyr.label = 10;
        slotLyr.property("ADBE Transform Group").property("ADBE Position").setValue([
            rect[0] + rect[2] * 0.5,
            rect[1] + rect[3] * 0.5
        ]);

        var op = slotLyr.property("ADBE Transform Group").property("ADBE Opacity");
        op.setValueAtTime(0.35, 0);
        op.setValueAtTime(0.85, 100);
        return slotLyr;
    }

    function createSonicEndcardOutro() {
        var endcardFile = File.openDialog("选择 30_ 双窗片尾底板视频 (30_endcards_*/bumper_*.mp4)", "*.mp4;*.webm;*.mov");
        if (!endcardFile) {
            return;
        }
        var sonicFile = File.openDialog("选择 45_ 品牌声音标识音频 (45_ai_sound_logos_*/mnemonic_*.wav)", "*.wav");
        if (!sonicFile) {
            return;
        }

        var endMeta = readSidecarJson(endcardFile) || {};
        var sonicMeta = readSidecarJson(sonicFile) || {};
        var endTech = endMeta.measured_tech || {};
        var sonicTech = sonicMeta.measured_tech || {};

        var compW = endTech.width || 1920;
        var compH = endTech.height || 1080;
        var fps = endTech.fps || 30;
        var visualPeak = (typeof endTech.sync_peak_sec === "number") ? endTech.sync_peak_sec : 0.95;
        var sonicPeak = (typeof sonicTech.sync_peak_sec === "number") ? sonicTech.sync_peak_sec : 0.55;
        var sonicGain = (sonicMeta.compositing && typeof sonicMeta.compositing.recommended_gain_db === "number")
            ? sonicMeta.compositing.recommended_gain_db : -8.0;

        app.beginUndoGroup("Auto-Create 45_ Sonic Logo + 30_ Dual-Window Outro Precomp");
        try {
            var bin = app.project.items.addFolder("_Outro_30_45_Precomp");
            var endItem = app.project.importFile(new ImportOptions(endcardFile));
            endItem.parentFolder = bin;
            var sonicItem = app.project.importFile(new ImportOptions(sonicFile));
            sonicItem.parentFolder = bin;

            if (endItem.width > 0 && endItem.height > 0) {
                compW = endItem.width;
                compH = endItem.height;
            }
            var compDur = Math.max(endItem.duration || 5.0, (sonicItem.duration || 3.5) + Math.max(0, visualPeak - sonicPeak));
            var compName = "Outro_DualWindow_SonicLogo_" + compW + "x" + compH;
            var outroComp = app.project.items.addComp(compName, compW, compH, 1.0, compDur, fps);
            outroComp.parentFolder = bin;

            var bgLyr = outroComp.layers.add(endItem, compDur);
            bgLyr.name = "30_Endcard_Backdrop";
            bgLyr.audioEnabled = false;
            bgLyr.label = 9;

            var slots = endTech.endcard_slot_bboxes_px;
            if (!slots || slots.length === 0) {
                if (compW >= compH) {
                    slots = [
                        [Math.round(compW * 0.08), Math.round(compH * 0.30), Math.round(compW * 0.38), Math.round(compH * 0.42)],
                        [Math.round(compW * 0.54), Math.round(compH * 0.30), Math.round(compW * 0.38), Math.round(compH * 0.42)]
                    ];
                } else {
                    slots = [
                        [Math.round(compW * 0.10), Math.round(compH * 0.24), Math.round(compW * 0.80), Math.round(compH * 0.24)],
                        [Math.round(compW * 0.10), Math.round(compH * 0.54), Math.round(compW * 0.80), Math.round(compH * 0.24)]
                    ];
                }
            }

            var s;
            for (s = 0; s < slots.length; s++) {
                var r = slots[s];
                var rectArr = (r instanceof Array) ? r : [r.x, r.y, r.w, r.h];
                addRoundedSlotPlaceholder(outroComp, bin, s + 1, rectArr, compDur);
            }

            var safeBox = endTech.text_safe_bbox_px || [Math.round(compW * 0.15), Math.round(compH * 0.07), Math.round(compW * 0.70), Math.round(compH * 0.12)];
            var titleLyr = outroComp.layers.addBoxText([safeBox[2], safeBox[3]]);
            titleLyr.name = "Outro_Header_SafeTitle";
            var tp = titleLyr.property("ADBE Text Properties").property("ADBE Text Document");
            var tDoc = tp.value;
            tDoc.text = "更多深度内容 · 欢迎订阅关注";
            tDoc.fontSize = Math.round(safeBox[3] * 0.44);
            tDoc.fillColor = [0.98, 0.94, 0.82];
            tDoc.justification = ParagraphJustification.CENTER_JUSTIFY;
            tp.setValue(tDoc);
            titleLyr.property("ADBE Transform Group").property("ADBE Position").setValue([
                safeBox[0] + safeBox[2] * 0.5,
                safeBox[1] + safeBox[3] * 0.5
            ]);

            var sonicStart = Math.max(0, visualPeak - sonicPeak);
            var sonicLyr = outroComp.layers.add(sonicItem);
            sonicLyr.name = "45_SonicLogo_" + sonicFile.displayName.replace(/\.wav$/i, "");
            sonicLyr.startTime = sonicStart;
            sonicLyr.label = 11;
            sonicLyr.property("ADBE Audio Group").property("ADBE Audio Levels").setValue([sonicGain, sonicGain]);

            outroComp.markerProperty.setValueAtTime(visualPeak, new MarkerValue("VISUAL_SONIC_PEAK_SYNC @" + visualPeak.toFixed(2) + "s"));
            outroComp.openInViewer();

            alert(
                "30_ 双窗片尾 + 45_ 声音标识预合成构建完成！\n" +
                "合成: " + compName + " (" + compDur.toFixed(2) + "s)\n" +
                "推荐槽位: " + slots.length + " 个 | 音画峰值对齐点: " + visualPeak.toFixed(2) + "s (音频起点 " + sonicStart.toFixed(2) + "s, 增益 " + sonicGain + " dB)。"
            );
        } catch (runErr) {
            alert("创建片尾预合成失败: " + runErr.toString());
        } finally {
            app.endUndoGroup();
        }
    }

    createSonicEndcardOutro();
})();

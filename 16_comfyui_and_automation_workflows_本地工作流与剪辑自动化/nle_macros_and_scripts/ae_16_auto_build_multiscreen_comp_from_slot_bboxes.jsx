/*
 * ae_16_auto_build_multiscreen_comp_from_slot_bboxes.jsx
 * Parses a 29_multiscreen_and_pip_rigs *.meta.json sidecar (measured_tech.slot_bboxes_px),
 * constructs the exact pixel-accurate master composition, creates per-slot PreComps positioned
 * at [x + w/2, y + h/2], auto-fills selected project footage into slots with aspect-fill (cover)
 * scaling, and places the companion 29_ frame rig on top with exact SCREEN or NORMAL alpha mode.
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
            throw new Error("无法打开侧车文件: " + fileObj.fsName);
        }
        var txt = fileObj.read();
        fileObj.close();
        return txt;
    }

    function fitLayerCover(layer, compW, compH) {
        if (!layer.width || !layer.height) {
            return;
        }
        var sx = (compW / layer.width) * 100.0;
        var sy = (compH / layer.height) * 100.0;
        var scaleVal = Math.max(sx, sy);
        layer.property("ADBE Transform Group").property("ADBE Scale").setValue([scaleVal, scaleVal]);
        layer.property("ADBE Transform Group").property("ADBE Position").setValue([compW * 0.5, compH * 0.5]);
    }

    function buildMultiScreenFromMeta() {
        var metaFile = File.openDialog("选择 29_ 多屏分镜模板的 .meta.json 侧车文件", "*.json");
        if (!metaFile) {
            return;
        }

        var meta;
        try {
            meta = parseJsonSafe(readTextFile(metaFile));
        } catch (err) {
            alert("侧车 JSON 解析失败: " + err.toString());
            return;
        }

        var mt = meta.measured_tech || {};
        var slots = mt.slot_bboxes_px || [];
        if (!slots || slots.length === 0) {
            alert("该 .meta.json 中未包含 measured_tech.slot_bboxes_px 槽位坐标定义。");
            return;
        }

        var compW = mt.width || 1080;
        var compH = mt.height || 1920;
        var fps = mt.fps || 30;
        var dur = mt.duration_sec || 6.0;
        var rigMode = (meta.compositing && meta.compositing.mode) ? meta.compositing.mode : "screen_blend";

        var selectedFootage = [];
        var i;
        if (app.project && app.project.selection) {
            for (i = 0; i < app.project.selection.length; i++) {
                var sel = app.project.selection[i];
                if (sel instanceof FootageItem || sel instanceof CompItem) {
                    selectedFootage.push(sel);
                }
            }
        }

        app.beginUndoGroup("Build 29_ MultiScreen Comp from slot_bboxes_px");
        try {
            var baseName = (meta.file_name || "Rig29").replace(/\.(mp4|webm)$/i, "");
            var binFolder = app.project.items.addFolder("_29_Rig_" + baseName.substring(0, 24));

            var masterComp = app.project.items.addComp(
                "MS_" + baseName.substring(0, 28),
                compW,
                compH,
                1.0,
                dur,
                fps
            );
            masterComp.parentFolder = binFolder;

            var bgSolid = masterComp.layers.addSolid([0.02, 0.02, 0.03], "_Canvas_BG", compW, compH, 1.0, dur);
            bgSolid.locked = true;

            for (i = 0; i < slots.length; i++) {
                var s = slots[i];
                var slotNum = s.slot || (i + 1);
                var sw = Math.max(16, Math.round(s.w));
                var sh = Math.max(16, Math.round(s.h));
                var slotComp = app.project.items.addComp("Slot_0" + slotNum + "_" + sw + "x" + sh, sw, sh, 1.0, dur, fps);
                slotComp.parentFolder = binFolder;

                if (i < selectedFootage.length) {
                    var placed = slotComp.layers.add(selectedFootage[i], dur);
                    fitLayerCover(placed, sw, sh);
                } else {
                    slotComp.layers.addSolid([0.12 + (i * 0.06), 0.16, 0.24], "Drop_Footage_Slot_" + slotNum, sw, sh, 1.0, dur);
                }

                var slotLayer = masterComp.layers.add(slotComp, dur);
                slotLayer.name = "Slot_0" + slotNum + "_Container";
                slotLayer.property("ADBE Transform Group").property("ADBE Position").setValue([
                    s.x + (sw * 0.5),
                    s.y + (sh * 0.5)
                ]);
                slotLayer.label = (i % 12) + 1;
            }

            var assetPath = metaFile.fsName.replace(/\.meta\.json$/i, "");
            var rigFile = new File(assetPath);
            var rigImported = false;
            if (rigFile.exists) {
                var rigItem = app.project.importFile(new ImportOptions(rigFile));
                rigItem.parentFolder = binFolder;
                var rigLayer = masterComp.layers.add(rigItem, dur);
                rigLayer.name = "_29_Rig_Overlay_Frame";
                rigLayer.blendingMode = (rigMode === "alpha_over") ? BlendingMode.NORMAL : BlendingMode.SCREEN;
                rigLayer.moveToBeginning();
                rigImported = true;
            }

            masterComp.openInViewer();
            alert(
                "已按 29_ slot_bboxes_px 自动搭建多屏合成！\n" +
                "画幅: " + compW + "x" + compH + " @ " + fps + "fps (" + dur + "s)\n" +
                "精确槽位 PreComp: " + slots.length + " 个 | 已填充选中素材: " + Math.min(slots.length, selectedFootage.length) + "\n" +
                "顶层分屏框挂载: " + (rigImported ? (rigMode + " 已自动导入") : "未检测到同目录媒体文件")
            );
        } catch (runErr) {
            alert("自动创建多屏合成失败: " + runErr.toString());
        } finally {
            app.endUndoGroup();
        }
    }

    buildMultiScreenFromMeta();
})();

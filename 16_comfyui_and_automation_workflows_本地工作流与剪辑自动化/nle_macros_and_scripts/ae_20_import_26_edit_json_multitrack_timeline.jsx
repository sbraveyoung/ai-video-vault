/*
 * ae_20_import_26_edit_json_multitrack_timeline.jsx
 * Imports a declarative 26_ai_auto_edit_engine .edit.json recipe directly into an editable
 * multi-track Adobe After Effects Composition: resolves relative asset paths from the library root,
 * places shots with Ken Burns zoom keyframes, aligns screen/luma transitions via sidecar visual_cut_peak_sec,
 * mounts overlays & 4-track audio (with BGM duck_windows volume keyframes), and generates timed subtitle layers.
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
        var txt = fileObj.read();
        fileObj.close();
        return txt;
    }

    function inferLibraryRoot(editFile) {
        var cur = editFile.parent;
        var depth = 0;
        while (cur && depth < 6) {
            var probe = new File(cur.fsName + "/ai_catalog_index.jsonl");
            if (probe.exists) {
                return cur;
            }
            cur = cur.parent;
            depth++;
        }
        return Folder.selectDialog("请选择素材库根目录 (/Users/.../AI/video)");
    }

    function importMediaCached(rootFolder, relPath, binFolder, cache) {
        if (!relPath) {
            return null;
        }
        if (cache[relPath]) {
            return cache[relPath];
        }
        var f = new File(rootFolder.fsName + "/" + relPath);
        if (!f.exists) {
            return null;
        }
        var item = app.project.importFile(new ImportOptions(f));
        item.parentFolder = binFolder;
        cache[relPath] = item;
        return item;
    }

    function readSidecarPeak(rootFolder, relPath, fallbackSec) {
        var mf = new File(rootFolder.fsName + "/" + relPath + ".meta.json");
        if (!mf.exists) {
            return fallbackSec;
        }
        try {
            var m = parseJsonSafe(readTextFile(mf));
            var mt = m.measured_tech || {};
            if (typeof mt.visual_cut_peak_sec === "number") {
                return mt.visual_cut_peak_sec;
            }
            if (typeof mt.sync_peak_sec === "number") {
                return mt.sync_peak_sec;
            }
        } catch (e) {}
        return fallbackSec;
    }

    function fitCover(layer, compW, compH) {
        if (!layer.width || !layer.height) {
            return 100.0;
        }
        var s = Math.max((compW / layer.width) * 100.0, (compH / layer.height) * 100.0);
        layer.property("ADBE Transform Group").property("ADBE Scale").setValue([s, s]);
        layer.property("ADBE Transform Group").property("ADBE Position").setValue([compW * 0.5, compH * 0.5]);
        return s;
    }

    function importEditRecipe() {
        var editFile = File.openDialog("选择 26_ AI 自动剪辑配方 (.edit.json)", "*.json");
        if (!editFile) {
            return;
        }

        var recipe;
        try {
            recipe = parseJsonSafe(readTextFile(editFile));
        } catch (err) {
            alert(".edit.json 解析失败: " + err.toString());
            return;
        }

        var rootFolder = inferLibraryRoot(editFile);
        if (!rootFolder) {
            return;
        }

        var canvas = recipe.canvas || {};
        var compW = canvas.width || 1080;
        var compH = canvas.height || 1920;
        var fps = canvas.fps || 30;
        var shots = recipe.shots || [];
        if (shots.length === 0) {
            alert("配方未包含任何 shots 镜头轨。");
            return;
        }

        var totalDur = 0;
        var i;
        for (i = 0; i < shots.length; i++) {
            totalDur += (shots[i].duration || 4.0);
        }

        app.beginUndoGroup("Import 26_ .edit.json Timeline");
        try {
            var recipeName = recipe.recipe_id || editFile.displayName.replace(/\.edit\.json$/i, "");
            var bin = app.project.items.addFolder("_26_Import_" + recipeName);
            var comp = app.project.items.addComp(recipeName, compW, compH, 1.0, totalDur, fps);
            comp.parentFolder = bin;

            var cache = {};
            var cutTimes = [0.0];
            var cursor = 0.0;

            for (i = 0; i < shots.length; i++) {
                var sh = shots[i];
                var sDur = sh.duration || 4.0;
                var item = importMediaCached(rootFolder, sh.path, bin, cache);
                if (item) {
                    var lyr = comp.layers.add(item, sDur);
                    lyr.name = "Shot_" + (sh.id || (i + 1));
                    lyr.startTime = cursor;
                    lyr.inPoint = cursor;
                    lyr.outPoint = cursor + sDur;
                    var baseScale = fitCover(lyr, compW, compH);

                    if (sh.ken_burns) {
                        var amt = sh.zoom_amount || 0.10;
                        var endScale = (sh.ken_burns === "zoom_out") ? baseScale : (baseScale * (1.0 + amt));
                        var startScale = (sh.ken_burns === "zoom_out") ? (baseScale * (1.0 + amt)) : baseScale;
                        lyr.property("ADBE Transform Group").property("ADBE Scale").setValuesAtTimes(
                            [cursor, cursor + sDur],
                            [[startScale, startScale], [endScale, endScale]]
                        );
                    }
                }

                cursor += sDur;
                cutTimes.push(cursor);

                if (sh.transition_out && sh.transition_out.path) {
                    var tItem = importMediaCached(rootFolder, sh.transition_out.path, bin, cache);
                    if (tItem) {
                        var peak = readSidecarPeak(rootFolder, sh.transition_out.path, tItem.duration * 0.5);
                        var tLyr = comp.layers.add(tItem, tItem.duration);
                        tLyr.name = "Trans_Out_" + (i + 1);
                        tLyr.startTime = Math.max(0, cursor - peak);
                        tLyr.blendingMode = (sh.transition_out.type === "alpha_over") ? BlendingMode.NORMAL : BlendingMode.SCREEN;
                        fitCover(tLyr, compW, compH);
                        tLyr.moveToBeginning();
                    }
                }
            }

            var overlays = recipe.overlays || [];
            for (i = 0; i < overlays.length; i++) {
                var ov = overlays[i];
                var oItem = importMediaCached(rootFolder, ov.path, bin, cache);
                if (oItem) {
                    var oStart = ov.start || 0;
                    var oEnd = ov.end || totalDur;
                    if (ov.loop && oItem.duration > 0) {
                        oItem.mainSource.loop = Math.max(1, Math.ceil((oEnd - oStart) / oItem.duration));
                    }
                    var oLyr = comp.layers.add(oItem, oEnd - oStart);
                    oLyr.name = "Overlay_" + (i + 1);
                    oLyr.startTime = oStart;
                    oLyr.inPoint = oStart;
                    oLyr.outPoint = oEnd;
                    fitCover(oLyr, compW, compH);
                    if (ov.mode === "screen_blend") {
                        oLyr.blendingMode = BlendingMode.SCREEN;
                    } else if (ov.mode === "overlay_blend") {
                        oLyr.blendingMode = BlendingMode.OVERLAY;
                    }
                    if (typeof ov.opacity === "number") {
                        oLyr.property("ADBE Transform Group").property("ADBE Opacity").setValue(ov.opacity * 100.0);
                    }
                    oLyr.moveToBeginning();
                }
            }

            var audio = recipe.audio || {};
            if (audio.bgm && audio.bgm.path) {
                var bgmItem = importMediaCached(rootFolder, audio.bgm.path, bin, cache);
                if (bgmItem) {
                    var bgmLyr = comp.layers.add(bgmItem, totalDur);
                    bgmLyr.name = "Audio_BGM";
                    var trimS = audio.bgm.trim_start || 0;
                    bgmLyr.startTime = -trimS;
                    bgmLyr.inPoint = 0;
                    bgmLyr.outPoint = totalDur;
                    var baseDb = (typeof audio.bgm.gain_db === "number") ? audio.bgm.gain_db : -16.0;
                    var lvlProp = bgmLyr.property("ADBE Audio Group").property("ADBE Audio Levels");
                    lvlProp.setValue([baseDb, baseDb]);

                    var ducks = audio.bgm.duck_windows || [];
                    for (i = 0; i < ducks.length; i++) {
                        var dw = ducks[i];
                        var duckedDb = baseDb + (dw.duck_db || -6.0);
                        lvlProp.setValueAtTime(Math.max(0, dw.start - 0.25), [baseDb, baseDb]);
                        lvlProp.setValueAtTime(dw.start, [duckedDb, duckedDb]);
                        lvlProp.setValueAtTime(dw.end, [duckedDb, duckedDb]);
                        lvlProp.setValueAtTime(Math.min(totalDur, dw.end + 0.3), [baseDb, baseDb]);
                    }
                }
            }

            if (audio.ambience && audio.ambience.path) {
                var ambItem = importMediaCached(rootFolder, audio.ambience.path, bin, cache);
                if (ambItem) {
                    if (audio.ambience.loop && ambItem.duration > 0) {
                        ambItem.mainSource.loop = Math.max(1, Math.ceil(totalDur / ambItem.duration));
                    }
                    var ambLyr = comp.layers.add(ambItem, totalDur);
                    ambLyr.name = "Audio_Ambience";
                    var ambDb = (typeof audio.ambience.gain_db === "number") ? audio.ambience.gain_db : -26.0;
                    ambLyr.property("ADBE Audio Group").property("ADBE Audio Levels").setValue([ambDb, ambDb]);
                }
            }

            var sfxList = audio.sfx || [];
            for (i = 0; i < sfxList.length; i++) {
                var sx = sfxList[i];
                var sxItem = importMediaCached(rootFolder, sx.path, bin, cache);
                if (sxItem) {
                    var atTime = 0;
                    if (typeof sx.at === "string" && sx.at.indexOf("cut:") === 0) {
                        var cIdx = parseInt(sx.at.substring(4), 10);
                        atTime = (cIdx >= 0 && cIdx < cutTimes.length) ? cutTimes[cIdx] : 0;
                    } else if (typeof sx.at === "number") {
                        atTime = sx.at;
                    }
                    var sPeak = sx.align_peak ? readSidecarPeak(rootFolder, sx.path, 0.0) : 0.0;
                    var sxLyr = comp.layers.add(sxItem, sxItem.duration);
                    sxLyr.name = "Audio_SFX_" + (i + 1);
                    sxLyr.startTime = Math.max(0, atTime - sPeak);
                    var sxDb = (typeof sx.gain_db === "number") ? sx.gain_db : -10.0;
                    sxLyr.property("ADBE Audio Group").property("ADBE Audio Levels").setValue([sxDb, sxDb]);
                }
            }

            var subs = (recipe.subtitles && recipe.subtitles.lines) ? recipe.subtitles.lines : [];
            for (i = 0; i < subs.length; i++) {
                var ln = subs[i];
                var txtLyr = comp.layers.addText(ln.text || "");
                txtLyr.name = "Sub_" + (i + 1);
                txtLyr.inPoint = ln.start || 0;
                txtLyr.outPoint = ln.end || totalDur;
                var doc = txtLyr.property("ADBE Text Properties").property("ADBE Text Document").value;
                doc.fontSize = (compH > compW) ? 54 : 44;
                doc.fillColor = [1.0, 0.96, 0.72];
                doc.justification = ParagraphJustification.CENTER_JUSTIFY;
                txtLyr.property("ADBE Text Properties").property("ADBE Text Document").setValue(doc);
                txtLyr.property("ADBE Transform Group").property("ADBE Position").setValue([compW * 0.5, compH * 0.78]);
                txtLyr.moveToBeginning();
            }

            comp.openInViewer();
            alert(
                "已将 26_ 配方 [" + recipeName + "] 完整重建为多轨 AE 合成！\n" +
                "画幅: " + compW + "x" + compH + " @ " + fps + "fps (" + totalDur.toFixed(1) + "s)\n" +
                "镜头: " + shots.length + " | 叠层: " + overlays.length + " | SFX: " + sfxList.length + " | 字幕: " + subs.length
            );
        } catch (runErr) {
            alert("导入 .edit.json 失败: " + runErr.toString());
        } finally {
            app.endUndoGroup();
        }
    }

    importEditRecipe();
})();

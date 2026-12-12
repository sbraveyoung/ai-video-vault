/*
 * ae_25_export_active_comp_cutlist_to_26_edit_json.jsx
 * Inspects the active Adobe After Effects composition and exports a declarative
 * 26_ai_auto_edit_engine .edit.json (Schema v1.0) cut-list containing canvas specs,
 * ordered shots with relative library paths & Ken Burns zoom detection, screen/alpha
 * overlays, BGM/SFX audio tracks, and timed subtitle lines. Includes ES3 JSON serializer.
 * Strict ES3/ES5 ExtendScript.
 */
(function () {
    function escapeJsonString(str) {
        return "\"" + String(str)
            .replace(/\\/g, "\\\\")
            .replace(/"/g, "\\\"")
            .replace(/\r/g, "\\r")
            .replace(/\n/g, "\\n")
            .replace(/\t/g, "\\t") + "\"";
    }

    function stringifyEs3(val, indent, depth) {
        var step = indent || "  ";
        var level = depth || 0;
        var pad = "";
        var nextPad = "";
        var i;
        for (i = 0; i < level; i++) {
            pad += step;
        }
        nextPad = pad + step;

        if (val === null || typeof val === "undefined") {
            return "null";
        }
        var t = typeof val;
        if (t === "number") {
            return isFinite(val) ? String(Math.round(val * 10000) / 10000) : "0";
        }
        if (t === "boolean") {
            return val ? "true" : "false";
        }
        if (t === "string") {
            return escapeJsonString(val);
        }
        if (val instanceof Array) {
            if (val.length === 0) {
                return "[]";
            }
            var arrParts = [];
            for (i = 0; i < val.length; i++) {
                arrParts.push(nextPad + stringifyEs3(val[i], step, level + 1));
            }
            return "[\n" + arrParts.join(",\n") + "\n" + pad + "]";
        }
        var objParts = [];
        var k;
        for (k in val) {
            if (val.hasOwnProperty(k) && typeof val[k] !== "undefined" && typeof val[k] !== "function") {
                objParts.push(nextPad + escapeJsonString(k) + ": " + stringifyEs3(val[k], step, level + 1));
            }
        }
        if (objParts.length === 0) {
            return "{}";
        }
        return "{\n" + objParts.join(",\n") + "\n" + pad + "}";
    }

    function normalizePath(p) {
        return String(p || "").replace(/\\/g, "/");
    }

    function makeRelativePath(fileObj, rootPrefix) {
        var full = normalizePath(fileObj.fsName);
        var root = normalizePath(rootPrefix);
        if (root.charAt(root.length - 1) !== "/") {
            root += "/";
        }
        if (full.indexOf(root) === 0) {
            return full.substring(root.length);
        }
        return full;
    }

    function detectKenBurns(layer) {
        try {
            var sc = layer.property("ADBE Transform Group").property("ADBE Scale");
            if (sc && sc.numKeys >= 2) {
                var s0 = sc.keyValue(1)[0];
                var s1 = sc.keyValue(sc.numKeys)[0];
                if (s1 > s0 * 1.01) {
                    return { mode: "zoom_in", amt: (s1 - s0) / Math.max(1.0, s0) };
                }
                if (s0 > s1 * 1.01) {
                    return { mode: "zoom_out", amt: (s0 - s1) / Math.max(1.0, s1) };
                }
            }
        } catch (err) {}
        return null;
    }

    function sanitizeSlug(name) {
        var clean = String(name || "ae_export").replace(/[^a-zA-Z0-9_-]+/g, "_");
        if (!clean) {
            clean = "ae_export_recipe";
        }
        return clean;
    }

    function exportCompToEditJson() {
        var comp = app.project ? app.project.activeItem : null;
        if (!comp || !(comp instanceof CompItem)) {
            alert("请先激活需要导出的合成 (Composition)。");
            return;
        }

        var rootFolder = Folder.selectDialog("选择素材库根目录（用于生成相对路径，如 .../AI/video）");
        if (!rootFolder) {
            return;
        }
        var outFile = File.saveDialog("保存为 26_ .edit.json 剪辑配方", "*.json");
        if (!outFile) {
            return;
        }

        var shots = [];
        var overlays = [];
        var sfxList = [];
        var subtitleLines = [];
        var bgmObj = null;
        var ambObj = null;

        var videoLayers = [];
        var i;
        for (i = 1; i <= comp.numLayers; i++) {
            var lyr = comp.layer(i);
            if (!lyr.enabled) {
                continue;
            }
            if (lyr instanceof TextLayer) {
                var doc = lyr.property("ADBE Text Properties").property("ADBE Text Document").value;
                if (doc && doc.text) {
                    subtitleLines.push({
                        start: lyr.inPoint,
                        end: lyr.outPoint,
                        text: String(doc.text)
                    });
                }
                continue;
            }

            if (!(lyr instanceof AVLayer) || !lyr.source || !(lyr.source instanceof FootageItem) || !lyr.source.file) {
                continue;
            }

            var relPath = makeRelativePath(lyr.source.file, rootFolder.fsName);
            var lowName = lyr.name.toLowerCase();

            if (!lyr.hasVideo && lyr.hasAudio) {
                var gainDb = -12.0;
                try {
                    var lv = lyr.property("ADBE Audio Group").property("ADBE Audio Levels").value;
                    gainDb = lv[0];
                } catch (aErr) {}

                var durA = lyr.outPoint - lyr.inPoint;
                if (lowName.indexOf("bgm") !== -1 || lowName.indexOf("mix_") !== -1 || (!bgmObj && durA >= comp.duration * 0.5)) {
                    bgmObj = {
                        path: relPath,
                        trim_start: Math.max(0, lyr.inPoint - lyr.startTime),
                        gain_db: gainDb
                    };
                } else if (lowName.indexOf("amb") !== -1 || lowName.indexOf("scape_") !== -1) {
                    ambObj = {
                        path: relPath,
                        loop: true,
                        gain_db: gainDb
                    };
                } else {
                    sfxList.push({
                        path: relPath,
                        at: lyr.inPoint,
                        align_peak: false,
                        gain_db: gainDb
                    });
                }
                continue;
            }

            if (lyr.hasVideo) {
                var isOverlay = (lyr.blendingMode === BlendingMode.SCREEN ||
                    lyr.blendingMode === BlendingMode.OVERLAY ||
                    lyr.blendingMode === BlendingMode.ADD ||
                    lowName.indexOf("overlay") !== -1 ||
                    lowName.indexOf("hud") !== -1 ||
                    lowName.indexOf("box") !== -1 ||
                    lowName.indexOf("l3rd") !== -1);

                if (isOverlay) {
                    var opVal = 1.0;
                    try {
                        opVal = lyr.property("ADBE Transform Group").property("ADBE Opacity").value / 100.0;
                    } catch (oErr) {}
                    overlays.push({
                        path: relPath,
                        start: lyr.inPoint,
                        end: lyr.outPoint,
                        mode: (lyr.blendingMode === BlendingMode.SCREEN) ? "screen_blend" :
                              ((lyr.blendingMode === BlendingMode.OVERLAY) ? "overlay_blend" : "alpha_over"),
                        opacity: opVal
                    });
                } else {
                    videoLayers.push({ layer: lyr, relPath: relPath });
                }
            }
        }

        videoLayers.sort(function (a, b) {
            return a.layer.inPoint - b.layer.inPoint;
        });

        for (i = 0; i < videoLayers.length; i++) {
            var item = videoLayers[i];
            var vLyr = item.layer;
            var sh = {
                id: "shot_" + (i + 1),
                path: item.relPath,
                duration: Math.max(0.1, vLyr.outPoint - vLyr.inPoint),
                trim_start: Math.max(0, vLyr.inPoint - vLyr.startTime)
            };
            var kb = detectKenBurns(vLyr);
            if (kb) {
                sh.ken_burns = kb.mode;
                sh.zoom_amount = Math.min(0.35, Math.max(0.03, kb.amt));
            }
            shots.push(sh);
        }

        subtitleLines.sort(function (a, b) {
            return a.start - b.start;
        });

        var recipe = {
            schema_version: "1.0",
            recipe_id: sanitizeSlug(comp.name),
            title_zh: comp.name + " (AE 导出剪辑配方)",
            title_en: comp.name + " (Exported from After Effects)",
            genre: (comp.height > comp.width) ? "short_drama_9x16" : "explainer_16x9",
            canvas: {
                width: comp.width,
                height: comp.height,
                fps: Math.round(comp.frameRate * 100) / 100
            },
            shots: shots,
            overlays: overlays,
            audio: {
                bgm: bgmObj,
                ambience: ambObj,
                sfx: sfxList
            },
            subtitles: {
                lines: subtitleLines
            }
        };

        outFile.encoding = "UTF-8";
        if (!outFile.open("w")) {
            alert("无法写入文件: " + outFile.fsName);
            return;
        }
        outFile.write(stringifyEs3(recipe, "  ", 0) + "\n");
        outFile.close();

        alert(
            "已将当前合成导出为 26_ .edit.json Schema v1.0！\n" +
            "输出路径: " + outFile.fsName + "\n" +
            "主镜头: " + shots.length + " | 叠层: " + overlays.length + " | SFX: " + sfxList.length + " | 字幕: " + subtitleLines.length
        );
    }

    exportCompToEditJson();
})();

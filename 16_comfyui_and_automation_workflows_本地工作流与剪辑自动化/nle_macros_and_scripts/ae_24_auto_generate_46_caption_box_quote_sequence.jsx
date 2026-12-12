/*
 * ae_24_auto_generate_46_caption_box_quote_sequence.jsx
 * Generates timed unbranded chat-bubble and editorial quote callout layers from a JSON script,
 * pairing category 46_ RGBA PNG caption boxes with auto-fitted AE paragraph text boxes derived
 * strictly from each container's .meta.json measured_tech.text_safe_bbox_px, with smooth pop-in
 * scale/opacity animation and zero avatars or logos.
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
            return null;
        }
        var txt = fileObj.read();
        fileObj.close();
        return txt;
    }

    function readSafeBbox(pngFile, compW, compH) {
        var metaFile = new File(pngFile.fsName + ".meta.json");
        var fallback = [Math.round(compW * 0.14), Math.round(compH * 0.38), Math.round(compW * 0.72), Math.round(compH * 0.22)];
        if (!metaFile.exists) {
            return fallback;
        }
        try {
            var raw = readTextFile(metaFile);
            if (!raw) {
                return fallback;
            }
            var data = parseJsonSafe(raw);
            var mt = data.measured_tech || {};
            if (mt.text_safe_bbox_px && mt.text_safe_bbox_px.length === 4) {
                return mt.text_safe_bbox_px;
            }
        } catch (err) {}
        return fallback;
    }

    function addPopInFadeOut(layer, tIn, tOut) {
        var tr = layer.property("ADBE Transform Group");
        var op = tr.property("ADBE Opacity");
        var sc = tr.property("ADBE Scale");
        var curScale = sc.value;
        var fadeIn = Math.min(0.28, (tOut - tIn) * 0.25);
        var fadeOut = Math.min(0.25, (tOut - tIn) * 0.25);

        op.setValueAtTime(tIn, 0);
        op.setValueAtTime(tIn + fadeIn, 100);
        op.setValueAtTime(Math.max(tIn + fadeIn, tOut - fadeOut), 100);
        op.setValueAtTime(tOut, 0);

        sc.setValueAtTime(tIn, [curScale[0] * 0.92, curScale[1] * 0.92]);
        sc.setValueAtTime(tIn + fadeIn, [curScale[0], curScale[1]]);
    }

    function buildCaptionSequence() {
        var comp = app.project ? app.project.activeItem : null;
        if (!comp || !(comp instanceof CompItem)) {
            alert("请先激活目标合成 (Composition)。");
            return;
        }

        var boxFolder = Folder.selectDialog("选择 46_ 非人物信息气泡与图文信息框目录 (46_ai_caption_boxes_*)");
        if (!boxFolder) {
            return;
        }

        var scriptFile = File.openDialog("选择金句/对话气泡 JSON 清单（取消则使用内置 3 段演示序列）", "*.json");
        var entries = [
            { start: 1.0, duration: 4.5, style: "box_01", text: "核心观点一：先验证结构边界，再放大叙事张力。" },
            { start: 6.0, duration: 4.5, style: "box_09", text: "无头像极简气泡：严格对齐 text_safe_bbox_px 安全区。" },
            { start: 11.0, duration: 4.5, style: "box_11", text: "强调结论：所有容器均零人物、零品牌标志、透明直叠。" }
        ];

        if (scriptFile) {
            try {
                var parsed = parseJsonSafe(readTextFile(scriptFile));
                if (parsed && parsed.items && parsed.items.length > 0) {
                    entries = parsed.items;
                } else if (parsed && parsed.length > 0) {
                    entries = parsed;
                }
            } catch (parseErr) {
                alert("JSON 解析失败，将中止: " + parseErr.toString());
                return;
            }
        }

        var aspectTag = (comp.height > comp.width) ? "9x16" : "16x9";
        var pngFiles = boxFolder.getFiles(function (f) {
            if (!(f instanceof File)) {
                return false;
            }
            var n = f.displayName.toLowerCase();
            return n.indexOf(".png") !== -1 && n.indexOf(aspectTag) !== -1;
        });

        if (!pngFiles || pngFiles.length === 0) {
            alert("未在 46_ 目录找到匹配 " + aspectTag + " 的 PNG 信息框。");
            return;
        }

        app.beginUndoGroup("Auto-Generate 46_ Caption Box Sequence");
        try {
            var bin = app.project.items.addFolder("_46_CaptionBoxes_" + aspectTag);
            var cache = {};
            var created = 0;
            var i, j;

            for (i = 0; i < entries.length; i++) {
                var row = entries[i];
                var tIn = (typeof row.start === "number") ? row.start : (i * 4.5);
                var dur = (typeof row.duration === "number") ? row.duration : 4.0;
                var tOut = Math.min(comp.duration, tIn + dur);
                if (tOut <= tIn + 0.2) {
                    continue;
                }

                var chosenPng = pngFiles[i % pngFiles.length];
                if (row.style) {
                    var keyLow = String(row.style).toLowerCase();
                    for (j = 0; j < pngFiles.length; j++) {
                        if (pngFiles[j].displayName.toLowerCase().indexOf(keyLow) !== -1) {
                            chosenPng = pngFiles[j];
                            break;
                        }
                    }
                }

                var item = cache[chosenPng.fsName];
                if (!item) {
                    item = app.project.importFile(new ImportOptions(chosenPng));
                    item.parentFolder = bin;
                    cache[chosenPng.fsName] = item;
                }

                var bbox = readSafeBbox(chosenPng, comp.width, comp.height);
                var boxLyr = comp.layers.add(item, tOut - tIn);
                boxLyr.name = "Box46_" + (i + 1) + "_" + chosenPng.displayName.replace(/\.png$/i, "");
                boxLyr.startTime = tIn;
                boxLyr.inPoint = tIn;
                boxLyr.outPoint = tOut;
                boxLyr.blendingMode = BlendingMode.NORMAL;
                boxLyr.label = 14;
                if (boxLyr.width > 0 && boxLyr.height > 0) {
                    var sx = (comp.width / boxLyr.width) * 100.0;
                    var sy = (comp.height / boxLyr.height) * 100.0;
                    boxLyr.property("ADBE Transform Group").property("ADBE Scale").setValue([sx, sy]);
                    boxLyr.property("ADBE Transform Group").property("ADBE Position").setValue([comp.width * 0.5, comp.height * 0.5]);
                }
                addPopInFadeOut(boxLyr, tIn, tOut);

                var safeW = Math.max(120, bbox[2] - 32);
                var safeH = Math.max(60, bbox[3] - 24);
                var txtLyr = comp.layers.addBoxText([safeW, safeH]);
                txtLyr.name = "QuoteText_" + (i + 1);
                txtLyr.inPoint = tIn;
                txtLyr.outPoint = tOut;
                txtLyr.parent = boxLyr;

                var txtProp = txtLyr.property("ADBE Text Properties").property("ADBE Text Document");
                var doc = txtProp.value;
                doc.text = row.text || "";
                doc.fontSize = (comp.height > comp.width) ? 40 : 34;
                doc.fillColor = [0.97, 0.98, 1.0];
                doc.justification = ParagraphJustification.LEFT_JUSTIFY;
                txtProp.setValue(doc);

                var cx = bbox[0] + bbox[2] * 0.5;
                var cy = bbox[1] + bbox[3] * 0.5;
                txtLyr.property("ADBE Transform Group").property("ADBE Position").setValue([cx, cy]);
                created += 1;
            }

            alert(
                "46_ 无品牌金句/气泡信息框序列生成完成！\n" +
                "匹配画幅: " + aspectTag + " | 已生成卡片+安全区段落文字对: " + created + " 组。"
            );
        } catch (runErr) {
            alert("生成 46_ 信息框序列失败: " + runErr.toString());
        } finally {
            app.endUndoGroup();
        }
    }

    buildCaptionSequence();
})();

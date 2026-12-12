/*
 * ae_26_auto_apply_39_animated_luma_split_mattes.jsx
 * Automatically imports category 39_ animated grayscale split-mattes (matte_*.mp4) or feathered
 * depth mattes (depthmatte_*.png), places a matching-aspect matte layer directly above each
 * selected target footage layer, scales it to cover the comp canvas, and binds it as a Luma
 * Track Matte (supporting both AE 2023+ setTrackMatte API and legacy TrackMatteType.LUMA).
 * Strict ES3/ES5 ExtendScript.
 */
(function () {
    function scaleToCompCover(layer, compW, compH) {
        if (!layer.width || !layer.height) {
            return;
        }
        var s = Math.max((compW / layer.width) * 100.0, (compH / layer.height) * 100.0);
        layer.property("ADBE Transform Group").property("ADBE Scale").setValue([s, s]);
        layer.property("ADBE Transform Group").property("ADBE Position").setValue([compW * 0.5, compH * 0.5]);
    }

    function bindLumaTrackMatte(targetLayer, matteLayer, invertMatte) {
        var matteType = invertMatte ? TrackMatteType.LUMA_INVERTED : TrackMatteType.LUMA;
        if (typeof targetLayer.setTrackMatte === "function") {
            targetLayer.setTrackMatte(matteLayer, matteType);
            matteLayer.enabled = false;
        } else {
            matteLayer.moveBefore(targetLayer);
            matteLayer.enabled = false;
            targetLayer.trackMatteType = matteType;
        }
    }

    function applyAnimatedLumaMattes() {
        var comp = app.project ? app.project.activeItem : null;
        if (!comp || !(comp instanceof CompItem)) {
            alert("请先激活目标合成 (Composition)，并选中需要挂载 39_ 动态分屏遮罩的素材图层。");
            return;
        }

        var selected = [];
        var i;
        for (i = 0; i < comp.selectedLayers.length; i++) {
            if (comp.selectedLayers[i].hasVideo) {
                selected.push(comp.selectedLayers[i]);
            }
        }
        if (selected.length === 0) {
            alert("请至少选中 1 个视频或图片素材层作为被遮罩目标层。");
            return;
        }

        var matteFile = File.openDialog("选择 39_ 动态分屏遮罩或景深遮罩 (matte_*.mp4 / depthmatte_*.png)", "*.mp4;*.png;*.mov");
        if (!matteFile) {
            return;
        }

        var invertChoice = confirm("是否反相 Luma 遮罩（黑透白不透）？\n点击【确定】= 反相 (LUMA_INVERTED)，点击【取消】= 标准 (白显黑隐 LUMA)。");

        app.beginUndoGroup("Auto-Apply 39_ Animated Luma Split-Mattes");
        try {
            var bin = app.project.items.addFolder("_39_LumaMattes_" + comp.name);
            var footage = app.project.importFile(new ImportOptions(matteFile));
            footage.parentFolder = bin;

            var applied = 0;
            for (i = 0; i < selected.length; i++) {
                var tgt = selected[i];
                var span = Math.max(0.2, tgt.outPoint - tgt.inPoint);
                var matteLyr = comp.layers.add(footage, span);
                matteLyr.name = "LumaMatte39_" + tgt.name;
                matteLyr.startTime = tgt.inPoint;
                matteLyr.inPoint = tgt.inPoint;
                matteLyr.outPoint = tgt.outPoint;
                matteLyr.label = 12;

                scaleToCompCover(matteLyr, comp.width, comp.height);
                matteLyr.moveBefore(tgt);

                var invertForThis = (selected.length === 2 && i === 1) ? (!invertChoice) : invertChoice;
                bindLumaTrackMatte(tgt, matteLyr, invertForThis);
                applied += 1;
            }

            var splitHint = (selected.length === 2) ? "\n（检测到双图层分屏：第二层已自动互补反相，直接形成无接缝分屏！）" : "";
            alert(
                "39_ Luma 动态轨道遮罩绑定完成！\n" +
                "遮罩资产: " + matteFile.displayName + "\n" +
                "已绑定目标图层: " + applied + " 个。" + splitHint
            );
        } catch (runErr) {
            alert("绑定 39_ 动态分屏遮罩失败: " + runErr.toString());
        } finally {
            app.endUndoGroup();
        }
    }

    applyAnimatedLumaMattes();
})();

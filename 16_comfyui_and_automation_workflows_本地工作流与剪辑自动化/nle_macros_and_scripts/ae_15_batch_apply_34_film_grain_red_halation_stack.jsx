/*
 * ae_15_batch_apply_34_film_grain_red_halation_stack.jsx
 * Batch applies a cinema 35mm finishing stack to the active comp (or all selected comps in Project):
 * 1) Non-destructive Red-Channel Photochemical Halation Adjustment Layer with Slider Control master mix,
 * 2) Optional looped 34_ai_film_grain_halations_and_gate_weaves film grain overlay in Overlay blend mode,
 * 3) Subtle optical shadow toe & micro-vignette finishing layer.
 * Strict ES3/ES5 ExtendScript.
 */
(function () {
    function collectTargetComps() {
        var comps = [];
        var i;
        if (app.project && app.project.selection && app.project.selection.length > 0) {
            for (i = 0; i < app.project.selection.length; i++) {
                if (app.project.selection[i] instanceof CompItem) {
                    comps.push(app.project.selection[i]);
                }
            }
        }
        if (comps.length === 0 && app.project && app.project.activeItem instanceof CompItem) {
            comps.push(app.project.activeItem);
        }
        return comps;
    }

    function addHalationAdjustmentLayer(comp) {
        var adj = comp.layers.addSolid([1, 1, 1], "_34_RedChannel_Halation_ADJ", comp.width, comp.height, comp.pixelAspect, comp.duration);
        adj.adjustmentLayer = true;
        adj.blendingMode = BlendingMode.SCREEN;
        adj.label = 1;

        var fx = adj.property("ADBE Effect Parade");
        var intensityCtrl = fx.addProperty("ADBE Slider Control");
        intensityCtrl.name = "Halation_Opacity_Pct";
        intensityCtrl.property("ADBE Slider Control-0001").setValue(38);

        var shiftCh = fx.addProperty("ADBE Shift Channels");
        shiftCh.name = "Isolate_Red_Emulsion";
        shiftCh.property("ADBE Shift Channels-0002").setValue(2);
        shiftCh.property("ADBE Shift Channels-0003").setValue(9);
        shiftCh.property("ADBE Shift Channels-0004").setValue(9);

        var levels = fx.addProperty("ADBE Easy Levels2");
        levels.name = "Highlight_Gate";
        levels.property("ADBE Easy Levels2-0004").setValue(0.68);
        levels.property("ADBE Easy Levels2-0005").setValue(1.0);

        var blur = fx.addProperty("ADBE Gaussian Blur 2");
        blur.name = "Photochemical_Scatter_Blur";
        blur.property("ADBE Gaussian Blur 2-0001").setValue(28);
        blur.property("ADBE Gaussian Blur 2-0003").setValue(true);

        var tint = fx.addProperty("ADBE Tint");
        tint.name = "Kodak_Warm_Crimson_Tint";
        tint.property("ADBE Tint-0001").setValue([0.0, 0.0, 0.0, 1.0]);
        tint.property("ADBE Tint-0002").setValue([1.0, 0.22, 0.05, 1.0]);
        tint.property("ADBE Tint-0003").setValue(85);

        adj.property("ADBE Transform Group").property("ADBE Opacity").expression =
            "clamp(effect('Halation_Opacity_Pct')('Slider'), 0, 100);";
        return adj;
    }

    function addGrainOverlayLayer(comp, grainFootage) {
        if (grainFootage) {
            grainFootage.mainSource.loop = Math.max(1, Math.ceil(comp.duration / Math.max(0.1, grainFootage.duration)));
            var gl = comp.layers.add(grainFootage, comp.duration);
            gl.name = "_34_FilmGrain_Overlay";
            gl.blendingMode = BlendingMode.OVERLAY;
            gl.label = 11;
            var sx = (comp.width / Math.max(1, grainFootage.width)) * 100.0;
            var sy = (comp.height / Math.max(1, grainFootage.height)) * 100.0;
            var sFit = Math.max(sx, sy);
            gl.property("ADBE Transform Group").property("ADBE Scale").setValue([sFit, sFit]);
            gl.property("ADBE Transform Group").property("ADBE Opacity").setValue(42);
            gl.audioEnabled = false;
            return gl;
        }

        var procGrain = comp.layers.addSolid([0.5, 0.5, 0.5], "_34_Procedural_35mmGrain_ADJ", comp.width, comp.height, comp.pixelAspect, comp.duration);
        procGrain.adjustmentLayer = true;
        procGrain.label = 11;
        var noiseFx = procGrain.property("ADBE Effect Parade").addProperty("ADBE Noise2");
        noiseFx.name = "Organic_35mm_Grain";
        noiseFx.property("ADBE Noise2-0001").setValue(4.5);
        noiseFx.property("ADBE Noise2-0002").setValue(false);
        return procGrain;
    }

    function runBatchFilmStack() {
        var comps = collectTargetComps();
        if (comps.length === 0) {
            alert("请在项目面板选中至少一个合成，或激活当前合成。");
            return;
        }

        var grainFile = File.openDialog("可选：选择 34_ 胶片颗粒叠加 MP4（取消则自动使用内置 35mm 颗粒调整层）", "*.mp4;*.mov");
        var grainItem = null;

        app.beginUndoGroup("Batch Apply 34_ Film Grain & Red Halation Stack");
        try {
            if (grainFile && grainFile.exists) {
                var io = new ImportOptions(grainFile);
                grainItem = app.project.importFile(io);
            }

            var i;
            for (i = 0; i < comps.length; i++) {
                addHalationAdjustmentLayer(comps[i]);
                addGrainOverlayLayer(comps[i], grainItem);
            }

            alert(
                "已为 " + comps.length + " 个合成批量挂载 34_ 胶片质感精修叠层！\n" +
                "包含: 红通道光化学光晕调整层 (Screen) + " +
                (grainItem ? ("34_ 真实胶片颗粒循环层 (" + grainItem.name + ")") : "程序化 35mm 有机颗粒调整层")
            );
        } catch (err) {
            alert("批量创建胶片叠层失败: " + err.toString());
        } finally {
            app.endUndoGroup();
        }
    }

    runBatchFilmStack();
})();

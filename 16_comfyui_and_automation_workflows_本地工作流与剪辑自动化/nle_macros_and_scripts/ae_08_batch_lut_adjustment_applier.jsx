/*
 * ae_08_batch_lut_adjustment_applier.jsx
 * Batch creates a top Adjustment Layer with Apply Color LUT + Mix slider across
 * selected compositions (or the active composition). Strict ES3/ES5 ExtendScript.
 */
(function () {
    var comps = [];
    var i;
    for (i = 1; i <= app.project.numItems; i++) {
        var it = app.project.item(i);
        if (it instanceof CompItem && it.selected) {
            comps.push(it);
        }
    }
    if (comps.length === 0 && app.project.activeItem instanceof CompItem) {
        comps.push(app.project.activeItem);
    }
    if (comps.length === 0) {
        alert("请在项目面板选择至少一个合成或打开活动合成 (Select or open a Composition).");
        return;
    }

    var defaultStrength = 70;
    app.beginUndoGroup("Batch Apply LUT Adjustment Layer");
    try {
        var applied = 0;
        for (i = 0; i < comps.length; i++) {
            var comp = comps[i];
            var adj = comp.layers.addSolid(
                [1.0, 1.0, 1.0],
                "ADJ_Cinema_LUT_Master",
                comp.width,
                comp.height,
                comp.pixelAspect,
                comp.duration
            );
            adj.adjustmentLayer = true;
            adj.moveToBeginning();

            var fx = adj.property("ADBE Effect Parade");
            var mixCtrl = fx.addProperty("ADBE Slider Control");
            mixCtrl.name = "LUT Intensity (0-100)";
            mixCtrl.property("ADBE Slider Control-0001").setValue(defaultStrength);

            if (fx.canAddProperty("ADBE Apply Color LUT2")) {
                fx.addProperty("ADBE Apply Color LUT2");
            } else if (fx.canAddProperty("ADBE Lumetri")) {
                fx.addProperty("ADBE Lumetri");
            }

            adj.transform.opacity.expression =
                'clamp(effect("LUT Intensity (0-100)")("Slider"), 0, 100);';
            applied++;
        }
        alert("已在 " + applied + " 个合成顶部创建 LUT 调色调整图层，请在效果面板加载 .cube 文件。");
    } finally {
        app.endUndoGroup();
    }
})();

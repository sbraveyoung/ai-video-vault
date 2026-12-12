/*
 * ae_03_auto_9x16_16x9_reframe_blur.jsx
 * Duplicates the active composition into the opposite aspect ratio (16:9 <-> 9:16),
 * adding a Gaussian-blurred atmospheric background fill behind the centered master layer.
 */
(function () {
    var srcComp = app.project.activeItem;
    if (!(srcComp instanceof CompItem)) {
        alert("请先选中一个源合成 (Please select an active Composition).");
        return;
    }

    var isVertical = srcComp.height > srcComp.width;
    var dstW = isVertical ? 1920 : 1080;
    var dstH = isVertical ? 1080 : 1920;
    var tag = isVertical ? "_16x9_Reframe" : "_9x16_Reframe";

    app.beginUndoGroup("Auto 9:16 <-> 16:9 Reframe with Blurred Fill");
    try {
        var newComp = app.project.items.addComp(
            srcComp.name + tag,
            dstW,
            dstH,
            1.0,
            srcComp.duration,
            srcComp.frameRate
        );

        // 1. Background blurred fill layer
        var bgLayer = newComp.layers.add(srcComp);
        bgLayer.name = "Blurred_Frosted_Backdrop";
        var bgScale = Math.max((dstW / srcComp.width) * 100.0, (dstH / srcComp.height) * 100.0) * 1.05;
        bgLayer.transform.scale.setValue([bgScale, bgScale]);
        bgLayer.transform.position.setValue([dstW * 0.5, dstH * 0.5]);
        bgLayer.audioEnabled = false;

        var effects = bgLayer.property("ADBE Effect Parade");
        if (effects) {
            var blur = effects.addProperty("ADBE Gaussian Blur 2");
            if (blur) {
                blur.property("ADBE Gaussian Blur 2-0001").setValue(55.0);
                blur.property("ADBE Gaussian Blur 2-0003").setValue(true);
            }
            var bc = effects.addProperty("ADBE Brightness & Contrast 2");
            if (bc) {
                bc.property("ADBE Brightness & Contrast 2-0001").setValue(-22.0);
            }
        }

        // 2. Centered crisp master foreground layer
        var fgLayer = newComp.layers.add(srcComp);
        fgLayer.name = "Master_Foreground";
        var fgScale = Math.min((dstW / srcComp.width) * 100.0, (dstH / srcComp.height) * 100.0);
        fgLayer.transform.scale.setValue([fgScale, fgScale]);
        fgLayer.transform.position.setValue([dstW * 0.5, dstH * 0.5]);
        fgLayer.audioEnabled = true;

        var fgFx = fgLayer.property("ADBE Effect Parade");
        if (fgFx) {
            var shadow = fgFx.addProperty("ADBE Drop Shadow");
            if (shadow) {
                shadow.property("ADBE Drop Shadow-0002").setValue(180);
                shadow.property("ADBE Drop Shadow-0004").setValue(0);
                shadow.property("ADBE Drop Shadow-0005").setValue(48);
            }
        }

        newComp.openInViewer();
        alert("画幅转换完成: " + newComp.name + " (" + dstW + "x" + dstH + ")");
    } finally {
        app.endUndoGroup();
    }
})();

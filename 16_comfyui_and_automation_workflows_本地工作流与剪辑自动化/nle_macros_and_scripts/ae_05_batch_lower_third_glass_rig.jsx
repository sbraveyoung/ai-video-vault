/*
 * ae_05_batch_lower_third_glass_rig.jsx
 * Creates a reusable glassmorphic lower-third shape + placeholder title rig with
 * Slider & Color Expression Controls (zero fixed character names, ES3/ES5 ExtendScript).
 */
(function () {
    var comp = app.project.activeItem;
    if (!(comp instanceof CompItem)) {
        alert("请先打开一个合成 (Please open an active Composition first).");
        return;
    }

    var isVertical = comp.height > comp.width;
    var barW = isVertical ? 840 : 680;
    var barH = isVertical ? 148 : 118;
    var posX = isVertical ? comp.width * 0.5 : 440;
    var posY = isVertical ? comp.height * 0.78 : comp.height * 0.84;

    app.beginUndoGroup("Create Glassmorphic Lower-Third Rig");
    try {
        // 1. Master control Null with Expression Controls
        var ctrl = comp.layers.addNull();
        ctrl.name = "LowerThird_Glass_Controls";
        ctrl.transform.position.setValue([posX, posY]);
        var ctrlFx = ctrl.property("ADBE Effect Parade");

        var accentCtrl = ctrlFx.addProperty("ADBE Color Control");
        accentCtrl.name = "Accent Color";
        accentCtrl.property("ADBE Color Control-0001").setValue([0.88, 0.73, 0.42, 1.0]);

        var slideCtrl = ctrlFx.addProperty("ADBE Slider Control");
        slideCtrl.name = "Reveal Progress (0-100)";
        slideCtrl.property("ADBE Slider Control-0001").setValueAtTime(0.0, 0);
        slideCtrl.property("ADBE Slider Control-0001").setValueAtTime(0.6, 100);
        slideCtrl.property("ADBE Slider Control-0001").setValueAtTime(Math.max(1.2, comp.duration - 0.6), 100);
        slideCtrl.property("ADBE Slider Control-0001").setValueAtTime(comp.duration, 0);

        // 2. Frosted dark glass rounded backdrop card
        var card = comp.layers.addShape();
        card.name = "LowerThird_Glass_Card";
        card.parent = ctrl;
        card.transform.position.setValue([0, 0]);
        var grp = card.property("ADBE Root Vectors Group").addProperty("ADBE Vector Group");
        var rect = grp.property("ADBE Vectors Group").addProperty("ADBE Vector Shape - Rect");
        rect.property("ADBE Vector Rect Size").setValue([barW, barH]);
        rect.property("ADBE Vector Rect Roundness").setValue(22);

        var fill = grp.property("ADBE Vectors Group").addProperty("ADBE Vector Graphic - Fill");
        fill.property("ADBE Vector Fill Color").setValue([0.07, 0.09, 0.14, 1.0]);
        fill.property("ADBE Vector Fill Opacity").setValue(78);

        var stroke = grp.property("ADBE Vectors Group").addProperty("ADBE Vector Graphic - Stroke");
        stroke.property("ADBE Vector Stroke Width").setValue(2.5);
        stroke.property("ADBE Vector Stroke Color").expression =
            'thisComp.layer("LowerThird_Glass_Controls").effect("Accent Color")("Color")';

        card.transform.opacity.expression =
            'thisComp.layer("LowerThird_Glass_Controls").effect("Reveal Progress (0-100)")("Slider")';
        card.transform.position.expression =
            'var p = thisComp.layer("LowerThird_Glass_Controls").effect("Reveal Progress (0-100)")("Slider") / 100; [value[0] - (1 - p) * 60, value[1]];';

        // 3. Customizable generic placeholder title & subtitle text layers
        var titleLayer = comp.layers.addText("[主标题占位文本 / HEADLINE]");
        titleLayer.name = "LowerThird_Headline";
        titleLayer.parent = ctrl;
        titleLayer.transform.position.setValue([-barW * 0.42, -barH * 0.08]);
        var tDoc = titleLayer.property("Source Text").value;
        tDoc.fontSize = isVertical ? 44 : 36;
        tDoc.fillColor = [0.97, 0.98, 1.0];
        tDoc.justification = ParagraphJustification.LEFT_JUSTIFY;
        titleLayer.property("Source Text").setValue(tDoc);
        titleLayer.transform.opacity.expression = card.transform.opacity.expression;

        var subLayer = comp.layers.addText("[副标题或章节说明 / SUBTITLE PLACEHOLDER]");
        subLayer.name = "LowerThird_Subtitle";
        subLayer.parent = ctrl;
        subLayer.transform.position.setValue([-barW * 0.42, barH * 0.28]);
        var sDoc = subLayer.property("Source Text").value;
        sDoc.fontSize = isVertical ? 26 : 22;
        sDoc.fillColor = [0.76, 0.84, 0.95];
        sDoc.justification = ParagraphJustification.LEFT_JUSTIFY;
        subLayer.property("Source Text").setValue(sDoc);
        subLayer.transform.opacity.expression = card.transform.opacity.expression;

        alert("毛玻璃动态字幕条组件创建完成！可在 LowerThird_Glass_Controls 修改主题色与显隐进度。");
    } finally {
        app.endUndoGroup();
    }
})();

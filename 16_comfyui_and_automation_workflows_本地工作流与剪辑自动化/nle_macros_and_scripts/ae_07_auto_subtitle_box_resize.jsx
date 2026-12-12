/*
 * ae_07_auto_subtitle_box_resize.jsx
 * Automatically builds responsive rounded backdrop shape boxes behind selected (or all)
 * TextLayers using sourceRectAtTime() expressions with PadX/PadY/Roundness controls.
 * Strict ES3/ES5 ExtendScript.
 */
(function () {
    var comp = app.project.activeItem;
    if (!(comp instanceof CompItem)) {
        alert("请先打开一个活动合成 (Please open an active Composition first).");
        return;
    }

    var targets = [];
    var i;
    if (comp.selectedLayers.length > 0) {
        for (i = 0; i < comp.selectedLayers.length; i++) {
            if (comp.selectedLayers[i] instanceof TextLayer) {
                targets.push(comp.selectedLayers[i]);
            }
        }
    } else {
        for (i = 1; i <= comp.numLayers; i++) {
            if (comp.layer(i) instanceof TextLayer) {
                targets.push(comp.layer(i));
            }
        }
    }

    if (targets.length === 0) {
        alert("未检测到字幕文本图层 (No TextLayers found in composition).");
        return;
    }

    app.beginUndoGroup("Auto Subtitle Responsive Box Resize");
    try {
        for (i = 0; i < targets.length; i++) {
            var txt = targets[i];
            var box = comp.layers.addShape();
            box.name = txt.name + "_AutoBox";
            box.startTime = txt.startTime;
            box.inPoint = txt.inPoint;
            box.outPoint = txt.outPoint;
            box.moveAfter(txt);
            box.parent = txt;

            var fx = box.property("ADBE Effect Parade");
            var padX = fx.addProperty("ADBE Slider Control");
            padX.name = "Padding X";
            padX.property("ADBE Slider Control-0001").setValue(44);

            var padY = fx.addProperty("ADBE Slider Control");
            padY.name = "Padding Y";
            padY.property("ADBE Slider Control-0001").setValue(24);

            var rad = fx.addProperty("ADBE Slider Control");
            rad.name = "Corner Roundness";
            rad.property("ADBE Slider Control-0001").setValue(18);

            var grp = box.property("ADBE Root Vectors Group").addProperty("ADBE Vector Group");
            var rect = grp.property("ADBE Vectors Group").addProperty("ADBE Vector Shape - Rect");
            rect.property("ADBE Vector Rect Size").expression =
                'var t = thisLayer.parent; var r = t.sourceRectAtTime(time, false); ' +
                'var px = effect("Padding X")("Slider"); var py = effect("Padding Y")("Slider"); ' +
                '[r.width + px * 2, r.height + py * 2];';
            rect.property("ADBE Vector Rect Position").expression =
                'var t = thisLayer.parent; var r = t.sourceRectAtTime(time, false); ' +
                '[r.left + r.width * 0.5, r.top + r.height * 0.5];';
            rect.property("ADBE Vector Rect Roundness").expression =
                'effect("Corner Roundness")("Slider");';

            var fill = grp.property("ADBE Vectors Group").addProperty("ADBE Vector Graphic - Fill");
            fill.property("ADBE Vector Fill Color").setValue([0.06, 0.08, 0.12, 1.0]);
            fill.property("ADBE Vector Fill Opacity").setValue(84);

            box.transform.position.setValue([0, 0]);
        }
        alert("已为 " + targets.length + " 个字幕层生成自适应底框 (Padding X/Y 可调)。");
    } finally {
        app.endUndoGroup();
    }
})();

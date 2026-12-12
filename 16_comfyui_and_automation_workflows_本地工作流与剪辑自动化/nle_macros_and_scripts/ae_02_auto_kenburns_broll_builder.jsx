/*
 * ae_02_auto_kenburns_broll_builder.jsx
 * Applies smooth Easy-Ease Ken Burns scale & position camera animation to selected
 * still layers in the active After Effects composition (strictly ES3/ES5 ExtendScript).
 */
(function () {
    var comp = app.project.activeItem;
    if (!(comp instanceof CompItem)) {
        alert("请先打开并选中一个合成 (Please open an active Composition first).");
        return;
    }
    var layers = comp.selectedLayers;
    if (!layers || layers.length === 0) {
        alert("请先在时间轴中选中至少一个静态图片图层 (Select one or more still layers).");
        return;
    }

    var zoomFactor = 1.14;
    var panFraction = 0.04;
    var patterns = ["zoom_in", "zoom_out", "pan_right", "pan_left", "tilt_up"];

    function coverScale(layer, targetComp) {
        var rect = layer.sourceRectAtTime(layer.inPoint, false);
        if (!rect || rect.width <= 0 || rect.height <= 0) {
            return 100.0;
        }
        var sx = (targetComp.width / rect.width) * 100.0;
        var sy = (targetComp.height / rect.height) * 100.0;
        return Math.max(sx, sy);
    }

    function applyEasyEase(prop, keyIdx) {
        var easeIn = new KeyframeEase(0, 65);
        var easeOut = new KeyframeEase(0, 65);
        var val = prop.valueAtTime(prop.keyTime(keyIdx), false);
        var dims = (val instanceof Array) ? val.length : 1;
        var arrIn = [];
        var arrOut = [];
        var d;
        for (d = 0; d < dims; d++) {
            arrIn.push(easeIn);
            arrOut.push(easeOut);
        }
        prop.setTemporalEaseAtKey(keyIdx, arrIn, arrOut);
    }

    app.beginUndoGroup("Auto Ken Burns B-Roll Builder");
    try {
        var i;
        for (i = 0; i < layers.length; i++) {
            var lyr = layers[i];
            if (!lyr.transform) {
                continue;
            }
            var t0 = lyr.inPoint;
            var t1 = lyr.outPoint;
            if (t1 <= t0 + 0.1) {
                continue;
            }

            var baseS = coverScale(lyr, comp);
            var mode = patterns[i % patterns.length];
            var sStart = baseS;
            var sEnd = baseS * zoomFactor;
            var cx = comp.width * 0.5;
            var cy = comp.height * 0.5;
            var dx = comp.width * panFraction;
            var dy = comp.height * panFraction;
            var pStart = [cx, cy];
            var pEnd = [cx, cy];

            if (mode === "zoom_out") {
                sStart = baseS * zoomFactor;
                sEnd = baseS;
            } else if (mode === "pan_right") {
                sStart = baseS * 1.10;
                sEnd = baseS * 1.14;
                pStart = [cx + dx, cy];
                pEnd = [cx - dx, cy];
            } else if (mode === "pan_left") {
                sStart = baseS * 1.10;
                sEnd = baseS * 1.14;
                pStart = [cx - dx, cy];
                pEnd = [cx + dx, cy];
            } else if (mode === "tilt_up") {
                sStart = baseS * 1.10;
                sEnd = baseS * 1.14;
                pStart = [cx, cy - dy];
                pEnd = [cx, cy + dy];
            }

            var scaleProp = lyr.transform.scale;
            var posProp = lyr.transform.position;
            scaleProp.setValueAtTime(t0, [sStart, sStart]);
            scaleProp.setValueAtTime(t1, [sEnd, sEnd]);
            posProp.setValueAtTime(t0, pStart);
            posProp.setValueAtTime(t1, pEnd);

            applyEasyEase(scaleProp, scaleProp.nearestKeyIndex(t0));
            applyEasyEase(scaleProp, scaleProp.nearestKeyIndex(t1));
            applyEasyEase(posProp, posProp.nearestKeyIndex(t0));
            applyEasyEase(posProp, posProp.nearestKeyIndex(t1));
            lyr.motionBlur = true;
        }
        comp.motionBlur = true;
        alert("已为 " + layers.length + " 个图层添加平滑 Ken Burns 运镜动画！");
    } finally {
        app.endUndoGroup();
    }
})();

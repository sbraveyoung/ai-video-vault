/*
 * ae_09_camera_shake_expression_presetter.jsx
 * Applies slider-controlled procedural camera shake (subtle drift / handheld / impact)
 * with automatic overscan scaling to selected layers. Strict ES3/ES5 ExtendScript.
 */
(function () {
    var comp = app.project.activeItem;
    if (!(comp instanceof CompItem) || comp.selectedLayers.length === 0) {
        alert("请先在活动合成中选中至少一个视频/空镜图层 (Select at least one layer).");
        return;
    }

    var modeInput = prompt("选择镜头震动模式: 1=微距呼吸漂移, 2=写实手持微晃, 3=冲击瞬震", "2");
    if (modeInput === null) {
        return;
    }
    var freqVal = 1.6;
    var ampVal = 14.0;
    var rotAmp = 0.65;
    var overscan = 104.0;

    if (modeInput === "1") {
        freqVal = 0.45;
        ampVal = 8.0;
        rotAmp = 0.35;
        overscan = 103.0;
    } else if (modeInput === "3") {
        freqVal = 14.0;
        ampVal = 32.0;
        rotAmp = 1.8;
        overscan = 109.0;
    }

    app.beginUndoGroup("Apply Camera Shake Expression Preset");
    try {
        var count = comp.selectedLayers.length;
        for (var i = 0; i < count; i++) {
            var layer = comp.selectedLayers[i];
            var fx = layer.property("ADBE Effect Parade");

            var freq = fx.addProperty("ADBE Slider Control");
            freq.name = "Shake Frequency (Hz)";
            freq.property("ADBE Slider Control-0001").setValue(freqVal);

            var amp = fx.addProperty("ADBE Slider Control");
            amp.name = "Shake Amplitude (px)";
            amp.property("ADBE Slider Control-0001").setValue(ampVal);

            var rAmp = fx.addProperty("ADBE Slider Control");
            rAmp.name = "Shake Rotation (deg)";
            rAmp.property("ADBE Slider Control-0001").setValue(rotAmp);

            layer.transform.position.expression =
                'var f = effect("Shake Frequency (Hz)")("Slider"); ' +
                'var a = effect("Shake Amplitude (px)")("Slider"); ' +
                'wiggle(f, a);';
            layer.transform.rotation.expression =
                'var f = effect("Shake Frequency (Hz)")("Slider") * 0.7; ' +
                'var r = effect("Shake Rotation (deg)")("Slider"); ' +
                'wiggle(f, r);';

            var curScale = layer.transform.scale.value;
            if (curScale[0] < overscan) {
                layer.transform.scale.setValue([overscan, overscan]);
            }
        }
        alert("已为 " + count + " 个图层添加可控震动表达式并自动放大防黑边。");
    } finally {
        app.endUndoGroup();
    }
})();

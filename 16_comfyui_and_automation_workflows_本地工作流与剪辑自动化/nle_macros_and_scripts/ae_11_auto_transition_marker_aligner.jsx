/*
 * ae_11_auto_transition_marker_aligner.jsx
 * Aligns selected black-screen/alpha transition overlay layers so their exact midpoints
 * snap onto sequential Composition Markers, and sets BlendingMode.SCREEN automatically.
 * Strict ES3/ES5 ExtendScript.
 */
(function () {
    var comp = app.project.activeItem;
    if (!(comp instanceof CompItem)) {
        alert("请先打开包含合成标记的活动合成 (Open an active Composition with markers).");
        return;
    }

    var markers = comp.markerProperty;
    if (!markers || markers.numKeys === 0) {
        alert("当前合成未找到时间线标记 (No composition markers found).");
        return;
    }
    var sel = comp.selectedLayers;
    if (sel.length === 0) {
        alert("请选中需要对齐到标记点的转场素材图层 (Select transition overlay layers).");
        return;
    }

    app.beginUndoGroup("Auto Transition Marker Aligner");
    try {
        var aligned = 0;
        var limit = Math.min(sel.length, markers.numKeys);
        for (var i = 0; i < limit; i++) {
            var layer = sel[i];
            var markerTime = markers.keyTime(i + 1);
            var layerDur = layer.outPoint - layer.inPoint;
            var halfDur = layerDur * 0.5;
            layer.startTime = markerTime - halfDur - (layer.inPoint - layer.startTime);
            layer.blendingMode = BlendingMode.SCREEN;
            aligned++;
        }
        alert("已将 " + aligned + " 个转场素材中点精准吸附至时间线标记，并自动切换为滤色 (Screen) 模式。");
    } finally {
        app.endUndoGroup();
    }
})();

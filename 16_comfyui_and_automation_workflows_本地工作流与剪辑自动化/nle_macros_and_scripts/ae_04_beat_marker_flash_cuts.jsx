/*
 * ae_04_beat_marker_flash_cuts.jsx
 * Places composition beat markers at a configurable BPM and adds an Adjustment Layer
 * with snappy exposure flash pulses synced to every downbeat (ES3/ES5 ExtendScript).
 */
(function () {
    var comp = app.project.activeItem;
    if (!(comp instanceof CompItem)) {
        alert("请先打开一个合成 (Please open an active Composition first).");
        return;
    }

    var bpmInput = prompt("请输入音乐节奏 BPM (例如 120 / 128):", "120");
    if (!bpmInput) {
        return;
    }
    var bpm = parseFloat(bpmInput);
    if (isNaN(bpm) || bpm < 40 || bpm > 240) {
        alert("BPM 数值无效，请输入 40 到 240 之间的数字。");
        return;
    }

    var beatsPerCutInput = prompt("每几拍触发一次闪白卡点 (例如 4 = 每小节, 2 = 半小节):", "4");
    var beatsPerCut = parseInt(beatsPerCutInput || "4", 10);
    if (isNaN(beatsPerCut) || beatsPerCut < 1) {
        beatsPerCut = 4;
    }

    var stepSec = (60.0 / bpm) * beatsPerCut;
    var pulseHalf = 0.10;

    app.beginUndoGroup("Beat Marker & Exposure Flash Cuts (" + bpm + " BPM)");
    try {
        var adj = comp.layers.addSolid([1, 1, 1], "Beat_Flash_Pulse_" + bpm + "BPM", comp.width, comp.height, 1.0, comp.duration);
        adj.adjustmentLayer = true;

        var fx = adj.property("ADBE Effect Parade");
        var expFx = fx ? fx.addProperty("ADBE Exposure2") : null;
        var expProp = expFx ? expFx.property("ADBE Exposure2-0003") : null;

        var t = 0.0;
        var idx = 1;
        while (t < comp.duration - 0.05) {
            var mv = new MarkerValue("BEAT_" + idx + " (" + bpm + "BPM)");
            comp.markerProperty.setValueAtTime(t, mv);
            if (expProp && t > 0.05) {
                expProp.setValueAtTime(Math.max(0.0, t - pulseHalf), 0.0);
                expProp.setValueAtTime(t, 1.45);
                expProp.setValueAtTime(Math.min(comp.duration, t + pulseHalf * 1.6), 0.0);
            }
            t += stepSec;
            idx += 1;
        }
        alert("已完成 " + (idx - 1) + " 个卡点标记（" + bpm + " BPM，每 " + beatsPerCut + " 拍闪白脉冲）！");
    } finally {
        app.endUndoGroup();
    }
})();

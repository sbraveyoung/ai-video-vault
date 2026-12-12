#!/usr/bin/env python3
"""V12e: Generate 6 After Effects ExtendScript .jsx batch scripts (ae_07..12)
in 16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/nle_macros_and_scripts/.
Strict ES3/ES5 syntax passing /opt/homebrew/bin/node --check.
"""

from __future__ import annotations

from pathlib import Path

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
NLE_DIR = ROOT / "16_comfyui_and_automation_workflows_本地工作流与剪辑自动化" / "nle_macros_and_scripts"

AE_SCRIPTS: list[tuple[str, str]] = [
    (
        "ae_07_auto_subtitle_box_resize.jsx",
        """/*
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
""",
    ),
    (
        "ae_08_batch_lut_adjustment_applier.jsx",
        """/*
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
""",
    ),
    (
        "ae_09_camera_shake_expression_presetter.jsx",
        """/*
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
""",
    ),
    (
        "ae_10_batch_social_aspect_comp_duplicator.jsx",
        """/*
 * ae_10_batch_social_aspect_comp_duplicator.jsx
 * Duplicates the active master composition into 9:16 (1080x1920), 3:4 (1080x1440),
 * and 16:9 (1920x1080) delivery comps with auto-fit scaling. Strict ES3/ES5 ExtendScript.
 */
(function () {
    var srcComp = app.project.activeItem;
    if (!(srcComp instanceof CompItem)) {
        alert("请先打开源主合成 (Please open a master Composition first).");
        return;
    }

    var targets = [
        { label: "9x16_Douyin", w: 1080, h: 1920 },
        { label: "3x4_Xiaohongshu", w: 1080, h: 1440 },
        { label: "16x9_Channels", w: 1920, h: 1080 }
    ];

    app.beginUndoGroup("Batch Social Aspect Comp Duplicator");
    try {
        var outFolder = app.project.items.addFolder(srcComp.name + "_MultiAspect");
        for (var i = 0; i < targets.length; i++) {
            var spec = targets[i];
            var newComp = app.project.items.addComp(
                srcComp.name + "_" + spec.label,
                spec.w,
                spec.h,
                1.0,
                srcComp.duration,
                srcComp.frameRate
            );
            newComp.parentFolder = outFolder;

            var bgLayer = newComp.layers.add(srcComp);
            bgLayer.name = "BG_BlurFill";
            var coverScale = Math.max(spec.w / srcComp.width, spec.h / srcComp.height) * 102.0;
            bgLayer.transform.scale.setValue([coverScale, coverScale]);
            var bgFx = bgLayer.property("ADBE Effect Parade");
            if (bgFx.canAddProperty("ADBE Gaussian Blur 2")) {
                var blur = bgFx.addProperty("ADBE Gaussian Blur 2");
                blur.property("ADBE Gaussian Blur 2-0001").setValue(42);
            }

            var fgLayer = newComp.layers.add(srcComp);
            fgLayer.name = "FG_MainFrame";
            var fitScale = Math.min(spec.w / srcComp.width, spec.h / srcComp.height) * 100.0;
            fgLayer.transform.scale.setValue([fitScale, fitScale]);
        }
        alert("已成功生成 9:16、3:4 与 16:9 三套社媒适配合成，位于 " + outFolder.name + " 文件夹。");
    } finally {
        app.endUndoGroup();
    }
})();
""",
    ),
    (
        "ae_11_auto_transition_marker_aligner.jsx",
        """/*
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
""",
    ),
    (
        "ae_12_unused_footage_cleaner_collector.jsx",
        """/*
 * ae_12_unused_footage_cleaner_collector.jsx
 * Audits the AE project for unused FootageItems, moves them into an organized
 * _Unused_Footage_Quarantine folder (safe non-destructive clean) and reports counts.
 * Strict ES3/ES5 ExtendScript.
 */
(function () {
    if (!app.project || app.project.numItems === 0) {
        alert("当前项目为空 (Project is empty).");
        return;
    }

    var unused = [];
    var totalFootage = 0;
    var i;
    for (i = 1; i <= app.project.numItems; i++) {
        var item = app.project.item(i);
        if (item instanceof FootageItem && !(item.mainSource instanceof SolidSource)) {
            totalFootage++;
            if (!item.usedIn || item.usedIn.length === 0) {
                unused.push(item);
            }
        }
    }

    if (unused.length === 0) {
        alert("项目非常整洁！共检查 " + totalFootage + " 个素材，无未使用冗余文件。");
        return;
    }

    var shouldRemove = confirm(
        "检测到 " + unused.length + " / " + totalFootage + " 个未使用素材。\\n" +
        "点击 [确定] 移入 _Unused_Footage_Quarantine 隔离文件夹（安全归档），点击 [取消] 中止。"
    );
    if (!shouldRemove) {
        return;
    }

    app.beginUndoGroup("Collect Unused Footage To Quarantine");
    try {
        var qFolder = null;
        for (i = 1; i <= app.project.numItems; i++) {
            var f = app.project.item(i);
            if (f instanceof FolderItem && f.name === "_Unused_Footage_Quarantine") {
                qFolder = f;
                break;
            }
        }
        if (qFolder === null) {
            qFolder = app.project.items.addFolder("_Unused_Footage_Quarantine");
        }
        for (i = 0; i < unused.length; i++) {
            unused[i].parentFolder = qFolder;
        }
        alert("已将 " + unused.length + " 个未使用素材安全归档至 _Unused_Footage_Quarantine 文件夹。");
    } finally {
        app.endUndoGroup();
    }
})();
""",
    ),
]


def main() -> None:
    NLE_DIR.mkdir(parents=True, exist_ok=True)
    for fname, body in AE_SCRIPTS:
        p = NLE_DIR / fname
        p.write_text(body, encoding="utf-8")
        print(f"  OK {fname} ({p.stat().st_size} B)")


if __name__ == "__main__":
    main()

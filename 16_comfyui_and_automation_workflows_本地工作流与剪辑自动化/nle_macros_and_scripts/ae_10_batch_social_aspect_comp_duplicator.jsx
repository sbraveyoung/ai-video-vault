/*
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

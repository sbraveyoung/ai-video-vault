/*
 * ae_06_render_queue_h264_preset.jsx
 * Queues all selected compositions (or the active composition) to the After Effects
 * Render Queue with clean timestamped filenames and Best Settings / H.264 output naming.
 */
(function () {
    function pad2(n) {
        return n < 10 ? "0" + n : "" + n;
    }

    function timestampTag() {
        var d = new Date();
        return (
            d.getFullYear() +
            pad2(d.getMonth() + 1) +
            pad2(d.getDate()) +
            "_" +
            pad2(d.getHours()) +
            pad2(d.getMinutes())
        );
    }

    function sanitize(name) {
        return name.replace(/[\\/:*?"<>|]+/g, "_");
    }

    var targets = [];
    var i;
    for (i = 0; i < app.project.selection.length; i++) {
        if (app.project.selection[i] instanceof CompItem) {
            targets.push(app.project.selection[i]);
        }
    }
    if (targets.length === 0 && app.project.activeItem instanceof CompItem) {
        targets.push(app.project.activeItem);
    }
    if (targets.length === 0) {
        alert("请在项目面板或时间轴中选中至少一个合成 (Select one or more Compositions).");
        return;
    }

    var outFolder = Folder.selectDialog("选择批量渲染输出目录 (Select Output Folder)");
    if (!outFolder) {
        return;
    }

    var ts = timestampTag();
    var queued = 0;
    app.beginUndoGroup("Batch Queue Comps with Timestamped H.264 Naming");
    try {
        for (i = 0; i < targets.length; i++) {
            var c = targets[i];
            var rqItem = app.project.renderQueue.items.add(c);
            try {
                rqItem.applyTemplate("Best Settings");
            } catch (e1) {
                // Keep default render settings if localized template name differs
            }
            var om = rqItem.outputModule(1);
            var h264Applied = false;
            var templates = ["H.264 - Match Render Settings - 15 Mbps", "High Quality"];
            var tIdx;
            for (tIdx = 0; tIdx < templates.length; tIdx++) {
                try {
                    om.applyTemplate(templates[tIdx]);
                    if (tIdx === 0) {
                        h264Applied = true;
                    }
                    break;
                } catch (e2) {
                    // Try next fallback template
                }
            }
            var ext = h264Applied ? ".mp4" : ".mov";
            var aspectTag = c.height > c.width ? "9x16" : "16x9";
            var outFile = new File(outFolder.fsName + "/" + sanitize(c.name) + "_" + aspectTag + "_" + ts + ext);
            om.file = outFile;
            queued += 1;
        }
        alert("已成功将 " + queued + " 个合成加入渲染队列！\n输出目录: " + outFolder.fsName);
    } finally {
        app.endUndoGroup();
    }
})();

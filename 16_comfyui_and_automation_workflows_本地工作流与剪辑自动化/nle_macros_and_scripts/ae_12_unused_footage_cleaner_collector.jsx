/*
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
        "检测到 " + unused.length + " / " + totalFootage + " 个未使用素材。\n" +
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

/*
 * ae_01_batch_import_organize_folders.jsx
 * Batch-imports and organizes the 17 AI Video Universal Asset Kit folders
 * into structured After Effects project bins (strictly ES3/ES5 ExtendScript).
 */
(function () {
    var ASSET_FOLDERS = [
        "01_images_图片素材",
        "02_audio_音频素材",
        "03_transitions_视频转场",
        "04_animations_动画特效",
        "05_3d_models_3D模型",
        "06_luts_and_templates_调色预设与分镜脚本",
        "07_showcase_demo_成片样片",
        "08_broll_videos_动态自然空镜视频",
        "09_motion_backgrounds_动态循环背景视频",
        "10_textures_and_mattes_质感底纹与遮罩",
        "11_motion_graphics_动态包装与片头组件",
        "12_subtitle_styles_and_presets_字幕样式与剪辑预设",
        "13_3d_turntables_3D模型动态旋转视频",
        "14_vector_svg_and_icons_矢量装饰与图标组件",
        "15_ai_prompt_and_storyboard_vault_通用提示词与分镜宝典",
        "16_comfyui_and_automation_workflows_本地工作流与剪辑自动化",
        "17_html5_webgl_motion_templates_交互式动态视觉模板"
    ];

    var IMPORTABLE_EXTS = {
        ".mp4": true,
        ".mov": true,
        ".png": true,
        ".jpg": true,
        ".jpeg": true,
        ".wav": true,
        ".mp3": true,
        ".psd": true,
        ".ai": true
    };

    function getExt(name) {
        var dot = name.lastIndexOf(".");
        if (dot < 0) {
            return "";
        }
        return name.substring(dot).toLowerCase();
    }

    function findOrCreateBin(parentFolder, binName) {
        var i;
        for (i = 1; i <= app.project.numItems; i++) {
            var item = app.project.item(i);
            if (item instanceof FolderItem && item.name === binName && item.parentFolder === parentFolder) {
                return item;
            }
        }
        var created = app.project.items.addFolder(binName);
        created.parentFolder = parentFolder;
        return created;
    }

    function importFolderRecursive(fsFolder, targetBin, stats) {
        var entries = fsFolder.getFiles();
        var i;
        for (i = 0; i < entries.length; i++) {
            var entry = entries[i];
            if (entry.name.charAt(0) === ".") {
                continue;
            }
            if (entry instanceof Folder) {
                var subBin = findOrCreateBin(targetBin, entry.displayName);
                importFolderRecursive(entry, subBin, stats);
            } else if (entry instanceof File) {
                var ext = getExt(entry.name);
                if (!IMPORTABLE_EXTS[ext]) {
                    continue;
                }
                try {
                    var io = new ImportOptions(entry);
                    if (io.canImportAs(ImportAsType.FOOTAGE)) {
                        io.importAs = ImportAsType.FOOTAGE;
                        var imported = app.project.importFile(io);
                        imported.parentFolder = targetBin;
                        stats.imported += 1;
                    }
                } catch (err) {
                    stats.skipped += 1;
                }
            }
        }
    }

    var rootFolder = Folder.selectDialog("选择素材库根目录 (Select AI Video Asset Kit Root Folder)");
    if (!rootFolder) {
        return;
    }

    app.beginUndoGroup("Batch Import & Organize 17 Asset Kit Folders");
    try {
        var masterBin = findOrCreateBin(app.project.rootFolder, "AI_Video_Universal_Kit");
        var stats = { imported: 0, skipped: 0, bins: 0 };
        var k;
        for (k = 0; k < ASSET_FOLDERS.length; k++) {
            var dirPath = new Folder(rootFolder.fsName + "/" + ASSET_FOLDERS[k]);
            if (dirPath.exists) {
                var catBin = findOrCreateBin(masterBin, ASSET_FOLDERS[k]);
                stats.bins += 1;
                importFolderRecursive(dirPath, catBin, stats);
            }
        }
        alert(
            "素材导入完成！\n" +
            "已整理分组数: " + stats.bins + "\n" +
            "成功导入素材: " + stats.imported + "\n" +
            "跳过非媒体文件: " + stats.skipped
        );
    } finally {
        app.endUndoGroup();
    }
})();

/*
 * ae_27_batch_audition_swap_06_cube_luts_lumetri.jsx
 * Opens a compact ScriptUI LUT audition palette for category 06_ cinema .cube LUTs:
 * creates or locates a top Adjustment Layer carrying Lumetri Color ("ADBE Lumetri") or
 * Apply Color LUT ("ADBE Apply Color LUT2"), lets editors step Previous/Next across all
 * .cube presets, adjusts blend opacity (default 72%, within 55%-85% cinema sweet spot),
 * and logs the chosen LUT into layer markers & comments for team handoff.
 * Strict ES3/ES5 ExtendScript.
 */
(function () {
    function findOrCreateGradeLayer(comp) {
        var i;
        for (i = 1; i <= comp.numLayers; i++) {
            var lyr = comp.layer(i);
            if (lyr.adjustmentLayer && lyr.name.indexOf("GRADE_06_LUT") === 0) {
                return lyr;
            }
        }
        var adj = comp.layers.addSolid([1, 1, 1], "GRADE_06_LUT_Adjustment", comp.width, comp.height, 1.0, comp.duration);
        adj.adjustmentLayer = true;
        adj.label = 16;
        adj.moveToBeginning();
        return adj;
    }

    function ensureLumetriOrLutEffect(adjLayer) {
        var fxParade = adjLayer.property("ADBE Effect Parade");
        var fx = fxParade.property("ADBE Lumetri");
        if (fx) {
            return { effect: fx, mode: "lumetri" };
        }
        try {
            fx = fxParade.addProperty("ADBE Lumetri");
            fx.name = "06_Cinema_LUT_Lumetri";
            return { effect: fx, mode: "lumetri" };
        } catch (e1) {}

        fx = fxParade.property("ADBE Apply Color LUT2");
        if (!fx) {
            fx = fxParade.addProperty("ADBE Apply Color LUT2");
            fx.name = "06_Cinema_LUT_Utility";
        }
        return { effect: fx, mode: "lut_utility" };
    }

    function applyLutToLayer(comp, adjLayer, cubeFile, strengthPct) {
        var wrapper = ensureLumetriOrLutEffect(adjLayer);
        adjLayer.property("ADBE Transform Group").property("ADBE Opacity").setValue(strengthPct);
        adjLayer.comment = "Active 06_ LUT: " + cubeFile.displayName + " | Path: " + cubeFile.fsName + " | Strength: " + strengthPct + "%";

        var appliedDirect = false;
        if (wrapper.mode === "lumetri") {
            try {
                var creativeLutProp = wrapper.effect.property("ADBE Lumetri-0024");
                if (creativeLutProp && creativeLutProp.canSetValue) {
                    creativeLutProp.setValue(cubeFile.fsName);
                    appliedDirect = true;
                }
            } catch (e2) {}
        }

        var mk = new MarkerValue("LUT: " + cubeFile.displayName + " (" + Math.round(strengthPct) + "%)");
        adjLayer.property("ADBE Marker").setValueAtTime(comp.time, mk);
        return appliedDirect;
    }

    function runLutAuditioner() {
        var comp = app.project ? app.project.activeItem : null;
        if (!comp || !(comp instanceof CompItem)) {
            alert("请先激活需要试色调色的目标合成 (Composition)。");
            return;
        }

        var lutFolder = Folder.selectDialog("选择 06_ 电影感调色 CUBE 目录 (06_luts_.../luts_电影感调色CUBE)");
        if (!lutFolder) {
            return;
        }

        var cubes = lutFolder.getFiles("*.cube");
        if (!cubes || cubes.length === 0) {
            alert("所选目录未找到 .cube 调色预设文件。");
            return;
        }

        cubes.sort(function (a, b) {
            return a.displayName < b.displayName ? -1 : (a.displayName > b.displayName ? 1 : 0);
        });

        var state = { index: 0, strength: 72 };
        var dlg = new Window("dialog", "06_ 电影感 .cube LUT 批量试色切换器");
        dlg.orientation = "column";
        dlg.alignChildren = ["fill", "top"];
        dlg.spacing = 10;
        dlg.margins = 14;

        var infoTxt = dlg.add("statictext", undefined, "共载入 " + cubes.length + " 套 .cube LUT | 目标合成: " + comp.name);
        var listNames = [];
        var i;
        for (i = 0; i < cubes.length; i++) {
            listNames.push((i + 1) + ". " + cubes[i].displayName);
        }
        var drop = dlg.add("dropdownlist", undefined, listNames);
        drop.selection = 0;

        var sliderGrp = dlg.add("group");
        sliderGrp.orientation = "row";
        sliderGrp.add("statictext", undefined, "调色强度 (推荐55-85%):");
        var slider = sliderGrp.add("slider", undefined, 72, 10, 100);
        slider.preferredSize.width = 180;
        var valLabel = sliderGrp.add("statictext", undefined, "72%");
        valLabel.characters = 5;

        var statusTxt = dlg.add("statictext", undefined, "就绪：点击上一套/下一套或立即应用至 Lumetri 调节层。", { multiline: true });
        statusTxt.preferredSize.height = 38;

        var btnGrp = dlg.add("group");
        btnGrp.orientation = "row";
        var prevBtn = btnGrp.add("button", undefined, "< 上一套");
        var applyBtn = btnGrp.add("button", undefined, "应用当前 LUT");
        var nextBtn = btnGrp.add("button", undefined, "下一套 >");
        var closeBtn = btnGrp.add("button", undefined, "完成关闭", { name: "ok" });

        function syncSelection(idx) {
            state.index = (idx + cubes.length) % cubes.length;
            drop.selection = state.index;
            var cubeFile = cubes[state.index];
            app.beginUndoGroup("Audition 06_ Cube LUT");
            try {
                var adj = findOrCreateGradeLayer(comp);
                var ok = applyLutToLayer(comp, adj, cubeFile, Math.round(slider.value));
                statusTxt.text = (ok ? "已加载至 Lumetri: " : "已更新调节层与路径注释 (请在 Lumetri Look 槽确认): ") + cubeFile.displayName;
            } catch (err) {
                statusTxt.text = "应用异常: " + err.toString();
            } finally {
                app.endUndoGroup();
            }
        }

        slider.onChanging = function () {
            valLabel.text = Math.round(slider.value) + "%";
        };
        drop.onChange = function () {
            if (drop.selection) {
                state.index = drop.selection.index;
            }
        };
        prevBtn.onClick = function () {
            syncSelection(state.index - 1);
        };
        nextBtn.onClick = function () {
            syncSelection(state.index + 1);
        };
        applyBtn.onClick = function () {
            syncSelection(drop.selection ? drop.selection.index : state.index);
        };
        closeBtn.onClick = function () {
            dlg.close();
        };

        dlg.center();
        dlg.show();
    }

    runLutAuditioner();
})();

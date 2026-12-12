/*
 * ae_32_import_49_lottie_svg_spec_to_shape_rig.jsx
 * Reads a category 49_ Lottie JSON animation specification (vec_motion_*.json) or SVG diagram
 * .meta.json sidecar, builds an exact-resolution vector master precomp matching fr/ip/op/w/h,
 * reconstructs placeholder vector shape layers and expression control sliders for every Lottie
 * layer entry, and stamps all spec markers for rapid Bodymovin / AE vector diagram customization.
 * Strict ES3/ES5 ExtendScript.
 */
(function () {
    function parseJsonSafe(raw) {
        if (typeof JSON !== "undefined" && JSON && typeof JSON.parse === "function") {
            return JSON.parse(raw);
        }
        return eval("(" + raw + ")");
    }

    function readTextFile(f) {
        f.encoding = "UTF-8";
        if (!f.open("r")) {
            return null;
        }
        var content = f.read();
        f.close();
        return content;
    }

    function addSliderControl(layer, sliderName, defaultVal) {
        var fx = layer.property("ADBE Effect Parade");
        var ctrl = fx.addProperty("ADBE Slider Control");
        ctrl.name = sliderName;
        ctrl.property("ADBE Slider Control-0001").setValue(defaultVal);
        return ctrl;
    }

    function buildLottieShapeRig() {
        var specFile = File.openDialog("选择 49_ Lottie 矢量动画规范 JSON (vec_motion_*.json)", "*.json");
        if (!specFile) {
            return;
        }

        var raw = readTextFile(specFile);
        if (!raw) {
            alert("无法读取选中的 49_ JSON 规范文件。");
            return;
        }

        var spec;
        try {
            spec = parseJsonSafe(raw);
        } catch (parseErr) {
            alert("JSON 解析失败: " + parseErr.toString());
            return;
        }

        var w = (typeof spec.w === "number" && spec.w > 0) ? Math.round(spec.w) : 1080;
        var h = (typeof spec.h === "number" && spec.h > 0) ? Math.round(spec.h) : 1080;
        var fps = (typeof spec.fr === "number" && spec.fr > 0) ? spec.fr : 60;
        var ip = (typeof spec.ip === "number") ? spec.ip : 0;
        var op = (typeof spec.op === "number" && spec.op > ip) ? spec.op : fps * 4;
        var durSec = Math.max(0.5, (op - ip) / fps);
        var compName = "49_VectorRig_" + (spec.nm ? String(spec.nm).replace(/[^A-Za-z0-9_\-]/g, "_") : specFile.displayName.replace(/\.json$/i, ""));

        app.beginUndoGroup("Import 49_ Lottie Spec to Vector Shape Rig");
        try {
            var bin = app.project.items.addFolder("_49_Lottie_VectorRigs");
            var rigComp = app.project.items.addComp(compName, w, h, 1.0, durSec, fps);
            rigComp.parentFolder = bin;

            var masterCtrl = rigComp.layers.addNull(durSec);
            masterCtrl.name = "CTRL_49_LottieMaster";
            masterCtrl.label = 1;
            addSliderControl(masterCtrl, "Global_Progress_Pct", 100);
            addSliderControl(masterCtrl, "Stroke_Width_Px", 6);
            addSliderControl(masterCtrl, "Rotation_Speed_Mult", 1);

            var lottieLayers = (spec.layers && spec.layers instanceof Array) ? spec.layers : [];
            var createdShapes = 0;
            var i;
            for (i = 0; i < lottieLayers.length; i++) {
                var lSpec = lottieLayers[i] || {};
                var lName = lSpec.nm ? String(lSpec.nm) : ("VectorLayer_" + (i + 1));
                var lIn = (typeof lSpec.ip === "number") ? Math.max(0, (lSpec.ip - ip) / fps) : 0;
                var lOut = (typeof lSpec.op === "number") ? Math.min(durSec, (lSpec.op - ip) / fps) : durSec;
                if (lOut <= lIn) {
                    lOut = durSec;
                }

                var shp = rigComp.layers.addShape();
                shp.name = "L" + (i + 1) + "_" + lName;
                shp.inPoint = lIn;
                shp.outPoint = lOut;
                shp.label = 9;

                var contents = shp.property("ADBE Root Vectors Group");
                var grp = contents.addProperty("ADBE Vector Group");
                grp.name = "SpecGeometry";
                var vecs = grp.property("ADBE Vectors Group");

                var ell = vecs.addProperty("ADBE Vector Shape - Ellipse");
                var radiusScale = Math.max(0.18, 0.62 - i * 0.08);
                var dia = Math.round(Math.min(w, h) * radiusScale);
                ell.property("ADBE Vector Ellipse Size").setValue([dia, dia]);

                var stroke = vecs.addProperty("ADBE Vector Graphic - Stroke");
                stroke.property("ADBE Vector Stroke Color").setValue([0.24, 0.84, 0.96, 1.0]);
                stroke.property("ADBE Vector Stroke Width").expression = "thisComp.layer('CTRL_49_LottieMaster').effect('Stroke_Width_Px')('Slider')";

                var trim = vecs.addProperty("ADBE Vector Filter - Trim");
                trim.property("ADBE Vector Trim End").expression = "clamp(thisComp.layer('CTRL_49_LottieMaster').effect('Global_Progress_Pct')('Slider'), 0, 100)";

                shp.parent = masterCtrl;
                createdShapes += 1;
            }

            if (spec.markers && spec.markers instanceof Array) {
                var m;
                for (m = 0; m < spec.markers.length; m++) {
                    var mk = spec.markers[m];
                    if (mk && typeof mk.tm === "number") {
                        var tSec = Math.max(0, (mk.tm - ip) / fps);
                        rigComp.markerProperty.setValueAtTime(tSec, new MarkerValue(mk.cm ? String(mk.cm) : ("Marker_" + (m + 1))));
                    }
                }
            }

            rigComp.openInViewer();
            alert(
                "49_ Lottie 规范矢量控制骨架创建完成！\n" +
                "合成: " + compName + " (" + w + "x" + h + " @ " + fps + "fps, " + durSec.toFixed(2) + "s)\n" +
                "已生成受控矢量图层: " + createdShapes + " 个（含全局进度/描边滑块）。"
            );
        } catch (runErr) {
            alert("49_ 矢量骨架构建失败: " + runErr.toString());
        } finally {
            app.endUndoGroup();
        }
    }

    buildLottieShapeRig();
})();

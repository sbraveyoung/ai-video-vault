/*
 * ae_22_auto_build_4stem_score_comp_from_40_bundle.jsx
 * Reads a category 40_ bundle_*.json multitrack score manifest, imports all 4 circular-loopable
 * stems (drums, bass, harmony_pad, lead_melody), creates a sample-accurate 4-stem score comp with
 * BPM bar markers, dynamic build-up audio level keyframes (Intro -> Groove -> Climax -> Outro),
 * and an Expression Control master ducking slider for voiceover pockets.
 * Strict ES3/ES5 ExtendScript.
 */
(function () {
    function parseJsonSafe(raw) {
        if (typeof JSON !== "undefined" && JSON && typeof JSON.parse === "function") {
            return JSON.parse(raw);
        }
        return eval("(" + raw + ")");
    }

    function readTextFile(fileObj) {
        fileObj.encoding = "UTF-8";
        if (!fileObj.open("r")) {
            throw new Error("无法读取清单文件: " + fileObj.fsName);
        }
        var txt = fileObj.read();
        fileObj.close();
        return txt;
    }

    function resolveStemFile(bundleFile, stemObj) {
        var direct = new File(bundleFile.parent.fsName + "/" + stemObj.file_name);
        if (direct.exists) {
            return direct;
        }
        var rootProbe = bundleFile.parent.parent;
        if (rootProbe && stemObj.path) {
            var rel = new File(rootProbe.fsName + "/" + stemObj.path);
            if (rel.exists) {
                return rel;
            }
        }
        return null;
    }

    function applyDynamicEnvelope(layer, totalDur, enterSec, exitSec, baseDb) {
        var audioGrp = layer.property("ADBE Audio Group");
        if (!audioGrp) {
            return;
        }
        var lvl = audioGrp.property("ADBE Audio Levels");
        if (!lvl) {
            return;
        }
        var muteDb = -48.0;
        if (enterSec > 0.25) {
            lvl.setValueAtTime(0, [muteDb, muteDb]);
            lvl.setValueAtTime(Math.max(0, enterSec - 0.35), [muteDb, muteDb]);
            lvl.setValueAtTime(enterSec, [baseDb, baseDb]);
        } else {
            lvl.setValueAtTime(0, [baseDb, baseDb]);
        }
        if (exitSec < totalDur - 0.4) {
            lvl.setValueAtTime(exitSec, [baseDb, baseDb]);
            lvl.setValueAtTime(Math.min(totalDur, exitSec + 0.8), [muteDb, muteDb]);
        } else {
            lvl.setValueAtTime(Math.max(enterSec, totalDur - 1.2), [baseDb, baseDb]);
            lvl.setValueAtTime(totalDur, [-36.0, -36.0]);
        }
    }

    function buildFourStemScoreComp() {
        var bundleFile = File.openDialog("选择 40_ 四轨分轨配乐清单 (bundle_*.json)", "*.json");
        if (!bundleFile) {
            return;
        }

        var manifest;
        try {
            manifest = parseJsonSafe(readTextFile(bundleFile));
        } catch (err) {
            alert("bundle JSON 解析失败: " + err.toString());
            return;
        }

        if (!manifest || !manifest.stems) {
            alert("所选 JSON 未包含 stems 对象，请确认是否为 40_ bundle_*.json 文件。");
            return;
        }

        var bpm = (typeof manifest.bpm === "number") ? manifest.bpm : 100;
        var barSec = (typeof manifest.bar_duration_sec === "number") ? manifest.bar_duration_sec : (240.0 / bpm);
        var exactDur = (typeof manifest.exact_duration_sec === "number") ? manifest.exact_duration_sec : 30.0;
        var loops = 2;
        var totalDur = exactDur * loops;
        var compName = "4Stem_" + (manifest.bundle_id || "ScoreMix") + "_" + bpm + "bpm";

        app.beginUndoGroup("Auto-Build 4-Stem Score Comp from 40_ Bundle");
        try {
            var bin = app.project.items.addFolder("_40_Score_" + (manifest.bundle_id || "Bundle"));
            var comp = app.project.items.addComp(compName, 1920, 1080, 1.0, totalDur, 30);
            comp.parentFolder = bin;

            var ctrlNull = comp.layers.addNull(totalDur);
            ctrlNull.name = "CTRL_4Stem_VoiceDuck_Bus";
            ctrlNull.label = 1;
            var duckFx = ctrlNull.property("ADBE Effect Parade").addProperty("ADBE Slider Control");
            duckFx.name = "Voiceover_Duck_dB";
            duckFx.property("ADBE Slider Control-0001").setValue(-6.0);

            var stemOrder = [
                { key: "harmony_pad", name: "Stem1_HarmonyPad", enter: 0.0, exit: totalDur, db: -16.0, label: 8 },
                { key: "bass", name: "Stem2_BassFoundation", enter: barSec * 4, exit: totalDur - barSec * 2, db: -14.0, label: 9 },
                { key: "drums", name: "Stem3_DrumsPercussion", enter: barSec * 8, exit: totalDur - barSec * 2, db: -13.0, label: 11 },
                { key: "lead_melody", name: "Stem4_LeadMelody", enter: exactDur, exit: totalDur - barSec * 2, db: -12.0, label: 13 }
            ];

            var loadedCount = 0;
            var i;
            for (i = 0; i < stemOrder.length; i++) {
                var spec = stemOrder[i];
                var sObj = manifest.stems[spec.key];
                if (!sObj) {
                    continue;
                }
                var wavFile = resolveStemFile(bundleFile, sObj);
                if (!wavFile) {
                    continue;
                }
                var footage = app.project.importFile(new ImportOptions(wavFile));
                footage.parentFolder = bin;
                if (footage.mainSource) {
                    footage.mainSource.loop = loops;
                }
                var lyr = comp.layers.add(footage, totalDur);
                lyr.name = spec.name + "_" + (manifest.musical_key || "");
                lyr.startTime = 0;
                lyr.inPoint = 0;
                lyr.outPoint = totalDur;
                lyr.label = spec.label;
                applyDynamicEnvelope(lyr, totalDur, spec.enter, spec.exit, spec.db);
                loadedCount += 1;
            }

            var totalBars = Math.floor(totalDur / barSec);
            var b;
            for (b = 0; b < totalBars; b += 4) {
                var tBar = b * barSec;
                var secTag = (b === 0) ? "INTRO_PAD" : ((b === 4) ? "BUILD_BASS" : ((b === 8) ? "GROOVE_DRUMS" : ("BAR_" + (b + 1))));
                comp.markerProperty.setValueAtTime(tBar, new MarkerValue(secTag + " (" + bpm + " BPM)"));
            }

            comp.openInViewer();
            alert(
                "已基于 40_ 清单构建四轨动态分轨合成！\n" +
                "合成: " + compName + "\n" +
                "调性/速度: " + (manifest.musical_key || "N/A") + " @ " + bpm + " BPM (" + totalDur.toFixed(1) + "s)\n" +
                "导入分轨: " + loadedCount + " / 4（含渐进式编曲音量包络与 4 小节拍点标记）。"
            );
        } catch (runErr) {
            alert("构建四轨分轨合成失败: " + runErr.toString());
        } finally {
            app.endUndoGroup();
        }
    }

    buildFourStemScoreComp();
})();

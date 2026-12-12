/*
 * ae_33_import_48_vo_pacing_cues_and_ducking_markers.jsx
 * Imports a category 48_ voiceover prosody JSON template (vo_prosody_*.json), stamps timeline
 * markers for every sample_ssml_cues entry (cue_id, section, score_state, target CPM), and
 * writes smooth sidechain-style audio-level ducking keyframes (attack/release ms + twist
 * silence dips) onto all currently selected BGM / score audio layers in the active comp.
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
        var raw = f.read();
        f.close();
        return raw;
    }

    function applyDuckingToAudioLayer(layer, cues, duckDb, attackSec, releaseSec, twistDb) {
        var audioGrp = layer.property("ADBE Audio Group");
        if (!audioGrp) {
            return false;
        }
        var lvl = audioGrp.property("ADBE Audio Levels");
        if (!lvl) {
            return false;
        }
        var baseVal = lvl.value;
        var baseL = (baseVal instanceof Array && baseVal.length >= 2) ? baseVal[0] : 0.0;
        var baseR = (baseVal instanceof Array && baseVal.length >= 2) ? baseVal[1] : baseL;

        var i;
        for (i = 0; i < cues.length; i++) {
            var cue = cues[i];
            if (!cue || typeof cue.start_sec !== "number" || typeof cue.end_sec !== "number") {
                continue;
            }
            var tIn = Math.max(0.0, cue.start_sec);
            var tOut = Math.max(tIn + 0.1, cue.end_sec);
            var isTwist = (cue.section && String(cue.section).indexOf("twist") !== -1) ||
                (cue.score_state && String(cue.score_state).indexOf("silence") !== -1);
            var targetDrop = isTwist ? Math.min(duckDb, twistDb - baseL) : duckDb;

            var preT = Math.max(0.0, tIn - attackSec);
            lvl.setValueAtTime(preT, [baseL, baseR]);
            lvl.setValueAtTime(tIn, [baseL + targetDrop, baseR + targetDrop]);
            lvl.setValueAtTime(tOut, [baseL + targetDrop, baseR + targetDrop]);
            lvl.setValueAtTime(tOut + releaseSec, [baseL, baseR]);
        }
        return true;
    }

    function importVoPacingAndDucking() {
        var comp = app.project.activeItem;
        if (!comp || !(comp instanceof CompItem)) {
            alert("请先激活目标合成（CompItem），并可选中需要自动闪避的 BGM/配乐音轨。");
            return;
        }

        var voFile = File.openDialog("选择 48_ AI口播气口与韵律模板 JSON (vo_prosody_*.json)", "*.json");
        if (!voFile) {
            return;
        }

        var raw = readTextFile(voFile);
        if (!raw) {
            alert("无法读取 48_ 口播韵律 JSON 文件。");
            return;
        }

        var spec;
        try {
            spec = parseJsonSafe(raw);
        } catch (err) {
            alert("48_ JSON 解析失败: " + err.toString());
            return;
        }

        var cues = (spec.sample_ssml_cues && spec.sample_ssml_cues instanceof Array) ? spec.sample_ssml_cues : [];
        if (cues.length === 0) {
            alert("该 JSON 中未找到 sample_ssml_cues 数组。");
            return;
        }

        var duckDb = (typeof spec.voice_ducking_db === "number") ? spec.voice_ducking_db : -9.0;
        var dyn = spec.sidechain_dynamics || {};
        var attackSec = ((typeof dyn.attack_ms === "number") ? dyn.attack_ms : 25) / 1000.0;
        var releaseSec = ((typeof dyn.release_ms === "number") ? dyn.release_ms : 240) / 1000.0;
        var twistDb = (typeof dyn.twist_silence_bgm_db === "number") ? dyn.twist_silence_bgm_db : -30.0;

        app.beginUndoGroup("Import 48_ VO Pacing Cues & BGM Ducking");
        try {
            var stamped = 0;
            var i;
            for (i = 0; i < cues.length; i++) {
                var c = cues[i];
                if (!c || typeof c.start_sec !== "number") {
                    continue;
                }
                var label = (c.cue_id || ("cue_" + (i + 1))) + " [" + (c.section || "vo") + " | " + (c.score_state || "bed") + "]";
                var mv = new MarkerValue(label);
                if (typeof c.end_sec === "number" && c.end_sec > c.start_sec) {
                    mv.duration = c.end_sec - c.start_sec;
                }
                comp.markerProperty.setValueAtTime(c.start_sec, mv);
                stamped += 1;
            }

            var duckedLayers = 0;
            var sel = comp.selectedLayers;
            var k;
            for (k = 0; k < sel.length; k++) {
                if (sel[k].hasAudio) {
                    if (applyDuckingToAudioLayer(sel[k], cues, duckDb, attackSec, releaseSec, twistDb)) {
                        duckedLayers += 1;
                    }
                }
            }

            alert(
                "48_ 口播气口标尺与音乐闪避包络写入完成！\n" +
                "模板: " + (spec.prosody_id || voFile.displayName) + "\n" +
                "已打点口播气口标记: " + stamped + " 处 | 已写闪避包络音轨: " + duckedLayers + " 条 (闪避 " + duckDb + " dB)。"
            );
        } catch (runErr) {
            alert("48_ 口播气口导入失败: " + runErr.toString());
        } finally {
            app.endUndoGroup();
        }
    }

    importVoPacingAndDucking();
})();

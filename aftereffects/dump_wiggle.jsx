// dump_wiggle.jsx -- write the values of the expression wiggle() to a text file (After Effects 2025 or 2026).
//
// Why: tools/ae_wiggle.py is wiggle() rebuilt from a reading of the program's machine code. This script gives the
// values of After Effects itself, for the same inputs, so that the two can be compared number by number with
// tools/check_after_effects.py. Nothing is rendered: each value is property.valueAtTime(t, false). It takes a
// few seconds. It can test only the noise of the After Effects version that runs it (version "2026" of the tools,
// which is also that of 2025), not the noise of 2014.
//
// It makes a NEW project (After Effects asks to save an open one first), makes small comps with solids, a camera
// and two effects, and a "rig" comp with the settings found in the drone video (23.976 fps; wiggle(12, 1) on
// X Rotation of layer 2, wiggle(13, 1) on Y Rotation of layer 3). It sets one expression on each tested property
// and writes wiggle_dump.txt beside this script (tab-separated; one line for each tested property), once for
// each expression engine (Legacy ExtendScript, JavaScript). It does not save the project.
// Needs: Settings > Scripting & Expressions > "Allow Scripts to Write Files and Access Network".
// Run: File > Scripts > Run Script File... and choose this file.

(function () {
    var OUT = (new File($.fileName)).parent.fsName + "/wiggle_dump.txt";
    var NFRAMES = 48;
    var lines = [];
    var failed = false;

    function save() {
        if (failed) return;
        try {
            var f = new File(OUT);
            f.encoding = "UTF-8";
            f.lineFeed = "Unix";
            f.open("w");
            f.write(lines.join("\n") + "\n");
            f.close();
        } catch (e) { failed = true; alert("could not write " + OUT + ": " + e.toString()); }
    }
    function log(s) { lines.push(s); save(); }

    function findProp(group, name) {
        var i, p, r;
        for (i = 1; i <= group.numProperties; i++) {
            p = group.property(i);
            if (p.name === name) return p;
            if (p.propertyType === PropertyType.INDEXED_GROUP || p.propertyType === PropertyType.NAMED_GROUP) {
                r = findProp(p, name);
                if (r) return r;
            }
        }
        return null;
    }
    // match names and property indexes from the layer down to the property
    function pathOf(p) {
        var names = [], idx = [];
        while (p && p.parentProperty) {
            names.unshift(p.matchName);
            idx.unshift(p.propertyIndex);
            p = p.parentProperty;
        }
        return names.join("/") + "\t" + idx.join("/");
    }
    function flat(v) {
        var o = [], i;
        if (v instanceof Array) { for (i = 0; i < v.length; i++) o.push(v[i].toFixed(9)); } else { o.push(Number(v).toFixed(9)); }
        return o.join(",");
    }
    // one line: tag, comp, fps, layer index, layer name, start time, match-name path, index path, expression,
    //           the value with no expression, then one value (all dimensions) for each frame
    function dump(tag, comp, layer, prop, expr, nfr) {
        var row, n, t, err = "";
        if (!nfr) nfr = NFRAMES;
        try {
            prop.expression = expr;
            err = prop.expressionError;
        } catch (e) { err = e.toString(); }
        row = [tag, comp.name, comp.frameRate.toFixed(6), layer.index, layer.name, layer.startTime.toFixed(6),
               pathOf(prop), expr.replace(/\n/g, " "), flat(prop.valueAtTime(0, true))];
        if (err) {
            row.push("ERROR " + String(err).replace(/[\r\n\t]+/g, " "));
        } else {
            for (n = 0; n < nfr; n++) {
                t = n * comp.frameDuration;
                try { row.push(flat(prop.valueAtTime(t, false))); } catch (e2) { row.push("ERROR " + e2.toString()); break; }
            }
        }
        log(row.join("\t"));
    }
    function tr(layer, name) { return layer.property("ADBE Transform Group").property(name); }

    var proj = app.newProject();
    if (!proj) { alert("no new project; stopped"); return; }
    log("# After Effects " + app.version + ", " + new Date().toString());
    log("# columns: engine, comp, fps, layer index, layer name, layer start (s), match-name path, index path, expression, value without expression, then " + NFRAMES + " values (300 in the rig comp) at t = n / fps");

    var GRAY = [0.5, 0.5, 0.5];
    function build(tag) {
        var comp, L, fx, p, k, c2, fpsList = [30, 29.97, 23.976, 25, 60], i;

        // comp A: 24 fps, eight solids. Layer indexes are read at dump time (a new layer goes to the top).
        comp = proj.items.addComp(tag + "_A24", 1280, 720, 1.0, 10, 24);
        var names = ["s_f12", "s_f5", "s_f1", "s_oct3", "s_time2", "s_seed7", "s_3d", "s_start2", "s_post12", "s_other", "s_fx", "s_seed7f"];
        var S = {};
        for (i = names.length - 1; i >= 0; i--) S[names[i]] = comp.layers.addSolid(GRAY, names[i], 200, 100, 1.0, 10);
        dump(tag, comp, S.s_f12, tr(S.s_f12, "ADBE Position"), "wiggle(12, 100)");
        dump(tag, comp, S.s_f5, tr(S.s_f5, "ADBE Position"), "wiggle(5, 100)");
        dump(tag, comp, S.s_f1, tr(S.s_f1, "ADBE Position"), "wiggle(1, 100)");
        dump(tag, comp, S.s_oct3, tr(S.s_oct3, "ADBE Position"), "wiggle(12, 100, 3, 0.5)");
        dump(tag, comp, S.s_time2, tr(S.s_time2, "ADBE Position"), "wiggle(12, 100, 1, 0.5, time * 2)");
        dump(tag, comp, S.s_seed7, tr(S.s_seed7, "ADBE Position"), "seedRandom(7, true); wiggle(12, 100)");
        dump(tag, comp, S.s_seed7f, tr(S.s_seed7f, "ADBE Position"), "seedRandom(7, false); wiggle(12, 100)");
        S.s_3d.threeDLayer = true;
        dump(tag, comp, S.s_3d, tr(S.s_3d, "ADBE Position"), "wiggle(12, 100)");
        dump(tag, comp, S.s_3d, tr(S.s_3d, "ADBE Orientation"), "wiggle(12, 100)");
        dump(tag, comp, S.s_3d, tr(S.s_3d, "ADBE Rotate X"), "wiggle(12, 100)");
        S.s_start2.startTime = 2;
        dump(tag, comp, S.s_start2, tr(S.s_start2, "ADBE Position"), "wiggle(12, 100)");
        dump(tag, comp, S.s_post12, tr(S.s_post12, "ADBE Position"), "posterizeTime(12); wiggle(12, 100)");
        dump(tag, comp, S.s_other, tr(S.s_other, "ADBE Anchor Point"), "wiggle(12, 100)");
        dump(tag, comp, S.s_other, tr(S.s_other, "ADBE Scale"), "wiggle(12, 100)");
        dump(tag, comp, S.s_other, tr(S.s_other, "ADBE Rotate Z"), "wiggle(12, 100)");
        dump(tag, comp, S.s_other, tr(S.s_other, "ADBE Opacity"), "wiggle(12, 30)");
        // two effects on one layer: Transform (Position) and Offset (Shift Center To)
        try {
            fx = S.s_fx.property("ADBE Effect Parade").addProperty("ADBE Geometry2");
            p = findProp(fx, "Position");
            if (p) dump(tag, comp, S.s_fx, p, "wiggle(12, 100)"); else log(tag + "\tNOTE no Position in the Transform effect");
            p = findProp(fx, "Anchor Point");
            if (p) dump(tag, comp, S.s_fx, p, "wiggle(12, 100)");
        } catch (e) { log(tag + "\tNOTE Transform effect: " + e.toString()); }
        try {
            fx = S.s_fx.property("ADBE Effect Parade").addProperty("ADBE Offset");
            p = findProp(fx, "Shift Center To");
            if (p) dump(tag, comp, S.s_fx, p, "wiggle(12, 100)"); else log(tag + "\tNOTE no Shift Center To in the Offset effect");
        } catch (e3) { log(tag + "\tNOTE Offset effect: " + e3.toString()); }
        // a camera: Position and Point of Interest
        try {
            L = comp.layers.addCamera("cam", [640, 360]);
            dump(tag, comp, L, tr(L, "ADBE Position"), "wiggle(12, 100)");
            dump(tag, comp, L, tr(L, "ADBE Anchor Point"), "wiggle(12, 100)");
        } catch (e4) { log(tag + "\tNOTE camera: " + e4.toString()); }

        // other frame rates: one solid, layer 1
        for (k = 0; k < fpsList.length; k++) {
            c2 = proj.items.addComp(tag + "_fps" + fpsList[k], 1280, 720, 1.0, 10, fpsList[k]);
            L = c2.layers.addSolid(GRAY, "s", 200, 100, 1.0, 10);
            dump(tag, c2, L, tr(L, "ADBE Position"), "wiggle(12, 100)");
        }
        // the settings found in the drone video (tools/fit_wiggle.py): a 23.976 fps comp, layer 2 with
        // wiggle(12, 1) on X Rotation (seed 1), layer 3 with wiggle(13, 1) on Y Rotation (seed 2). Layer 1 is a
        // null with the other pair, and a camera is layer 4 with both, as more lines to compare.
        // 300 frames, so that frames 36 to 275 can be laid on the measured shake of video frames 0 to 239.
        try {
            c2 = proj.items.addComp(tag + "_rig", 1920, 1080, 1.0, 20, 23.976);
            var cam = c2.layers.addCamera("rig_cam", [960, 540]);
            var pan = c2.layers.addNull(20);
            pan.name = "rig_pan";
            pan.threeDLayer = true;
            var tilt = c2.layers.addNull(20);
            tilt.name = "rig_tilt";
            tilt.threeDLayer = true;
            var top = c2.layers.addNull(20);
            top.name = "rig_top";
            top.threeDLayer = true;
            // layer 1 = rig_top, 2 = rig_tilt, 3 = rig_pan, 4 = rig_cam
            dump(tag, c2, c2.layer(2), tr(c2.layer(2), "ADBE Rotate X"), "wiggle(12, 1)", 300);
            dump(tag, c2, c2.layer(3), tr(c2.layer(3), "ADBE Rotate Y"), "wiggle(13, 1)", 300);
            dump(tag, c2, c2.layer(1), tr(c2.layer(1), "ADBE Rotate X"), "wiggle(13, 1)", 300);
            dump(tag, c2, c2.layer(1), tr(c2.layer(1), "ADBE Rotate Y"), "wiggle(12, 1)", 300);
            dump(tag, c2, c2.layer(4), tr(c2.layer(4), "ADBE Rotate X"), "wiggle(12, 1)", 300);
            dump(tag, c2, c2.layer(4), tr(c2.layer(4), "ADBE Rotate Y"), "wiggle(13, 1)", 300);
            dump(tag, c2, c2.layer(4), tr(c2.layer(4), "ADBE Orientation"), "wiggle(12, 1)", 300);
        } catch (e5) { log(tag + "\tNOTE rig: " + e5.toString()); }
        // many layers: the same expression on layers 1 to 6 of one comp
        c2 = proj.items.addComp(tag + "_layers", 1280, 720, 1.0, 10, 24);
        for (k = 0; k < 6; k++) c2.layers.addSolid(GRAY, "m" + k, 200, 100, 1.0, 10);
        for (k = 1; k <= 6; k++) dump(tag, c2, c2.layer(k), tr(c2.layer(k), "ADBE Position"), "wiggle(8, 100)");
    }

    var engines = ["extendscript", "javascript-1.0"], e;
    for (e = 0; e < engines.length; e++) {
        try {
            app.project.expressionEngine = engines[e];
            log("# engine " + app.project.expressionEngine);
            build(engines[e] === "extendscript" ? "ES" : "JS");
        } catch (err) { log("# engine " + engines[e] + " FAILED: " + err.toString()); }
    }
    log("# done, " + (lines.length - 4) + " lines");
    alert("dump_wiggle: wrote " + OUT);
})();

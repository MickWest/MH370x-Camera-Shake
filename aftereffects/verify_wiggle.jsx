// verify_wiggle.jsx -- write the values of the expression wiggle() to a text file, in any version of After Effects.
//
// Why: docs/VERIFY_2014.md asks for one run of this script in a version of After Effects from before June 2014 (CC 12
// or CS6, for example). tools/ae_wiggle.py is wiggle() rebuilt from a reading of the program's machine code. This
// script gives the values of After Effects itself, for the same inputs, so that the two can be compared number by
// number with tools/check_after_effects.py. The script is written for old versions; it also runs in today's.
//
// What it does: it makes a NEW project (After Effects asks to save an open one first), makes eight small comps with
// solids, nulls and a camera, sets one expression on each tested property, and reads the values that After Effects
// computes (property.valueAtTime; nothing is rendered). It writes them to a text file beside this script, or on the
// Desktop if it cannot write there. The name of the file starts with "wiggle_values_". It does not save the project,
// it reads no file of yours, and it does not use the network. It takes a few seconds.
//
// Needs: the setting "Allow Scripts to Write Files and Access Network" (old versions: Preferences > General;
// today's versions: Settings > Scripting & Expressions).
// Run: File > Scripts > Run Script File... and choose this file.
//
// The file has the format of aftereffects/wiggle_dump.txt: tab-separated, one line for each tested property.

(function () {
    var SCRIPT_VERSION = "1";
    var NFRAMES = 24;          // values for each control line
    var NRIG = 300;            // values for the two lines with the settings of the video (frames 36 to 275 are compared)
    var GRAY = [0.5, 0.5, 0.5];
    var lines = [];
    var failed = false;
    var OUT = null;            // the file that could be written
    var candidates = [];

    function two(n) { return (n < 10 ? "0" : "") + n; }

    // the places to try for the output file, in order: beside this script, the Desktop, the temporary folder
    function makeCandidates() {
        var d = new Date(), name, here = null, list = [];
        name = "wiggle_values_" + String(app.version).replace(/[^0-9A-Za-z.]+/g, "_") + "_" + d.getFullYear() + two(d.getMonth() + 1) +
               two(d.getDate()) + "_" + two(d.getHours()) + two(d.getMinutes()) + two(d.getSeconds()) + ".txt";
        try { here = (new File($.fileName)).parent; } catch (e) { here = null; }
        try { if (here && here.exists) list.push(new File(here.absoluteURI + "/" + name)); } catch (e1) {}
        try { list.push(new File(Folder.desktop.absoluteURI + "/" + name)); } catch (e2) {}
        try { list.push(new File(Folder.temp.absoluteURI + "/" + name)); } catch (e3) {}
        return list;
    }
    function writeTo(f) {
        var ok = false;
        try {
            f.encoding = "UTF-8";
            f.lineFeed = "Unix";
            if (f.open("w")) {
                ok = f.write(lines.join("\n") + "\n");
                f.close();
            }
        } catch (e) { ok = false; }
        return ok ? true : false;
    }
    function save() {
        var i;
        if (failed) return;
        if (OUT) {
            if (!writeTo(OUT)) { failed = true; alert("verify_wiggle: could not write " + OUT.fsName + " any more; stopped."); }
            return;
        }
        for (i = 0; i < candidates.length; i++) {
            if (writeTo(candidates[i])) { OUT = candidates[i]; return; }
        }
        failed = true;
        alert("verify_wiggle: could not write the output file.\n\n" +
              "Turn on \"Allow Scripts to Write Files and Access Network\" and run the script again.\n" +
              "Old versions: Preferences > General. Today's versions: Settings > Scripting & Expressions.");
    }
    function log(s) { lines.push(s); save(); }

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
        if (v instanceof Array) { for (i = 0; i < v.length; i++) o.push(Number(v[i]).toFixed(9)); } else { o.push(Number(v).toFixed(9)); }
        return o.join(",");
    }
    function first(v) { return (v instanceof Array) ? Number(v[0]) : Number(v); }

    // one line: tag, comp, fps, layer index, layer name, start time, match-name path, index path, expression,
    //           the value with no expression, then one value (all dimensions) for each frame.
    // Returns the first number of each frame's value, or null after an error.
    function dump(tag, comp, layer, prop, expr, nfr) {
        var row, n, t, v, err = "", head, firsts = [];
        if (!nfr) nfr = NFRAMES;
        try {
            prop.expression = expr;
            err = prop.expressionError;
        } catch (e) { err = e.toString(); }
        row = [tag, comp.name, Number(comp.frameRate).toFixed(6), layer.index, layer.name, Number(layer.startTime).toFixed(6),
               pathOf(prop), expr.replace(/\n/g, " "), flat(prop.valueAtTime(0, true))];
        if (err) {
            row.push("ERROR " + String(err).replace(/[\r\n\t]+/g, " "));
            firsts = null;
        } else {
            for (n = 0; n < nfr; n++) {
                t = n * comp.frameDuration;
                try {
                    v = prop.valueAtTime(t, false);
                    row.push(flat(v));
                    firsts.push(first(v));
                } catch (e2) { row.push("ERROR " + e2.toString().replace(/[\r\n\t]+/g, " ")); firsts = null; break; }
            }
        }
        log(row.join("\t"));
        return firsts;
    }
    function tr(layer, name) { return layer.property("ADBE Transform Group").property(name); }
    function note(tag, what, e) { log(tag + "\tNOTE " + what + ": " + String(e).replace(/[\r\n\t]+/g, " ")); }

    // the frames 36 to 39 of wiggle(12, 1) on X Rotation of layer 2 in a 23.976 comp, in each noise (docs/EXPECTED.md, step 1)
    var OLD = [0.629239, 0.437110, -0.103944, 0.115804];
    var NEW = [-0.878539, -0.403692, -0.018406, -0.124754];
    function fits(v, want) {
        var i;
        if (!v || v.length < 40) return false;
        for (i = 0; i < 4; i++) { if (Math.abs(v[36 + i] - want[i]) > 0.00002) return false; }
        return true;
    }

    // ---- start ----
    // The first line is written before anything else, so that a script that cannot write stops before it closes
    // the open project.
    var build = "";
    try { if (app.buildName) build = " (" + app.buildName + ")"; } catch (e5) { build = ""; }
    var os = "";
    try { os = String($.os); } catch (e6) { os = ""; }

    candidates = makeCandidates();
    log("# verify_wiggle.jsx, version " + SCRIPT_VERSION);
    if (failed) return;
    log("# After Effects " + app.version + build + ", " + os + ", " + new Date().toString());

    var proj = app.newProject();
    if (!proj) {
        log("# stopped: no new project");
        alert("verify_wiggle: no new project (the open project was not closed); nothing was done.");
        return;
    }

    var engine = "one engine (a version before 16)";
    try {
        if (app.project.expressionEngine !== undefined && app.project.expressionEngine !== null) engine = String(app.project.expressionEngine);
    } catch (e4) { engine = "one engine (a version before 16)"; }
    var tag = (engine === "javascript-1.0") ? "JS" : "ES";
    log("# expression engine: " + engine);
    log("# columns: engine, comp, fps, layer index, layer name, layer start (s), match-name path, index path, expression, value without expression, then one value for each frame (" + NRIG + " frames for the first two lines, " + NFRAMES + " for the others)");

    var main = null, comp, L, S, names, i, k, c2, cam, pan, tilt, top, fpsList;

    // 1. The settings found in the drone video (tools/fit_wiggle.py): a 23.976 fps comp, layer 2 with wiggle(12, 1) on
    //    X Rotation (seed 1), layer 3 with wiggle(13, 1) on Y Rotation (seed 2). Layer 1 is a null and layer 4 a
    //    camera, as two more lines to compare. Frames 36 to 275 are laid on the measured shake of video frames 0 to 239.
    try {
        c2 = proj.items.addComp(tag + "_rig", 1920, 1080, 1.0, 20, 23.976);
        cam = c2.layers.addCamera("rig_cam", [960, 540]);
        pan = c2.layers.addNull(20);
        pan.name = "rig_pan";
        pan.threeDLayer = true;
        tilt = c2.layers.addNull(20);
        tilt.name = "rig_tilt";
        tilt.threeDLayer = true;
        top = c2.layers.addNull(20);
        top.name = "rig_top";
        top.threeDLayer = true;
        // layer 1 = rig_top, 2 = rig_tilt, 3 = rig_pan, 4 = rig_cam
        main = dump(tag, c2, c2.layer(2), tr(c2.layer(2), "ADBE Rotate X"), "wiggle(12, 1)", NRIG);
        dump(tag, c2, c2.layer(3), tr(c2.layer(3), "ADBE Rotate Y"), "wiggle(13, 1)", NRIG);
        dump(tag, c2, c2.layer(1), tr(c2.layer(1), "ADBE Rotate X"), "wiggle(12, 1)");
        dump(tag, c2, c2.layer(4), tr(c2.layer(4), "ADBE Rotate X"), "wiggle(12, 1)");
    } catch (e7) { note(tag, "rig", e7); }
    if (failed) return;

    // 2. The same two settings in a 24 fps comp (the first 48 frames).
    try {
        c2 = proj.items.addComp(tag + "_rig24", 1920, 1080, 1.0, 20, 24);
        pan = c2.layers.addNull(20);
        pan.name = "rig_pan";
        pan.threeDLayer = true;
        tilt = c2.layers.addNull(20);
        tilt.name = "rig_tilt";
        tilt.threeDLayer = true;
        top = c2.layers.addNull(20);
        top.name = "rig_top";
        top.threeDLayer = true;
        dump(tag, c2, c2.layer(2), tr(c2.layer(2), "ADBE Rotate X"), "wiggle(12, 1)", 48);
        dump(tag, c2, c2.layer(3), tr(c2.layer(3), "ADBE Rotate Y"), "wiggle(13, 1)", 48);
    } catch (e8) { note(tag, "rig24", e8); }
    if (failed) return;

    // 3. Other properties, octaves, seedRandom, a layer that starts later, and the time itself: each line tests one
    //    reading of what goes into the formula of wiggle(). Layer indexes are read at dump time.
    try {
        comp = proj.items.addComp(tag + "_A24", 1280, 720, 1.0, 10, 24);
        names = ["s_f12", "s_oct3", "s_seed7", "s_3d", "s_start2", "s_other", "s_time"];
        S = {};
        for (i = names.length - 1; i >= 0; i--) S[names[i]] = comp.layers.addSolid(GRAY, names[i], 200, 100, 1.0, 10);
    } catch (e9) { note(tag, "A24", e9); comp = null; }
    if (comp) {
        try { dump(tag, comp, S.s_f12, tr(S.s_f12, "ADBE Position"), "wiggle(12, 100)"); } catch (e10) { note(tag, "s_f12", e10); }
        try { dump(tag, comp, S.s_oct3, tr(S.s_oct3, "ADBE Position"), "wiggle(12, 100, 3, 0.5)"); } catch (e11) { note(tag, "s_oct3", e11); }
        try { dump(tag, comp, S.s_seed7, tr(S.s_seed7, "ADBE Position"), "seedRandom(7, true); wiggle(12, 100)"); } catch (e12) { note(tag, "s_seed7", e12); }
        try {
            S.s_3d.threeDLayer = true;
            dump(tag, comp, S.s_3d, tr(S.s_3d, "ADBE Position"), "wiggle(12, 100)");
            dump(tag, comp, S.s_3d, tr(S.s_3d, "ADBE Orientation"), "wiggle(12, 100)");
            dump(tag, comp, S.s_3d, tr(S.s_3d, "ADBE Rotate X"), "wiggle(12, 100)");
            dump(tag, comp, S.s_3d, tr(S.s_3d, "ADBE Rotate Y"), "wiggle(12, 100)");
        } catch (e13) { note(tag, "s_3d", e13); }
        try {
            S.s_start2.startTime = 2;
            dump(tag, comp, S.s_start2, tr(S.s_start2, "ADBE Position"), "wiggle(12, 100)");
        } catch (e14) { note(tag, "s_start2", e14); }
        try {
            dump(tag, comp, S.s_other, tr(S.s_other, "ADBE Anchor Point"), "wiggle(12, 100)");
            dump(tag, comp, S.s_other, tr(S.s_other, "ADBE Scale"), "wiggle(12, 100)");
            dump(tag, comp, S.s_other, tr(S.s_other, "ADBE Rotate Z"), "wiggle(12, 100)");
            dump(tag, comp, S.s_other, tr(S.s_other, "ADBE Opacity"), "wiggle(12, 30)");
        } catch (e15) { note(tag, "s_other", e15); }
        // the time that an expression sees at each frame, in seconds (no wiggle)
        try { dump(tag, comp, S.s_time, tr(S.s_time, "ADBE Rotate Z"), "time"); } catch (e16) { note(tag, "s_time", e16); }
    }
    if (failed) return;

    // 4. Other frame rates: one solid, layer 1, and the time itself.
    fpsList = [23.976, 29.97, 30, 25];
    for (k = 0; k < fpsList.length; k++) {
        try {
            c2 = proj.items.addComp(tag + "_fps" + fpsList[k], 1280, 720, 1.0, 10, fpsList[k]);
            L = c2.layers.addSolid(GRAY, "s", 200, 100, 1.0, 10);
            dump(tag, c2, L, tr(L, "ADBE Position"), "wiggle(12, 100)");
            dump(tag, c2, L, tr(L, "ADBE Rotate Z"), "time");
        } catch (e17) { note(tag, "fps " + fpsList[k], e17); }
        if (failed) return;
    }

    // 5. Many layers: the same expression on layers 1 to 6 of one comp (the seed comes from the place of the layer).
    try {
        c2 = proj.items.addComp(tag + "_layers", 1280, 720, 1.0, 10, 24);
        for (k = 0; k < 6; k++) c2.layers.addSolid(GRAY, "m" + k, 200, 100, 1.0, 10);
        for (k = 1; k <= 6; k++) dump(tag, c2, c2.layer(k), tr(c2.layer(k), "ADBE Position"), "wiggle(8, 100)");
    } catch (e18) { note(tag, "layers", e18); }
    if (failed) return;

    // ---- the first check, for the person who runs this ----
    var verdict, plain;
    if (fits(main, OLD)) {
        verdict = "OLD noise";
        plain = "This After Effects gives the OLD noise (the noise of versions before June 2014), with the numbers that the rebuilt 2014 function gives.";
    } else if (fits(main, NEW)) {
        verdict = "NEW noise";
        plain = "This After Effects gives the NEW noise (the noise of CC 2014 and later), with the numbers that the rebuilt 2026 function gives.";
    } else if (!main) {
        verdict = "no values";
        plain = "The main line gave no values (see the NOTE or ERROR text in the file). The file is still useful: please send it.";
    } else {
        verdict = "NEITHER";
        plain = "The main line matches NEITHER the old nor the new numbers. That is the most useful result of all: please send the file.";
    }
    log("# first check (frames 36 to 39 of the first line): " + verdict);
    log("# done, " + lines.length + " lines");
    if (failed) return;
    alert("verify_wiggle: done.\n\n" + plain + "\n\nThe file to send:\n" + OUT.fsName);
})();

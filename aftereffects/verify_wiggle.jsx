// verify_wiggle.jsx -- show the values of the expression wiggle(), in any version of After Effects.
//
// Why: docs/VERIFY_2014.md asks for one run of this script in a version of After Effects from before June 2014 (CC 12
// or CS6, for example). tools/ae_wiggle.py is wiggle() rebuilt from a reading of the program's machine code. This
// script gives the values of After Effects itself, for the same inputs, so that the two can be compared number by
// number with tools/check_after_effects.py. The script is written for old versions; it also runs in today's.
//
// What it does: it makes a NEW project (After Effects asks to save an open one first), makes eight small comps with
// solids, nulls and a camera, sets one expression on each tested property, and reads the values that After Effects
// computes (property.valueAtTime; nothing is rendered). Then it shows the result in a window, with all the numbers
// as text that you can copy. It does not save the project, it reads no file of yours, and it does not use the
// network. It takes a few seconds.
//
// Two ways to run it (docs/VERIFY_2014.md):
//   - With the setting "Allow Scripts to Write Files and Access Network" OFF, as it is unless you turned it on: the
//     script writes nothing. You copy the text from the window, or take a picture of the window.
//   - With that setting ON: the script also writes the same text to a file beside this script, or on the Desktop if
//     it cannot write there. The name of the file starts with "wiggle_values_".
// Run: File > Scripts > Run Script File... and choose this file.
//
// The text is made to survive a paste into an e-mail or a web form: short lines, and every item in braces.
//   {note=...}                      a remark (the version, the first check)
//   {line} ... {end}                one tested property: {engine=} {comp=} {fps=} {layer=} {name=} {start=} {path=}
//                                   {index=} {expr=} {base=} {count=}, then the values, one for each frame
//   {done=N lines}                  the last item: if it is missing, the text was cut

(function () {
    var SCRIPT_VERSION = "3";
    var NFRAMES = 12;          // values for each control line
    var NRIG = 276;            // values for the two lines with the settings of the video (frames 36 to 275 are compared)
    var GRAY = [0.5, 0.5, 0.5];
    var out = [];              // the lines of the text
    var blocks = 0;            // the number of {line} items
    var OUT = null;            // the file, if one could be written
    var canWrite = null;       // null: not tried yet; then true or false
    var candidates = [];

    function two(n) { return (n < 10 ? "0" : "") + n; }
    function clean(s) { return String(s).replace(/[\r\n\t{}]+/g, " "); }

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
                ok = f.write(out.join("\n") + "\n");
                f.close();
            }
        } catch (e) { ok = false; }
        return ok ? true : false;
    }
    // Write the text so far, if After Effects allows it. If it does not (the setting is off), go on without a file:
    // the window at the end has the same text.
    function save() {
        var i;
        if (canWrite === false) return;
        if (OUT) {
            if (!writeTo(OUT)) canWrite = false;
            return;
        }
        for (i = 0; i < candidates.length; i++) {
            if (writeTo(candidates[i])) { OUT = candidates[i]; canWrite = true; return; }
        }
        canWrite = false;
    }
    function put(lines) {
        var i;
        for (i = 0; i < lines.length; i++) out.push(lines[i]);
        save();
    }
    function note(s) { put(["{note=" + clean(s) + "}"]); }

    // match names and property indexes from the layer down to the property
    function pathOf(p) {
        var names = [], idx = [];
        while (p && p.parentProperty) {
            names.unshift(p.matchName);
            idx.unshift(p.propertyIndex);
            p = p.parentProperty;
        }
        return [names.join("/"), idx.join("/")];
    }
    function flat(v) {
        var o = [], i;
        if (v instanceof Array) { for (i = 0; i < v.length; i++) o.push(Number(v[i]).toFixed(9)); } else { o.push(Number(v).toFixed(9)); }
        return o.join(",");
    }
    function first(v) { return (v instanceof Array) ? Number(v[0]) : Number(v); }

    // One {line} item: the engine, the comp, its frame rate, the layer, the property, the expression, the value with
    // no expression, then one value (all dimensions, joined by commas) for each frame.
    // Returns the first number of each frame's value, or null after an error.
    function dump(tag, comp, layer, prop, expr, nfr) {
        var lines, n, t, v, k, per, pth, err = "", firsts = [], vals = [];
        if (!nfr) nfr = NFRAMES;
        try {
            prop.expression = expr;
            err = prop.expressionError;
        } catch (e) { err = e.toString(); }
        pth = pathOf(prop);
        lines = ["{line}", "{engine=" + tag + "}", "{comp=" + clean(comp.name) + "}", "{fps=" + Number(comp.frameRate).toFixed(6) + "}",
                 "{layer=" + layer.index + "}", "{name=" + clean(layer.name) + "}", "{start=" + Number(layer.startTime).toFixed(6) + "}",
                 "{path=" + clean(pth[0]) + "}", "{index=" + pth[1] + "}", "{expr=" + clean(expr) + "}",
                 "{base=" + flat(prop.valueAtTime(0, true)) + "}"];
        if (err) {
            lines.push("{error=" + clean(err) + "}");
            firsts = null;
        } else {
            for (n = 0; n < nfr; n++) {
                t = n * comp.frameDuration;
                try {
                    v = prop.valueAtTime(t, false);
                    vals.push(flat(v));
                    firsts.push(first(v));
                } catch (e2) { lines.push("{error=" + clean(e2.toString()) + "}"); firsts = null; break; }
            }
        }
        lines.push("{count=" + vals.length + "}");
        per = (vals.length && vals[0].indexOf(",") >= 0) ? 1 : 5;        // short lines: 5 single numbers, or 1 group
        for (k = 0; k < vals.length; k += per) lines.push(vals.slice(k, k + per).join(" "));
        lines.push("{end}");
        blocks++;
        put(lines);
        return firsts;
    }
    function tr(layer, name) { return layer.property("ADBE Transform Group").property(name); }
    function trouble(tag, what, e) { note("NOTE " + tag + " " + what + ": " + e); }

    // the frames 36 to 39 of wiggle(12, 1) on X Rotation of layer 2 in a 23.976 comp, in each noise (docs/EXPECTED.md,
    // step 1), for a frame of 1 / 23.976 s, as After Effects counts it. (Version 2 had the values for 1001 / 24000 s, and the
    // second of the NEW values was then 0.000027 off: a version with the new noise would have shown NEITHER.)
    var OLD = [0.629230, 0.437091, -0.103951, 0.115796];
    var NEW = [-0.878535, -0.403665, -0.018409, -0.124745];
    function fits(v, want) {
        var i;
        if (!v || v.length < 40) return false;
        for (i = 0; i < 4; i++) { if (Math.abs(v[36 + i] - want[i]) > 0.00002) return false; }
        return true;
    }
    function eight(v) {
        var i, o = [];
        if (!v || v.length < 44) return "(no values)";
        for (i = 36; i < 44; i++) o.push((v[i] >= 0 ? "+" : "") + v[i].toFixed(6));
        return o.join("  ");
    }

    // The window at the end: the result in a few lines, then all the text in a box that can be copied.
    function show(summary, os) {
        var w, i, box, nl = (os.indexOf("Win") >= 0) ? "\r\n" : "\n";
        w = new Window("dialog", "verify_wiggle: the result");
        w.orientation = "column";
        w.alignChildren = "left";
        for (i = 0; i < summary.length; i++) w.add("statictext", undefined, summary[i]);
        box = w.add("edittext", undefined, out.join(nl), {multiline: true});
        box.preferredSize = [780, 280];
        w.add("statictext", undefined, "To copy all of it: click in the box, then press Ctrl+A and Ctrl+C (Cmd+A and Cmd+C on a Mac).");
        w.add("statictext", undefined, "If the copy does not work, a screenshot or a photo of this window is enough for the main check.");
        w.add("button", undefined, "Close", {name: "ok"});
        try { box.active = true; } catch (e) {}
        w.show();
    }

    // ---- start ----
    var build = "";
    try { if (app.buildName) build = " (" + app.buildName + ")"; } catch (e5) { build = ""; }
    var os = "";
    try { os = String($.os); } catch (e6) { os = ""; }

    candidates = makeCandidates();
    note("verify_wiggle.jsx, version " + SCRIPT_VERSION);
    note("After Effects " + app.version + build + ", " + os + ", " + new Date().toString());

    var proj = app.newProject();
    if (!proj) {
        note("stopped: no new project");
        alert("verify_wiggle: no new project (the open project was not closed); nothing was done.");
        return;
    }

    var engine = "one engine (a version before 16)";
    try {
        if (app.project.expressionEngine !== undefined && app.project.expressionEngine !== null) engine = String(app.project.expressionEngine);
    } catch (e4) { engine = "one engine (a version before 16)"; }
    var tag = (engine === "javascript-1.0") ? "JS" : "ES";
    note("expression engine: " + engine);

    var main = null, second = null, comp, L, S, names, i, k, c2, cam, pan, tilt, top, fpsList;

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
        second = dump(tag, c2, c2.layer(3), tr(c2.layer(3), "ADBE Rotate Y"), "wiggle(13, 1)", NRIG);
        dump(tag, c2, c2.layer(1), tr(c2.layer(1), "ADBE Rotate X"), "wiggle(12, 1)");
        dump(tag, c2, c2.layer(4), tr(c2.layer(4), "ADBE Rotate X"), "wiggle(12, 1)");
    } catch (e7) { trouble(tag, "rig", e7); }

    // 2. The same two settings in a 24 fps comp (the first 24 frames).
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
        dump(tag, c2, c2.layer(2), tr(c2.layer(2), "ADBE Rotate X"), "wiggle(12, 1)", 24);
        dump(tag, c2, c2.layer(3), tr(c2.layer(3), "ADBE Rotate Y"), "wiggle(13, 1)", 24);
    } catch (e8) { trouble(tag, "rig24", e8); }

    // 3. Other properties, octaves, seedRandom, a layer that starts later, and the time itself: each line tests one
    //    reading of what goes into the formula of wiggle(). Layer indexes are read at dump time.
    try {
        comp = proj.items.addComp(tag + "_A24", 1280, 720, 1.0, 10, 24);
        names = ["s_f12", "s_oct3", "s_seed7", "s_3d", "s_start2", "s_other", "s_time"];
        S = {};
        for (i = names.length - 1; i >= 0; i--) S[names[i]] = comp.layers.addSolid(GRAY, names[i], 200, 100, 1.0, 10);
    } catch (e9) { trouble(tag, "A24", e9); comp = null; }
    if (comp) {
        try { dump(tag, comp, S.s_f12, tr(S.s_f12, "ADBE Position"), "wiggle(12, 100)"); } catch (e10) { trouble(tag, "s_f12", e10); }
        try { dump(tag, comp, S.s_oct3, tr(S.s_oct3, "ADBE Position"), "wiggle(12, 100, 3, 0.5)"); } catch (e11) { trouble(tag, "s_oct3", e11); }
        try { dump(tag, comp, S.s_seed7, tr(S.s_seed7, "ADBE Position"), "seedRandom(7, true); wiggle(12, 100)"); } catch (e12) { trouble(tag, "s_seed7", e12); }
        try {
            S.s_3d.threeDLayer = true;
            dump(tag, comp, S.s_3d, tr(S.s_3d, "ADBE Position"), "wiggle(12, 100)");
            dump(tag, comp, S.s_3d, tr(S.s_3d, "ADBE Orientation"), "wiggle(12, 100)");
            dump(tag, comp, S.s_3d, tr(S.s_3d, "ADBE Rotate X"), "wiggle(12, 100)");
            dump(tag, comp, S.s_3d, tr(S.s_3d, "ADBE Rotate Y"), "wiggle(12, 100)");
        } catch (e13) { trouble(tag, "s_3d", e13); }
        try {
            S.s_start2.startTime = 2;
            dump(tag, comp, S.s_start2, tr(S.s_start2, "ADBE Position"), "wiggle(12, 100)");
        } catch (e14) { trouble(tag, "s_start2", e14); }
        try {
            dump(tag, comp, S.s_other, tr(S.s_other, "ADBE Anchor Point"), "wiggle(12, 100)");
            dump(tag, comp, S.s_other, tr(S.s_other, "ADBE Scale"), "wiggle(12, 100)");
            dump(tag, comp, S.s_other, tr(S.s_other, "ADBE Rotate Z"), "wiggle(12, 100)");
            dump(tag, comp, S.s_other, tr(S.s_other, "ADBE Opacity"), "wiggle(12, 30)");
        } catch (e15) { trouble(tag, "s_other", e15); }
        // the time that an expression sees at each frame, in seconds (no wiggle)
        try { dump(tag, comp, S.s_time, tr(S.s_time, "ADBE Rotate Z"), "time"); } catch (e16) { trouble(tag, "s_time", e16); }
    }

    // 4. Other frame rates: one solid, layer 1, and the time itself.
    fpsList = [23.976, 29.97, 30, 25];
    for (k = 0; k < fpsList.length; k++) {
        try {
            c2 = proj.items.addComp(tag + "_fps" + fpsList[k], 1280, 720, 1.0, 10, fpsList[k]);
            L = c2.layers.addSolid(GRAY, "s", 200, 100, 1.0, 10);
            dump(tag, c2, L, tr(L, "ADBE Position"), "wiggle(12, 100)");
            dump(tag, c2, L, tr(L, "ADBE Rotate Z"), "time");
        } catch (e17) { trouble(tag, "fps " + fpsList[k], e17); }
    }

    // 5. Many layers: the same expression on layers 1 to 6 of one comp (the seed comes from the place of the layer).
    try {
        c2 = proj.items.addComp(tag + "_layers", 1280, 720, 1.0, 10, 24);
        for (k = 0; k < 6; k++) c2.layers.addSolid(GRAY, "m" + k, 200, 100, 1.0, 10);
        for (k = 1; k <= 6; k++) dump(tag, c2, c2.layer(k), tr(c2.layer(k), "ADBE Position"), "wiggle(8, 100)");
    } catch (e18) { trouble(tag, "layers", e18); }

    // ---- the first check, for the person who runs this ----
    var verdict, plain;
    if (fits(main, OLD)) {
        verdict = "OLD noise";
        plain = "OLD noise: the noise of versions before June 2014, with the numbers of the rebuilt 2014 function.";
    } else if (fits(main, NEW)) {
        verdict = "NEW noise";
        plain = "NEW noise: the noise of CC 2014 and later, with the numbers of the rebuilt 2026 function.";
    } else if (!main) {
        verdict = "no values";
        plain = "the main line gave no values (see the NOTE or error text in the box). Please send the text.";
    } else {
        verdict = "NEITHER";
        plain = "NEITHER the old nor the new numbers. That is the most useful result: please send the text.";
    }
    note("first check (frames 36 to 39 of the first line): " + verdict);
    put(["{done=" + blocks + " lines}"]);

    var summary = ["After Effects " + app.version + build,
                   "First check: " + plain,
                   "wiggle(12, 1) on X Rotation of layer 2, frames 36 to 43:",
                   "      " + eight(main),
                   "wiggle(13, 1) on Y Rotation of layer 3, frames 36 to 43:",
                   "      " + eight(second)];
    if (OUT && canWrite) {
        summary.push("The text below was also written to this file:");
        summary.push("      " + OUT.fsName);
    } else {
        summary.push("No file was written: After Effects does not allow it with the present setting.");
        summary.push("Please copy the text below and send it.");
    }
    try {
        show(summary, os);
    } catch (e19) {
        alert("verify_wiggle: done.\n\n" + summary.join("\n") + "\n\nA screenshot or a photo of this message is enough for the main check.");
    }
})();
